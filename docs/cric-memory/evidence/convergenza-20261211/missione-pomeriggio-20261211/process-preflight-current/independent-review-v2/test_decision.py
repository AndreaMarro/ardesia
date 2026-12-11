"""Verifiche per il singolo pilot board. Tutte le operazioni native sono simulate."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PACKAGE))
import worker_v2 as worker
from test_worker_v2 import Fixture


class DecisionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.fx=Fixture(Path(tmp.name))

    def test_denial_of_either_agent_diagnostics_read_is_preclaim(self):
        for endpoint in ('/diagnostics/subtree','/diagnostics/wakes'):
            fx=self.fx
            def native(key,run,method,path,body):
                if path.endswith(endpoint):
                    raise RuntimeError('native GET returned HTTP 403')
                return fx.native(key,run,method,path,body)
            with self.subTest(endpoint=endpoint), self.assertRaisesRegex(RuntimeError,'403'):
                worker.run_worker(fx.folder,fx.pin,fx.env,native)
            self.assertEqual(fx.writes(),[])
            self.assertFalse((fx.folder/'claim.json').exists())

    def test_v1_counterexamples_are_blocked_before_mutation(self):
        fx=self.fx
        original=copy.deepcopy(fx.run)
        for scenario in ('wrong_top_issue','original_markers','foreign_context_run','foreign_wake_agent'):
            fx.run=copy.deepcopy(original)
            if scenario=='wrong_top_issue':
                fx.run['issueId']=str(uuid.uuid4())
            elif scenario=='original_markers':
                fx.run['contextSnapshot'].update(retryOfRunId=str(uuid.uuid4()),retryReason='transient_failure')
            elif scenario=='foreign_context_run':
                fx.run['contextSnapshot']['executionIdentityRunId']=str(uuid.uuid4())
            else:
                fx.wake['events'][0]['agentId']=str(uuid.uuid4())
            with self.subTest(scenario=scenario),self.assertRaises(RuntimeError):
                fx.deliver()
            self.assertFalse((fx.folder/'claim.json').exists())
            self.assertEqual(fx.writes(),[])

    def test_parent_added_after_document_before_done_is_rejected(self):
        fx=self.fx
        def native(key,run,method,path,body):
            if path==fx.document_route and method=='GET':
                fx.issue['parentId']=str(uuid.uuid4())
            return fx.native(key,run,method,path,body)
        with self.assertRaisesRegex(RuntimeError,'issue scope'):
            worker.run_worker(fx.folder,fx.pin,fx.env,native)
        self.assertNotIn(('PATCH',fx.route),fx.writes())
        self.assertFalse((fx.folder/'result.json').exists())

    def test_concurrent_graph_change_at_patch_is_detected_after_terminal(self):
        fx=self.fx
        def native(key,run,method,path,body):
            if path==fx.route and method=='PATCH':
                fx.tree['nodeCount']=2
            return fx.native(key,run,method,path,body)
        with self.assertRaisesRegex(RuntimeError,'graph data'):
            worker.run_worker(fx.folder,fx.pin,fx.env,native)
        self.assertEqual(fx.issue['status'],'done')
        self.assertFalse((fx.folder/'result.json').exists())
        self.assertTrue((fx.folder/'claim.json').is_file())

    def test_stop_after_document_is_read_back_prevents_done(self):
        fx=self.fx
        def native(key,run,method,path,body):
            result=fx.native(key,run,method,path,body)
            if path==fx.document_route and method=='GET':
                (fx.folder/'STOP').touch()
            return result
        with self.assertRaisesRegex(RuntimeError,'operator stop'):
            worker.run_worker(fx.folder,fx.pin,fx.env,native)
        self.assertNotIn(('PATCH',fx.route),fx.writes())
        self.assertTrue((fx.folder/'claim.json').is_file())

    def test_syncs_file_and_directory_then_keeps_claim_on_duplicate(self):
        fx=self.fx
        path=fx.folder/'separate-claim.json'
        import os, stat
        synced=[]
        sync=os.fsync
        def observe(fd):
            synced.append(stat.S_ISDIR(os.fstat(fd).st_mode))
            return sync(fd)
        with patch.object(worker.os,'fsync',side_effect=observe):
            worker.write_once(path,{'run':'one'})
            with self.assertRaises(FileExistsError):
                worker.write_once(path,{'run':'two'})
        self.assertEqual(synced,[False,True])
        self.assertEqual(json.loads(path.read_bytes()),{'run':'one'})

    def test_reissued_contract_does_not_attest_a_negative_idempotency_flag(self):
        fx=self.fx
        for filename,field,new_value in [('hosted-c2-receipt.json','repeatedSavePreservesTimestamp',False),
                                         ('reviewed-migration.json','productionTouched',True)]:
            p=fx.folder/filename
            original=p.read_bytes()
            obj=json.loads(original)
            obj[field]=new_value
            p.write_bytes(worker.encode(obj))
            fx.contract['receipts'][filename]=worker.digest(p.read_bytes())
            fx.write_contract()
            with self.subTest(field=field),self.assertRaises(RuntimeError):
                fx.deliver()
            self.assertFalse((fx.folder/'claim.json').exists())
            p.write_bytes(original)
            fx.contract['receipts'][filename]=worker.digest(original)

    def test_optional_wake_ids_do_not_replace_board_correlation(self):
        fx=self.fx
        del fx.wake['events'][0]['agentId']
        del fx.wake['events'][0]['runId']
        self.assertEqual(fx.deliver()['outcome'],'delivered')
        self.assertTrue((fx.folder/'result.json').is_file())

    def test_one_run_one_ticket_writes_and_all_post_terminal_reads(self):
        fx=self.fx
        result=fx.deliver()
        self.assertEqual(result['documentSHA256'],worker.digest(fx.document['body'].encode()))
        self.assertEqual(fx.writes(),[('POST',fx.route+'/checkout'),('PUT',fx.document_route),('PATCH',fx.route)])
        self.assertEqual(fx.calls[-2:],[('GET',fx.route),('GET',fx.route+'/diagnostics/subtree')])
        self.assertEqual(fx.deliver()['outcome'],'already_settled')
        self.assertEqual(len(fx.writes()),3)


if __name__=='__main__':
    unittest.main()
