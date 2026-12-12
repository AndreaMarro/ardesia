"""Verify the current Quaderni observations against the unchanged source oracles."""

import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.corpus_engineering.batches import assert_activity_identity
from tools.corpus_engineering import observed_quaderni_epoch_20261212 as epoch
from tools.corpus_engineering.pipeline import sha
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
import test_recovery_epoch_20261211 as prior_epoch

APP = Path(__file__).resolve().parents[2]


def functions(raw):
    return {node.name:ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
            if isinstance(node, ast.FunctionDef)}


class QuaderniEpoch20261212(unittest.TestCase):
    def test_exact_runtime_and_nine_current_family_reports(self):
        registry = json.loads((APP / 'editorial/batches/registry.json').read_bytes())
        specs = [row for row in registry['activityBatches'] if row['verifier'].endswith('_quaderni20261212_verifier')]
        self.assertEqual(len(specs), 9)
        self.assertEqual(len({row['id'] for row in specs}), 9)
        self.assertEqual(runtime_fingerprint(APP)['sha256'], epoch.RUNTIME)
        receipt = epoch.epoch_evidence(APP)
        self.assertEqual(receipt['runtimeSha256'], epoch.RUNTIME)
        self.assertNotEqual(receipt['historicalRuntimeSha256'], epoch.RUNTIME)
        self.assertFalse(receipt['acceptanceRenewedByThisReceipt'])
        for spec in specs:
            with self.subTest(batch=spec['id']):
                module, args, candidates, bindings = prior_epoch.RecoveryEpoch20261211.inputs(self, spec)
                fresh = module.report(*args)
                prior = json.loads((APP / 'editorial/reviews' / (spec['id'] + '.json')).read_bytes())
                self.assertEqual(prior, fresh)
                assert_activity_identity(fresh['records'], set(spec['activityIds']), args[0], candidates, bindings)
                self.assertEqual(fresh['acceptedCount'], len(spec['activityIds']))
                self.assertEqual(fresh['failedCount'], 0)
                self.assertEqual(fresh['humanApproval'], 'NOT_RUN')
                self.assertEqual(fresh['publicationAction'], 'NONE')

    def test_original_oracle_functions_and_exact_source_review_are_preserved(self):
        receipt = epoch.epoch_evidence(APP)
        transformations = json.loads((APP / 'docs/evidence/quaderni-20261212/epoch-module-diff.json').read_bytes())
        allowed = {'browser_evidence', 'independent_plane_visual_evidence', 'consumer_evidence',
                   'current_layout_evidence', 'clock_scene_evidence', 'normal_visibility_evidence', 'report', 'verify'}
        self.assertEqual(len(transformations['modules']), 10)
        for row in transformations['modules']:
            with self.subTest(module=row['original']):
                original, current = (APP / row['original']).read_bytes(), (APP / row['current']).read_bytes()
                self.assertEqual(sha(original), row['originalSha256'])
                self.assertEqual(sha(original), receipt['historicalVerifierSha256'][Path(row['original']).stem])
                self.assertEqual(sha(current), row['currentSha256'])
                old, new = functions(original), functions(current)
                self.assertEqual(set(old), set(new))
                changed = {key for key in old if old[key] != new[key]}
                self.assertEqual(changed, set(row['changedFunctions']))
                self.assertTrue(changed <= allowed)
                if 'verify' in changed:
                    normalized = current.replace(b'experiments_revision_review_quaderni20261212',
                                                 b'experiments_revision_review_recovery20261211')
                    self.assertEqual(old['verify'], functions(normalized)['verify'])

    def test_changed_observation_or_runtime_cannot_receive_scientific_credit(self):
        from tools.corpus_engineering import bench_mechanics_fluids_activity_quaderni20261212_verifier as science
        from tools.corpus_engineering import experiments_revision_review_quaderni20261212 as revision
        relative = f'editorial/reviews/current/{epoch.RUNTIME}/observations/protocols/035/report.json'
        report = json.loads((APP / relative).read_bytes())
        report['records'][0]['independentlySolvedAssessments'][0] += 1
        with TemporaryDirectory() as home:
            root = Path(home)
            target = root / relative
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps(report))
            with patch.object(science, 'APP', root), self.assertRaisesRegex(ValueError, 'observed report changed'):
                science.browser_evidence()
        with patch.object(revision, 'REVIEWED_RUNTIME', '0' * 64):
            self.assertFalse(revision.consumer_evidence(APP)['ok'])


if __name__ == '__main__':
    unittest.main()
