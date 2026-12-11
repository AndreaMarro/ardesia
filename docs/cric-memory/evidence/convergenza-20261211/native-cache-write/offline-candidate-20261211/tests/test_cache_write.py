"""Exercise the real copied runner and reconciler through scripted boundaries."""
import copy
import importlib.util
import json
from pathlib import Path
import socket
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'candidate/harness'))
def deny_network(*args, **kwargs):
    raise AssertionError('Network is forbidden in offline counterproofs')
socket.socket.connect = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network
import bounded_runner as br
import model_entrypoint as me
import test_model_report as old

spec = importlib.util.spec_from_file_location('baseline_runner', ROOT / 'baseline/harness/bounded_runner.py')
baseline = importlib.util.module_from_spec(spec); spec.loader.exec_module(baseline)
FIXTURE = json.loads((ROOT / 'fixtures/provider-usage-redacted.json').read_text())

def response(value=20, present=True):
    details = {'cached_tokens': 10}
    if present: details['cache_write_tokens'] = value
    return {'usage': {'input_tokens': 100, 'input_tokens_details': details, 'output_tokens': 40}}

class TokenBoundaryTests(unittest.TestCase):
    def test_explicit_zero_and_omission_are_distinct(self):
        self.assertEqual(br.extract_usage(response(0))['cache_write_tokens'], 0)
        self.assertNotIn('cache_write_tokens', br.extract_usage(response(present=False)))

    def test_boundary_write_count_excludes_cached_reads(self):
        self.assertEqual(br.extract_usage(response(90))['cache_write_tokens'], 90)
        with self.assertRaises(br.Rejected): br.extract_usage(response(91))

    def test_malformed_write_types_do_not_become_zero(self):
        for value in [-1, 0.5, None, False, True, '20', float('nan'), float('inf'), 2**53]:
            with self.subTest(value=repr(value)), self.assertRaises(br.Rejected):
                br.extract_usage(response(value))

    def test_malformed_details_rejected_before_accounting(self):
        for value in [False, 'invalid', [], 1]:
            r=response();r['usage']['input_tokens_details']=value
            with self.subTest(value=repr(value)), self.assertRaises(br.Rejected):br.extract_usage(r)

    def test_missing_field_preserves_old_totals_exactly(self):
        for cached in [0, 10, 100]:
            r=response(present=False);r['usage']['input_tokens_details']['cached_tokens']=cached
            self.assertEqual(br.extract_usage(r), baseline.extract_usage(r))

    def test_partial_coverage_omits_aggregate_in_either_order(self):
        a=br.extract_usage(response());b=br.extract_usage(response(present=False))
        for rows in [[a,b],[b,a]]:
            self.assertEqual(br.aggregate_usage(rows), {'input_tokens':200,'cached_input_tokens':20,'output_tokens':80})

    def test_aggregate_safe_integer_and_validation(self):
        m=br.MAX_SAFE_TOKEN_COUNT
        self.assertEqual(br.aggregate_usage([{'input_tokens':m,'cached_input_tokens':0,'output_tokens':0,'cache_write_tokens':m}])['cache_write_tokens'],m)
        with self.assertRaises(br.Rejected):
            br.aggregate_usage([{'input_tokens':m,'cached_input_tokens':0,'output_tokens':0}, {'input_tokens':1,'cached_input_tokens':0,'output_tokens':0}])
        for value in [None,True,0.5,-1,m+1]:
            with self.subTest(value=value), self.assertRaises(br.Rejected):
                br.aggregate_usage([{'input_tokens':100,'cached_input_tokens':10,'output_tokens':40,'cache_write_tokens':value}])

    def test_redacted_historical_receipts_reproduce_loss_in_baseline(self):
        actual=[br.extract_usage({'usage':r['usage']}) for r in FIXTURE['rows']]
        self.assertEqual(br.aggregate_usage(actual), FIXTURE['expectedProtocolUsage'])
        legacy=[baseline.extract_usage({'usage':r['usage']}) for r in FIXTURE['rows']]
        self.assertTrue(all('cache_write_tokens' not in row for row in legacy))

