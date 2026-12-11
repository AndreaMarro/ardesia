"""Join rejects missing/altered evidence; provider calls below are scripted tests."""
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
from unittest import mock
import unittest
import uuid

import prepare_join as join
from profiles import ROLES, profile
import swarm_runner as sr
from test_swarm_runner import bundle,Native,Provider,COMPANY


class JoinTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.runs={};workers=[];rows=[]
        for i,role in enumerate(r for r in ROLES if r!='astra-synthesis'):
            generation='swarm-v1' if role in ('luna-links','luna-index','luna-negatives','luna-claims') else 'swarm-v2'
            folder=self.root/generation/role;folder.mkdir(parents=True)
            sr.configure_profile(role); config,broker,spec=bundle(folder,role)
            (folder/'live-config.json').write_bytes(sr.canonical(config)+b'\n')
            run=str(uuid.UUID(int=i+1));native=Native(config);native.run['id']=run
            result_path=sr.Runner(config,broker,native,Provider(),folder/'live-spool',env={'PAPERCLIP_RUN_ID':run,'PAPERCLIP_AGENT_ID':config['agent_id']},clock=lambda:dt.datetime.fromisoformat('2026-12-11T00:50:00+01:00'),emit=lambda x:None).run()
            report=result_path.with_name('report.md').read_bytes();p=profile(role)
            self.runs[run]={'status':'succeeded','agentId':p['agent'],'issueId':p['issue'],'companyId':COMPANY,'usageJson':{'model':p['model'],'costUsdExact':'0.001','costStatus':'estimated'}}
            workers.append({'role':role,'generation':generation,'agent_id':p['agent'],'issue_id':p['issue'],'ticket':p['ticket'],'config_sha256':hashlib.sha256((folder/'live-config.json').read_bytes()).hexdigest()})
            rows.append({'role':role,'run_id':run,'report_sha256':hashlib.sha256(report).hexdigest(),'excerpts':['Rapporto simulato per test offline. Nessuna inferenza reale.']})
        self.selection={'observed_at':sr.stamp(),'reviewer':'offline test fixture','reports':rows}
        self.registry={'schema':'cric.completed-review-collection.v1','source_commit':'a'*40,'workers':workers}
    def collect(self):
        with mock.patch.object(join,'SOURCE','a'*40): return join.collect(self.selection,self.registry,native_get=lambda x:self.runs[x],root=self.root)
    def recover(self,index=0):
        row=self.selection['reports'][index]; entry=self.registry['workers'][index]; run=row['run_id']; p=profile(row['role'])
        self.runs[run].update(status='failed',error='CRIC handoff requires coordinator: Rejected: native handoff PATCH /api/issues/'+p['issue']+' returned HTTP 400')
        recovery={'status':'COORDINATOR_HANDOFF_RECOVERED_NATIVE_FAILURE_RETAINED','native_run_status':'failed','native_original_failure_preserved':True,'failure_stage':'native_handoff_only','failure_http_status':400,'new_provider_requests':0,'run_id':run,'role':row['role'],'issue_id':p['issue'],'report_sha256':row['report_sha256'],'source_commit':'a'*40,'issue_status':'in_review','review_owner_agent_id':'74efe95f-3bea-40c2-b62e-eaf4a204bbe1'}
        path=self.root/entry['generation']/row['role']/'live-spool'/run/'coordinator-recovery.json'
        path.write_text(json.dumps(recovery));return path,recovery
    def test_eight_completed_cross_generation_positive(self):
        files,prov,records,length=self.collect()
        self.assertEqual(len(records),8);self.assertLessEqual(length,12000)
        self.assertIn('Non equivale alla lettura integrale',files['review/astra-join.txt'].decode())
        self.assertEqual({x['generation'] for x in records},{'swarm-v1','swarm-v2'})
        self.assertTrue(all(x['native_cost_usd_exact']=='0.001' and x['cost_is_invoice'] is False for x in records))
    def test_missing_eighth_report_rejected(self):
        self.selection['reports'].pop()
        with self.assertRaises(AssertionError):self.collect()
    def test_duplicate_run_rejected(self):
        self.selection['reports'][1]['run_id']=self.selection['reports'][0]['run_id']
        with self.assertRaises(AssertionError):self.collect()
    def test_nonverbatim_excerpt_rejected(self):
        self.selection['reports'][0]['excerpts']=['invented model conclusion']
        with self.assertRaises(AssertionError):self.collect()
    def test_failed_native_run_rejected(self):
        self.runs[self.selection['reports'][0]['run_id']]['status']='failed'
        with self.assertRaises(AssertionError):self.collect()
    def test_old_issue_mapping_rejected(self):
        self.registry['workers'][-1]['issue_id']=COMPANY
        with self.assertRaises(AssertionError):self.collect()
    def test_wrong_report_hash_rejected(self):
        self.selection['reports'][0]['report_sha256']='f'*64
        with self.assertRaises(AssertionError):self.collect()
    def test_selection_before_report_rejected(self):
        self.selection['observed_at']='2026-12-10T00:00:00+01:00'
        with self.assertRaises(AssertionError):self.collect()
    def test_exact_handoff_recovery_preserves_failure_positive(self):
        path,_=self.recover();files,_,records,_=self.collect()
        self.assertEqual(records[0]['native_status'],'failed')
        self.assertEqual(records[0]['coordinator_recovery_sha256'],hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertIn('senza cambiare lo stato originale',files['review/astra-join.txt'].decode())
    def test_failed_run_without_recovery_rejected(self):
        path,_=self.recover();path.unlink()
        with self.assertRaises(FileNotFoundError):self.collect()
    def test_unrelated_native_failure_not_recovered(self):
        self.recover();self.runs[self.selection['reports'][0]['run_id']]['error']='provider result incomplete'
        with self.assertRaises(AssertionError):self.collect()
    def test_recovery_with_new_model_call_rejected(self):
        path,record=self.recover();record['new_provider_requests']=1;path.write_text(json.dumps(record))
        with self.assertRaises(AssertionError):self.collect()
    def test_recovery_report_mismatch_rejected(self):
        path,record=self.recover();record['report_sha256']='f'*64;path.write_text(json.dumps(record))
        with self.assertRaises(AssertionError):self.collect()
    def test_recovery_not_in_review_rejected(self):
        path,record=self.recover();record['issue_status']='done';path.write_text(json.dumps(record))
        with self.assertRaises(AssertionError):self.collect()
    def test_incomplete_provider_receipt_after_recovery_rejected(self):
        path,_=self.recover();provider_path=path.parent/'03-provider.json';provider=json.loads(provider_path.read_text());provider['response']['status']='incomplete';provider_path.write_text(json.dumps(provider))
        with self.assertRaises(AssertionError):self.collect()
    def test_coordinator_context_is_labeled_not_worker_quote(self):
        self.selection['coordinator_context']='Other primary receipts were reviewed by root; not read in worker sample.'
        files,_,_,_=self.collect();text=files['review/astra-join.txt'].decode()
        self.assertIn('Contesto riferito dal coordinatore, distinto dagli estratti',text)
        self.assertIn(self.selection['coordinator_context'],text)


if __name__=='__main__':unittest.main(verbosity=2)
