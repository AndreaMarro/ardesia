"""Current installed code is exercised independently of the dated 1a35 reports."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.corpus_engineering import release_physics


class ReleaseScience(unittest.TestCase):
    def test_installed_application_and_scientific_grid(self):
        request = release_physics.APP.parent / '.github/cric-preview-request.json'
        runtime = json.loads(request.read_text())['runtimeSha256']
        report = release_physics.verify(runtime)
        self.assertEqual(len(report['groups']), 20)
        self.assertEqual(report['publicationAction'], 'NONE')

    def test_edited_oracle_cannot_inherit_the_historical_reading(self):
        from tools.corpus_engineering.release_oracles import ENGINE, verify_oracles

        source = release_physics.APP
        expected = verify_oracles()
        changed = ENGINE / 'experiments_C6_code_partial_verifier.py'
        with TemporaryDirectory() as tmp:
            sample = Path(tmp)
            (sample / ENGINE).mkdir(parents=True)
            for relative in expected:
                (sample / relative).write_bytes((source / relative).read_bytes())
            with (sample / changed).open('ab') as stream:
                stream.write(b'\n# simulated unreviewed oracle change\n')
            with self.assertRaisesRegex(ValueError, 'Unreviewed scientific oracle: .*C6'):
                verify_oracles(sample)

    def test_other_runtime_cannot_claim_the_observations(self):
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            release_physics.verify('0' * 64)


class InstalledHydrostatics(unittest.TestCase):
    def test_instrument_gravity_and_stated_transfer_gravity(self):
        from tools.corpus_engineering import experiments_pressure_hydrostatics_047_verifier as science
        rows = json.loads((science.APP / "content/esperienze-C2.json").read_bytes())
        sources = {r["id"]: r for r in rows if r["id"] in science.SPECS}
        self.assertEqual({key: science.digest(row) for key, row in sources.items()}, science.READ_SOURCE_SHA256)
        actual = science.runtime_values(sources)
        compared = science.compare_runtime(actual, grade_delivered_question=True)
        self.assertEqual(len(compared), 10)
        self.assertEqual(sum(r["caseCount"] for r in compared.values()), 140)
        for key, result in compared.items():
            self.assertTrue(result["ok"], (key, result["errors"]))
            self.assertTrue(result["requestedTaskAgreement"], key)
        stevino = "SIM-C2-L002-01"
        tasks = actual[stevino]["assessment"]
        self.assertIn("g = 10", tasks[1]["prompt"])
        self.assertEqual(tasks[0]["value"], 19.62)
        self.assertEqual(tasks[1]["value"], 15)
        self.assertIn("10 × 1,5 = 15 kPa", tasks[1]["worked"])
        incorrect = deepcopy(actual)
        incorrect[stevino]["assessment"][1]["value"] = 14.715
        failed = science.compare_runtime(incorrect, grade_delivered_question=True)[stevino]
        self.assertFalse(failed["ok"])
        self.assertFalse(failed["requestedTaskAgreement"])


class InstalledPressureVisibility(unittest.TestCase):
    def test_recorded_browser_geometry_and_screen_projections(self):
        from tools.corpus_engineering.pipeline import sha

        app = release_physics.APP
        request = json.loads((app.parent / '.github/cric-preview-request.json').read_bytes())
        folder = app / 'editorial/reviews/current' / request['runtimeSha256'] / 'observations/protocols/047'
        read = lambda name: json.loads((folder / name).read_bytes())
        review = read('review.json')
        self.assertEqual(review['runtimeProfileSha256'], request['runtimeSha256'])
        for name, checksum in review['files'].items():
            self.assertEqual(sha((folder / name).read_bytes()), checksum, name)
        observed = read('browser-raw.json')
        self.assertEqual(observed['runtimeProfileBefore'], request['runtimeSha256'])
        self.assertEqual(observed['runtimeProfileAfter'], request['runtimeSha256'])
        from tools.corpus_engineering.observed_epoch_20261211 import observed_bytes
        self.assertEqual(observed['protocolSha256'], sha(observed_bytes(folder / 'protocol-observed.mjs.b64')))
        self.assertEqual(observed['terminalStatus'], 'COMPLETED')
        self.assertEqual(observed['errors'], [])
        self.assertEqual(sum(r['kind'] == 'activity' for r in observed['cases']), 40)
        boundaries = [r for r in observed['cases'] if r['kind'] == 'boundary']
        self.assertEqual(len(boundaries), 188)
        for frame in boundaries:
            self.assertEqual(review['files'][Path(frame['screenshot']).name], frame['screenshotSha256'])
        projections = read('label-projection.json')
        self.assertEqual(projections['actualNativeCases'], 94)
        self.assertEqual(projections['candidates'], [])
        census = read('opaque-census.json')
        self.assertEqual(census['actualRuntimeSha256'], review['files']['actual-runtime.json'])
        self.assertEqual(census['frames'], 140)
        self.assertEqual(census['failedFrames'], [])



class ReleaseAcceptance(unittest.TestCase):
    def test_only_the_acceptance_ledger_pointer_may_differ_for_a_preview(self):
        from tools.corpus_engineering.preview_registry import verify_registries

        old = {'batches': [{'id': 'batch', 'questionIds': ['A']}], 'activityBatches': [], 'acceptanceWithdrawals': {'sha256': 'a' * 64}}
        renewed = deepcopy(old)
        renewed['acceptanceWithdrawals']['sha256'] = 'b' * 64
        verify_registries(old, renewed)
        changed = deepcopy(renewed)
        changed['batches'][0]['questionIds'] = ['B']
        with self.assertRaisesRegex(ValueError, 'browser registries differ'):
            verify_registries(old, changed)
        del renewed['acceptanceWithdrawals']
        with self.assertRaisesRegex(ValueError, 'dropped'):
            verify_registries(old, renewed)

    def test_six_renewed_closures_retain_each_original_withdrawal(self):
        from tools.corpus_engineering.acceptance_withdrawals import acceptance_audit, load_ledger
        from tools.corpus_engineering.pipeline import digest, sha

        app = release_physics.APP
        loaded = load_ledger(app)
        expected = json.loads((app.parent / '.github/cric-preview-request.json').read_bytes())['runtimeSha256']
        receipt = json.loads((app / 'editorial/reviews/current' / expected / 'six-acceptance-closures.json').read_bytes())
        original = (app / receipt['priorLedgerPath']).read_bytes()
        self.assertEqual(sha(original), receipt['priorLedger']['sha256'])
        old = {r['recordId']: r for r in json.loads(original)['withdrawals']}
        checks = {r['recordId']: r for r in receipt['closures']}
        self.assertEqual(loaded['ledger'], receipt['currentLedger'])
        self.assertEqual(len(checks), 6)
        self.assertEqual(set(checks), set(old))
        for row in loaded['withdrawals']:
            key = row['recordId']
            without_closure = lambda entry: {k: v for k, v in entry.items() if k != 'closure'}
            self.assertEqual(without_closure(old[key]), without_closure(row))
            self.assertEqual(digest(old[key]['closure']), checks[key]['oldClosureSha256'])
            audited = acceptance_audit({'id': row['batchId']}, {key}, app)['withdrawals']
            self.assertEqual(len(audited), 1)
            self.assertEqual(audited[0]['closure']['runtimeSha256'], expected)
            self.assertEqual(audited[0]['closureSha256'], checks[key]['currentClosureSha256'])
