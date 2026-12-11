"""Offline integration tests: actual ZIP broker; scripted native/provider boundaries."""
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

import broker39
import swarm_runner as sr
from profiles import ROLES, profile

COMPANY = 'f481b77b-34ab-40a9-8e1d-5d7456b74dbd'
PROJECT = '090d98eb-333b-4bba-8c95-236e8fd27dae'
RUN = '7b08bba0-6c8a-4f4d-8b5a-4024061934d0'
AT = '2026-12-11T00:50:00+01:00'


def sha(b): return hashlib.sha256(b).hexdigest()


def bundle(root, role):
    index = ('<html><body>' + '<div class="course"><div class="sample-answer">Dati e risultato verificabile.</div></div>'*6 + '</body></html>').encode()
    files = {'index.html': index, 'diario/index.html': b'<html><body>Diario</body></html>'}
    files.update({f'assets/item-{n}.txt': str(n).encode() for n in range(37)})
    source = ('sorgente italiano verificabile. '*100).encode()
    review = {'_sources/source.txt': source}
    provenance = {'_sources/source.txt': {'observed_at': AT, 'source_sha256': sha(source), 'kind': 'source_snapshot'}}
    plans = []
    for n in range(len(profile(role)['outputs'])-1):
        name = f'review/{role}-{n+1}.txt'
        raw = source.decode()[n*400:(n+1)*400].encode()
        review[name] = raw
        provenance[name] = {'observed_at': AT, 'source':'_sources/source.txt', 'source_sha256':sha(source), 'transform':'exact_unicode_slice', 'character_start':n*400, 'character_end':(n+1)*400}
        plans.append({'name':name,'offset':0,'length':400})
    archive = root/'preview.zip'; reviewzip = root/'review.zip'; manifest = root/'manifest.json'
    for path, content in ((archive, files), (reviewzip, review)):
        with zipfile.ZipFile(path, 'w') as z:
            for k, v in content.items(): z.writestr(k,v)
    spec = {'schema':'cric.preview-review.39.v1','baseSHA':'a'*40,'files':{k:sha(v) for k,v in files.items()},'reviewArchive':'review.zip','reviewArchiveSha256':sha(reviewzip.read_bytes()),'reviewFiles':{k:sha(v) for k,v in review.items()},'provenance':provenance,'readPlans':{role:plans}}
    manifest.write_text(json.dumps(spec))
    p = profile(role)
    config = {'schema':'cric.readonly-swarm.v2','pilot_id':'offline-'+role,'company_id':COMPANY,'project_id':PROJECT,'agent_id':p['agent'],'issue_id':p['issue'],'task':role,'archive':str(archive),'manifest':str(manifest),'archive_sha256':sha(archive.read_bytes()),'manifest_sha256':sha(manifest.read_bytes()),'expires_at':'2026-12-11T23:59:59+01:00','read_plan':plans}
    return config, broker39.Broker(archive, manifest), spec


class Native:
    def __init__(self, config):
        self.run = {'id':RUN,'status':'running','companyId':COMPANY,'agentId':config['agent_id'],'issueId':config['issue_id'],'contextSnapshot':{'projectId':PROJECT}}
        self.overview = {'companyId':COMPANY,'activeIncidents':[], 'policies':[dict(scopeType=s,scopeId=i,isActive=True,metric='billed_cents',status='ok',hardStopEnabled=True,unpricedUsagePolicy='block',unpricedEventCount=0,pendingRunCount=3,paused=False,remainingAmount=v) for s,i,v in [('company',COMPANY,843),('project',PROJECT,643),('agent',config['agent_id'],300)]]}
        self.calls = []
    def __call__(self,path):
        self.calls.append(path)
        return copy.deepcopy(self.overview if path.endswith('/budgets/overview') else self.run)