class CacheWriteCompositionTests(unittest.TestCase):
    setUp=old.ModelReportTests.setUp
    runner=old.ModelReportTests.runner
    deliver=old.ModelReportTests.deliver

    def test_historical_counters_runner_durable_reconciler_and_terminal_match(self):
        self.provider.mutate=lambda r,n:r.update(usage=copy.deepcopy(FIXTURE['rows'][n-1]['usage']))
        self.runner().run()
        artifact=self.deliver()
        self.assertEqual(artifact['usage'], FIXTURE['expectedProtocolUsage'])
        terminals=[e for e in self.events if e['type']=='turn.completed']
        self.assertEqual(len(terminals),1)
        self.assertEqual(terminals[0]['usage'],artifact['usage'])
        for n in range(1,4):
            saved=me.read_json(self.run_dir/f'{n:02d}-usage.json')
            self.assertIn('cache_write_tokens',saved['usage'])
        (ROOT/'fixtures/replayed-terminal.json').write_text(json.dumps(terminals[0],sort_keys=True)+'\n')

    def test_absence_in_final_response_does_not_inherit_partial_sum(self):
        def mutate(r,n):
            if n==3:r['usage']['input_tokens_details'].pop('cache_write_tokens')
        self.provider.mutate=mutate
        self.runner().run();artifact=self.deliver()
        self.assertEqual(artifact['usage'],dict(input_tokens=300,cached_input_tokens=30,output_tokens=120))
        self.assertEqual(artifact['usageReconciliation']['observedCacheWriteTokens'],[20,20,None])
        self.assertNotIn('cache_write_tokens',self.events[-1]['usage'])

    def test_all_zero_remains_present_through_final_reconciliation(self):
        self.provider.mutate=lambda r,n:r['usage']['input_tokens_details'].update(cache_write_tokens=0)
        self.runner().run();artifact=self.deliver()
        self.assertEqual(artifact['usage']['cache_write_tokens'],0)
        self.assertEqual(self.events[-1]['usage']['cache_write_tokens'],0)

    def test_all_missing_is_legacy_compatible_through_reconciliation(self):
        self.provider.mutate=lambda r,n:r['usage']['input_tokens_details'].pop('cache_write_tokens')
        self.runner().run();artifact=self.deliver()
        self.assertEqual(artifact['usage'],dict(input_tokens=300,cached_input_tokens=30,output_tokens=120))
        self.assertEqual(artifact['usageReconciliation']['observedCacheWriteTokens'],[None]*3)

    def test_duplicate_response_is_unknown_and_never_double_counted(self):
        self.provider.mutate=lambda r,n:r.update(id='resp_fixture_1')
        with self.assertRaises(br.UnknownBilling):self.runner().run()
        self.assertEqual(len(self.provider.posts),2)
        self.assertFalse(any(e['type']=='turn.completed' for e in self.events))
        self.assertFalse((self.run_dir/'02-usage.json').exists())
        self.assertTrue((self.spool/'UNKNOWN.json').exists())

    def test_invalid_last_counter_blocks_terminal_pricing_and_delivery(self):
        def mutate(r,n):
            if n==3:r['usage']['input_tokens_details']['cache_write_tokens']=91
        self.provider.mutate=mutate
        with self.assertRaises(br.UnknownBilling):self.runner().run()
        self.assertFalse(any(e['type']=='turn.completed' for e in self.events))
        self.assertFalse((self.run_dir/'result.json').exists())
        self.assertTrue((self.run_dir/'03-provider.json').exists())
        self.assertFalse((self.run_dir/'03-usage.json').exists())

    def test_usage_receipt_write_failure_never_emits_complete_usage(self):
        original=br.immutable
        def fail(path,value):
            if str(path).endswith('02-usage.json'):raise OSError('fixture storage fault')
            return original(path,value)
        br.immutable=fail
        try:
            with self.assertRaises(br.UnknownBilling):self.runner().run()
        finally:br.immutable=original
        self.assertFalse(any(e['type']=='turn.completed' for e in self.events))
        self.assertTrue((self.spool/'UNKNOWN.json').exists())

    def test_final_event_reconciles_durable_receipts_before_emission(self):
        def tamper(n):
            if n==3:
                path=self.run_dir/'01-usage.json'
                saved=me.read_json(path);saved['usage']['cache_write_tokens']=0
                path.write_text(json.dumps(saved))
        self.provider.after=tamper
        with self.assertRaises(br.UnknownBilling):self.runner().run()
        self.assertFalse(any(e['type']=='turn.completed' for e in self.events))
        self.assertTrue((self.spool/'UNKNOWN.json').exists())
        with self.assertRaises(Exception):self.deliver()

if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(old.ModelReportTests),
                            unittest.defaultTestLoader.loadTestsFromTestCase(TokenBoundaryTests),
                            unittest.defaultTestLoader.loadTestsFromTestCase(CacheWriteCompositionTests)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    (ROOT/'evidence/python-results.json').write_text(json.dumps({'tests':result.testsRun,
        'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful(),
        'realNetworkCalls':0,'nativeMutations':0,'boundaries':'In-memory Native/Provider fixtures; real copied Python modules and existing archive reader',
        'networkGuard':'socket.connect/create_connection/getaddrinfo denied'},indent=2)+'\n')
    sys.exit(not result.wasSuccessful())
