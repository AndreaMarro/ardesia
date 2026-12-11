"""New recovery proofs stay separate from the dated historical installations."""
import ast
from copy import deepcopy
import importlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.corpus_engineering.pipeline import sha
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
from tools.corpus_engineering.batches import assert_activity_identity
from tools.corpus_engineering import observed_recovery_epoch_20261211 as epoch

APP = Path(__file__).resolve().parents[2]


class RecoveryEpoch20261211(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = json.loads((APP / 'editorial/batches/registry.json').read_bytes())
        cls.specs = [x for x in registry['activityBatches'] if x['verifier'].endswith('_recovery20261211_verifier')]

    def inputs(self, spec):
        module = importlib.import_module('tools.corpus_engineering.' + spec['verifier'])
        raw = subprocess.check_output(['git', 'show', module.SOURCE_REF + ':' + module.SOURCE_PATH], cwd=APP)
        source = {r['id']: r for r in json.loads(raw)}
        selected = {key: source[key] for key in spec['activityIds']}
        candidates, bindings, args = {}, {}, [selected]
        if spec.get('revisionPackage'):
            name = spec['revisionPackage']
            package = json.loads((APP / 'editorial/batches' / (name + '.json')).read_bytes())
            rows = json.loads((APP / 'editorial/batches' / (name + '-bindings.json')).read_bytes())
            candidates = {r['id']: r for r in package['records']}
            bindings = {r['id']: r for r in rows}
            args.extend((package, rows))
        return module, args, candidates, bindings

    def test_exact_current_runtime_and_nine_selected_families(self):
        self.assertEqual(runtime_fingerprint(APP)['sha256'], epoch.RUNTIME)
        self.assertEqual(len(self.specs), 9)
        self.assertEqual(len({x['id'] for x in self.specs}), 9)
        receipt = epoch.epoch_evidence(APP)
        self.assertEqual(receipt['runtimeSha256'], epoch.RUNTIME)
        self.assertNotEqual(receipt['historicalRuntimeSha256'], epoch.RUNTIME)
        self.assertFalse(receipt['acceptanceRenewedByThisReceipt'])

    def test_fresh_current_reports_and_exact_ids_match_saved_science(self):
        for spec in self.specs:
            with self.subTest(batch=spec['id']):
                module, args, candidates, bindings = self.inputs(spec)
                report = module.report(*args)
                self.assertEqual(report, json.loads((APP / 'editorial/reviews' / (spec['id'] + '.json')).read_bytes()))
                assert_activity_identity(report['records'], set(spec['activityIds']), args[0], candidates, bindings)
                self.assertEqual(report['acceptedCount'], len(spec['activityIds']))
                self.assertEqual(report['failedCount'], 0)
                self.assertEqual(report['reviewEpoch']['runtimeSha256'], epoch.RUNTIME)
                self.assertEqual(report['humanApproval'], 'NOT_RUN')
                self.assertEqual(report['publicationAction'], 'NONE')

    def test_original_verifiers_and_their_exact_oracle_functions_are_unchanged(self):
        receipt = epoch.epoch_evidence(APP)
        transformations = json.loads((APP / 'docs/evidence/diary-choice-20261211/epoch-module-diff.json').read_bytes())
        allowed = {'browser_evidence', 'consumer_evidence', 'current_layout_evidence', 'clock_scene_evidence',
                   'normal_visibility_evidence', 'report', 'family_report', 'verify'}
        for row in transformations['modules']:
            with self.subTest(module=row['original']):
                original = (APP / row['original']).read_bytes()
                current = (APP / row['current']).read_bytes()
                self.assertEqual(sha(original), row['originalSha256'])
                self.assertEqual(sha(original), receipt['historicalVerifierSha256'][Path(row['original']).stem])
                self.assertEqual(sha(current), row['currentSha256'])
                old = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(original).body if isinstance(n, ast.FunctionDef)}
                new = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(current).body if isinstance(n, ast.FunctionDef)}
                self.assertEqual(set(old), set(new))
                changed = {key for key in old if old[key] != new[key]}
                self.assertEqual(changed, set(row['changedFunctions']))
                self.assertTrue(changed <= allowed)
                for key in ('independent_checks', 'exact_checks', 'exact_value', 'runtime_values', 'runtime_inputs', 'compare_runtime', 'runtime_checks', 'force_diagram_checks'):
                    if key in old:
                        self.assertEqual(old[key], new[key], key)

    def test_other_runtime_or_absent_observation_cannot_inherit_current_credit(self):
        from tools.corpus_engineering import experiments_revision_review_recovery20261211 as contract
        for spec in self.specs:
            module, args, _, _ = self.inputs(spec)
            with self.subTest(batch=spec['id']):
                boundary = contract if spec.get('revisionPackage') else module
                if hasattr(boundary, 'runtime_fingerprint'):
                    with patch.object(boundary, 'runtime_fingerprint', return_value={'sha256': '0' * 64}):
                        if 'mechanics_fluids' in spec['verifier']:
                            with self.assertRaises(ValueError):
                                module.report(*args)
                        else:
                            self.assertEqual(module.report(*args)['acceptedCount'], 0)
                else:
                    with patch.object(contract, 'runtime_fingerprint', return_value={'sha256': '0' * 64}):
                        self.assertEqual(module.report(*args)['acceptedCount'], 0)
                if hasattr(module, 'READ_BROWSER_PROOF_SHA256'):
                    with patch.object(module, 'READ_BROWSER_PROOF_SHA256', '0' * 64):
                        self.assertFalse(module.consumer_evidence()['ok'])

    def test_035_changed_report_bytes_are_rejected_before_claiming_observation(self):
        from tools.corpus_engineering import bench_mechanics_fluids_activity_recovery20261211_verifier as science
        relative = 'editorial/reviews/current/' + epoch.RUNTIME + '/observations/protocols/035/report.json'
        report = json.loads((APP / relative).read_bytes())
        report['records'][0]['independentlySolvedAssessments'][0] += 1
        with TemporaryDirectory() as home:
            root = Path(home)
            target = root / relative
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps(report))
            with patch.object(science, 'APP', root), self.assertRaisesRegex(ValueError, 'observed report changed'):
                science.browser_evidence()

    def test_inert_protocol_storage_is_exact_and_is_never_imported(self):
        with TemporaryDirectory() as home:
            target = Path(home) / 'source.mjs.b64'
            target.write_bytes(b'Y29uc29sZS5sb2coMSk7\n')
            self.assertEqual(epoch.observed_bytes(target), b'console.log(1);')
            for raw in (b'Y29uc29sZS5sb2coMSk7', b'Y29u\nc29sZS5sb2coMSk7\n', b'not base64\n'):
                target.write_bytes(raw)
                with self.assertRaises(ValueError):
                    epoch.observed_bytes(target)


if __name__ == '__main__':
    unittest.main()