class Provider:
    def __init__(self, mutate=None): self.posts=[]; self.mutate=mutate; self.available=True
    def __call__(self,method,path,body):
        if method=='GET': return {'data':[{'id':sr.MODEL}] if self.available else []},{'httpStatus':200}
        self.posts.append(copy.deepcopy(body))
        if body['tool_choice']=='none':
            output=[{'type':'message','role':'assistant','content':[{'type':'output_text','text':('Rapporto simulato per test offline. Nessuna inferenza reale. La prova verifica il broker, i limiti e la provenienza delle letture. '*5)}]}]
        else:
            schema=body['tools'][0]['parameters']['properties']
            args={k:v['enum'][0] for k,v in schema.items()}
            output=[{'type':'function_call','id':'fc_'+str(len(self.posts)),'call_id':'call_'+str(len(self.posts)),'name':'read_text','arguments':json.dumps(args)}]
        response={'id':'resp_offline_'+str(len(self.posts)),'model':sr.MODEL,'service_tier':'default','status':'completed','usage':{'input_tokens':100,'input_tokens_details':{'cached_tokens':10},'output_tokens':40},'output':output}
        if self.mutate: self.mutate(response,len(self.posts))
        return response, {'httpStatus':200,'requestId':'req_offline'}


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.setup_role('luna-links')
    def setup_role(self,role):
        sr.configure_profile(role)
        folder=self.root/role; folder.mkdir(exist_ok=True)
        self.config,self.broker,self.spec=bundle(folder,role)
        self.native=Native(self.config); self.provider=Provider(); self.events=[]
        self.spool=folder/'spool'
        self.env={'PAPERCLIP_RUN_ID':RUN,'PAPERCLIP_AGENT_ID':self.config['agent_id']}
    def runner(self):
        return sr.Runner(self.config,self.broker,self.native,self.provider,self.spool,env=self.env,clock=lambda:dt.datetime.fromisoformat(AT),emit=self.events.append)
    def test_all_nine_profiles_positive_real_broker(self):
        for role in ROLES:
            with self.subTest(role=role):
                self.setup_role(role)
                path=self.runner().run(); result=json.loads(path.read_text())
                self.assertEqual(len(result['readEvidence']),len(profile(role)['outputs'])-1)
                self.assertEqual(result['requestCount'],len(profile(role)['outputs']))
                self.assertEqual(result['model'],profile(role)['model'])
                self.assertEqual(result['issueId'],profile(role)['issue'])
                self.assertEqual([x['max_output_tokens'] for x in self.provider.posts],list(profile(role)['outputs']))
                self.assertEqual(self.provider.posts[-1]['tool_choice'],'none')
                self.assertTrue(all(x['tool_choice']=={'type':'function','name':'read_text'} for x in self.provider.posts[:-1]))
                self.assertEqual(result['humanApproval'],'NOT_RUN')
                self.assertEqual(result['usage']['input_tokens'],100*len(self.provider.posts))
                self.assertLessEqual(sum(sr.TURN_RESERVES),sr.PILOT_CAP)
                self.assertTrue(all(e['sha256'] in result['reportMarkdown'] for e in result['readEvidence']))
    def test_reserves_exact(self):
        for role,expected in [('luna-links','0.043644'),('sol-oracle','0.87288'),('astra-synthesis','2.4096')]:
            sr.configure_profile(role); self.assertEqual(sum(sr.TURN_RESERVES),sr.decimal.Decimal(expected))
    def test_eight_distinct_agents_and_issues(self):
        rows=[profile(r) for r in ROLES if r!='astra-synthesis']
        self.assertEqual(len({r['agent'] for r in rows}),8); self.assertEqual(len({r['issue'] for r in rows}),8)
        self.assertNotIn('AND-276',{r['ticket'] for r in rows}); self.assertNotIn('AND-273',{r['ticket'] for r in rows})
    def test_pending_receipts_do_not_create_false_hold(self): self.assertEqual(self.runner().preflight(),RUN)
    def test_native_unpriced_blocks(self):
        self.native.overview['policies'][1]['unpricedEventCount']=1
        with self.assertRaises(sr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)
    def test_hardstop_required(self):
        self.native.overview['policies'][1]['hardStopEnabled']=False
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_historic_buffer_preserved(self):
        self.native.overview['policies'][1]['remainingAmount']=118
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_identity_mismatch(self):
        self.env['PAPERCLIP_AGENT_ID']=COMPANY
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_wrong_role_issue(self):
        self.config['issue_id']=PROJECT
        with self.assertRaises(sr.Rejected): self.runner()
    def test_native_issue_mismatch(self):
        self.native.run['issueId']=PROJECT
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_not_running(self):
        self.native.run['status']='queued'
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_manifest_plan_mismatch(self):
        self.config['read_plan']=copy.deepcopy(self.config['read_plan']); self.config['read_plan'][0]['length']=399
        with self.assertRaises(sr.Rejected): self.runner()
    def test_model_unavailable_no_post(self):
        self.provider.available=False
        with self.assertRaises(sr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)
    def test_unknown_provider_outcome_no_retry(self):
        def fail(response,n): raise TimeoutError('offline timeout')
        self.provider.mutate=fail
        with self.assertRaises(sr.UnknownBilling): self.runner().run()
        self.assertEqual(len(self.provider.posts),1); self.assertTrue((self.spool/'UNKNOWN.json').exists())
    def test_wrong_returned_model_holds(self):
        self.provider.mutate=lambda r,n:r.update(model='another-model')
        with self.assertRaises(sr.UnknownBilling): self.runner().run()
        self.assertEqual(len(self.provider.posts),1)
    def test_incomplete_response_preserves_usage_no_retry(self):
        self.provider.mutate=lambda r,n:r.update(status='incomplete')
        with self.assertRaises(sr.Rejected): self.runner().run()
        self.assertEqual(len(self.provider.posts),1); self.assertTrue((self.spool/RUN/'01-usage.json').exists())
    def test_wrong_read_args_rejected(self):
        def change(r,n): r['output'][0]['arguments']=json.dumps({'name':'/etc/passwd','offset':0,'length':400})
        self.provider.mutate=change
        with self.assertRaises(sr.Rejected): self.runner().run()
        self.assertFalse((self.spool/RUN/'01-tool.json').exists())
    def test_shell_tool_rejected(self):
        self.provider.mutate=lambda r,n:r['output'][0].update(name='exec_shell')
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_early_final_without_two_reads_rejected(self):
        self.provider.mutate=lambda r,n:r.update(output=[{'type':'message','content':[{'type':'output_text','text':'x'*500}]}])
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_dispatch_partial_usage_not_resolved(self):
        old=self.spool/'old'; old.mkdir(parents=True)
        (old/'01-dispatch.json').write_text('{}'); (old/'01-usage.json').write_text('{}')
        with self.assertRaises(sr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)
    def test_dispatch_truncated_usage_not_resolved(self):
        old=self.spool/'old'; old.mkdir(parents=True)
        (old/'01-dispatch.json').write_text('{}'); (old/'01-usage.json').write_text('{')
        with self.assertRaises(sr.Rejected): self.runner().run()
    def test_input_byte_cap(self):
        with self.assertRaises(sr.Rejected): self.runner().payload([{'role':'user','content':'x'*24000}],1)
    def test_no_replay_after_completed_run(self):
        self.runner().run(); self.env['PAPERCLIP_RUN_ID']='7b08bba0-6c8a-4f4d-8b5a-4024061934d1'; self.native.run['id']=self.env['PAPERCLIP_RUN_ID']
        with self.assertRaises(FileExistsError): self.runner().run()
        self.assertEqual(len(self.provider.posts),3)
    def test_source_hash_corruption_rejected(self):
        path=Path(self.config['archive']); raw=path.read_bytes(); path.write_bytes(raw[:-10]+b'wrongbytes')
        with self.assertRaises(Exception): broker39.Broker(path,self.config['manifest'])
    def test_review_hash_corruption_rejected(self):
        p=Path(self.config['manifest']).parent/'review.zip'; p.write_bytes(b'changed')
        with self.assertRaises(ValueError): broker39.Broker(self.config['archive'],self.config['manifest'])
    def test_exact_slice_cannot_be_fabricated(self):
        self.spec['provenance']['review/luna-links-1.txt']['character_start']=1
        Path(self.config['manifest']).write_text(json.dumps(self.spec))
        with self.assertRaises(ValueError): broker39.Broker(self.config['archive'],self.config['manifest'])
    def test_relative_path_guard(self):
        for bad in ['../secret','/absolute','a/../secret','a\\secret']:
            with self.assertRaises(ValueError): broker39.safe_rel(bad)
    def test_stop_file(self):
        stop=self.root/'STOP'; stop.touch(); r=self.runner(); r.stop_paths=[stop]
        with self.assertRaises(sr.Rejected): r.run()
        self.assertFalse(self.provider.posts)


if __name__=='__main__': unittest.main(verbosity=2)
