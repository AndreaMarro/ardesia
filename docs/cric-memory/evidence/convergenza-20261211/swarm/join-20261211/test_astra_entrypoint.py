"""Offline approval contract checks; no native or provider HTTP calls."""
import copy
from pathlib import Path
import tempfile
from unittest import mock
import unittest
import uuid

import astra_entrypoint as entry
import swarm_runner as sr


class AstraReviewTests(unittest.TestCase):
    def setUp(self):
        self.selection=b'{"fixture":"offline"}'
        records=[{'run_id':str(uuid.UUID(int=i+1)),'sha256':str(i)*64,'native_status':'succeeded' if i<4 else 'failed','coordinator_recovery_sha256':None if i<4 else 'a'*64,'report_observed_at':'2026-12-11T01:10:00+01:00'} for i in range(8)]
        self.manifest={'provenance':{'review/astra-join.txt':{'source_records':records}}}
        self.config={'manifest_sha256':'b'*64}
        self.approval={'schema':'cric.astra-join-review.v1','observed_at':'2026-12-11T01:20:00+01:00','reviewer':'Astra / root','decision':'approved_for_synthesis','full_reports_reviewed':8,'manifest_sha256':'b'*64,'selection_sha256':sr.sha(self.selection),'recovered_reports':[{'run_id':r['run_id'],'report_sha256':r['sha256'],'coordinator_recovery_sha256':r['coordinator_recovery_sha256']} for r in records if r['native_status']=='failed']}
    def check(self):return entry.validate_review(self.approval,self.config,self.manifest,self.selection)
    def test_approved_exact_candidate_positive(self):self.assertTrue(self.check())
    def test_unapproved_rejected(self):
        self.approval['decision']='pending'
        with self.assertRaises(sr.Rejected):self.check()
    def test_wrong_root_or_partial_read_rejected(self):
        for field,value in [('reviewer','worker'),('full_reports_reviewed',7)]:
            with self.subTest(field=field):
                original=self.approval[field];self.approval[field]=value
                with self.assertRaises(sr.Rejected):self.check()
                self.approval[field]=original
    def test_changed_selection_rejected(self):
        self.selection+=b' '
        with self.assertRaises(sr.Rejected):self.check()
    def test_changed_manifest_rejected(self):
        self.config['manifest_sha256']='c'*64
        with self.assertRaises(sr.Rejected):self.check()
    def test_unreviewed_recovery_rejected(self):
        self.approval['recovered_reports'].pop()
        with self.assertRaises(sr.Rejected):self.check()
    def test_wrong_recovery_receipt_rejected(self):
        self.approval['recovered_reports'][0]['coordinator_recovery_sha256']='f'*64
        with self.assertRaises(sr.Rejected):self.check()
    def test_review_predating_report_rejected(self):
        self.approval['observed_at']='2026-12-11T01:00:00+01:00'
        with self.assertRaises(sr.Rejected):self.check()
    def test_undated_review_rejected(self):
        self.approval['observed_at']='2026-12-11T01:20:00'
        with self.assertRaises(sr.Rejected):self.check()
    def test_duplicate_run_rejected(self):
        records=self.manifest['provenance']['review/astra-join.txt']['source_records'];records[1]['run_id']=records[0]['run_id']
        with self.assertRaises(sr.Rejected):self.check()
    def test_missing_approval_stops_before_runner(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder);(base/'astra-synthesis').mkdir();manifest=sr.canonical(self.manifest);(base/'manifest.json').write_bytes(manifest)
            config={'manifest':str(base/'manifest.json'),'manifest_sha256':sr.sha(manifest)}
            (base/'astra-synthesis/live-config.json').write_bytes(sr.canonical(config))
            with mock.patch.object(entry,'BASE',base),mock.patch('sys.argv',['entrypoint.py','astra-synthesis']),mock.patch.object(sr,'main') as runner:
                with self.assertRaises(FileNotFoundError):entry.main()
                runner.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
