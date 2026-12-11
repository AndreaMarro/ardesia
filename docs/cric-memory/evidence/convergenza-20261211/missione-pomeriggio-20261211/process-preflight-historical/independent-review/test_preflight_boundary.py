"""Model native issue races without connecting to any server or running the worker as a process."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))
import worker
from test_worker import Fixture


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fx = Fixture(Path(temporary.name))

    def test_parent_changes_between_final_checks_and_terminal_writes(self):
        fx = self.fx
        assignments_at_terminal = []
        def native(key, run, method, route, body):
            if route == fx.route and method == 'GET' and ('GET','/api/issues/'+worker.PARENT) in fx.calls:
                fx.parent_assignee = 'other-native-agent'
            if route == fx.route and method == 'PATCH':
                assignments_at_terminal.append(fx.parent_assignee)
            return fx.native(key,run,method,route,body)
        self.assertEqual(worker.run_worker(fx.folder,fx.pin,fx.env,native)['outcome'],'delivered')
        self.assertEqual(assignments_at_terminal,['other-native-agent'])

    def test_first_claim_can_be_taken_by_an_assignment_with_retry_markers(self):
        fx = self.fx
        fx.run['contextSnapshot'].update(retryOfRunId=str(uuid4()),retryReason='transient_failure',
                                         wakeReason='transient_failure_retry')
        self.assertEqual(fx.deliver()['outcome'],'delivered')

    def test_disagreeing_issue_ids_still_pass_worker_run_identity(self):
        fx = self.fx
        fx.run['issueId'] = str(uuid4())
        self.assertNotEqual(fx.run['issueId'],fx.run['contextSnapshot']['issueId'])
        self.assertEqual(fx.deliver()['outcome'],'delivered')

    def test_terminal_then_disk_failure_is_fail_stale_without_another_write(self):
        fx = self.fx
        real = worker.write_once
        def fail_result(path,body):
            if path.name=='result.json':
                raise OSError('simulated unavailable local filesystem')
            return real(path,body)
        with patch.object(worker,'write_once',side_effect=fail_result), self.assertRaises(OSError):
            fx.deliver()
        self.assertEqual(fx.issue['status'],'done')
        self.assertTrue((fx.folder/'claim.json').exists())
        self.assertFalse((fx.folder/'result.json').exists())
        writes = list(fx.writes())
        with self.assertRaises(FileNotFoundError):
            fx.deliver()
        self.assertEqual(fx.writes(),writes)

    def test_operator_stop_after_checkout_stops_next_mutation(self):
        fx=self.fx
        def native(key,run,method,route,body):
            result=fx.native(key,run,method,route,body)
            if method=='POST':
                (fx.folder/'STOP').touch()
            return result
        with self.assertRaisesRegex(RuntimeError,'operator stop'):
            worker.run_worker(fx.folder,fx.pin,fx.env,native)
        self.assertEqual(fx.writes(),[('POST',fx.route+'/checkout')])
        self.assertTrue((fx.folder/'claim.json').exists())
        self.assertIsNone(fx.document)

    def test_checkout_with_other_lock_cannot_write_document(self):
        fx=self.fx
        def native(key,run,method,route,body):
            result=fx.native(key,run,method,route,body)
            if method=='POST':
                result['checkoutRunId']=str(uuid4())
            return result
        with self.assertRaisesRegex(RuntimeError,'does not own checkout'):
            worker.run_worker(fx.folder,fx.pin,fx.env,native)
        self.assertEqual(fx.writes(),[('POST',fx.route+'/checkout')])

    def test_two_concurrent_claims_have_one_winner(self):
        fx=self.fx
        barrier=threading.Barrier(2)
        def claim(i):
            barrier.wait(timeout=5)
            try:
                worker.write_once(fx.folder/'claim.json',{'n':i})
            except FileExistsError:
                return None
            return i
        with ThreadPoolExecutor(2) as pool:
            result=[v for v in pool.map(claim,range(2)) if v is not None]
        self.assertEqual(result,[json.loads((fx.folder/'claim.json').read_bytes())['n']])

    def test_each_of_seven_changed_receipts_rejected_under_same_contract(self):
        fx=self.fx
        for name in worker.FILES:
            path=fx.folder/name
            original=path.read_bytes()
            with self.subTest(name=name):
                path.write_bytes(original+b' ')
                with self.assertRaisesRegex(RuntimeError,'pin differs'):
                    fx.deliver()
                self.assertEqual(fx.writes(),[])
                path.write_bytes(original)

    def test_semantic_idempotency_claim_is_covered_by_pin_not_assertion(self):
        fx=self.fx
        filename='hosted-c2-receipt.json'
        path=fx.folder/filename
        obj=json.loads(path.read_bytes())
        obj['repeatedSavePreservesTimestamp']=False
        path.write_bytes(worker.encode(obj))
        fx.contract['receipts'][filename]=worker.digest(path.read_bytes())
        fx.write_contract()
        self.assertEqual(fx.deliver()['outcome'],'delivered')
        self.assertIn('idempotenza',fx.document['body'])

    def test_late_run_no_op_is_read_only_even_when_run_source_is_foreign(self):
        fx=self.fx
        fx.deliver()
        before=len(fx.calls)
        fx.run_id=str(uuid4())
        fx.env['PAPERCLIP_RUN_ID']=fx.run_id
        fx.run.update(id=fx.run_id,invocationSource='other')
        self.assertEqual(fx.deliver()['outcome'],'already_settled')
        self.assertEqual(fx.calls[before:],[('GET',fx.route)])


if __name__=='__main__':
    unittest.main()
