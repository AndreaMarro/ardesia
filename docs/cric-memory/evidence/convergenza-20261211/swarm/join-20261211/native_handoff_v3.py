"""Deterministic coordinator hook after a complete model report, before exit.

Not an LLM tool. It may read the current run and its assigned issue and PATCH
only that issue to in_review with a fixed evidence comment. No reassignment
while the run is active: Paperclip cancels agent-to-agent self reassignment.
The root coordinator transfers the review owner after the process succeeds.
"""
import hashlib
import http.client
import json
import os
from pathlib import Path
import sys
import uuid

import swarm_runner as sr
from profiles import profile

LEAD='74efe95f-3bea-40c2-b62e-eaf4a204bbe1'
BASE=Path(__file__).resolve().parent

def comment_id(run_id):
    sr.require(sr.valid_uuid(run_id), 'invalid handoff correlation run')
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'cric-handoff:'+run_id))


class NativeHandoffHttp:
    def __init__(self,key,run_id,issue_id):
        sr.require(isinstance(key,str) and key and '\r' not in key and '\n' not in key,'managed native key missing')
        sr.require(sr.valid_uuid(run_id) and sr.valid_uuid(issue_id),'invalid handoff UUID')
        self.key=key; self.run_id=run_id; self.issue_id=issue_id
    def __call__(self,method,path,body=None):
        allowed={("GET","/api/heartbeat-runs/"+self.run_id),("GET","/api/issues/"+self.issue_id),("PATCH","/api/issues/"+self.issue_id)}
        sr.require((method,path) in allowed,'handoff route not permitted')
        if method=='PATCH':
            sr.require(isinstance(body,dict) and set(body)=={'status','comment','commentClientRequestId'} and body['status']=='in_review','handoff mutation outside scope')
            sr.require(isinstance(body['comment'],str) and len(body['comment'])<=4000 and body['commentClientRequestId']==comment_id(self.run_id),'invalid correlated comment')
        else: sr.require(body is None,'read has unexpected body')
        connection=http.client.HTTPConnection('127.0.0.1',3100,timeout=12)
        try:
            connection.request(method,path,body=None if body is None else sr.canonical(body),headers={'Authorization':'Bearer '+self.key,'X-Paperclip-Run-Id':self.run_id,'Origin':'http://127.0.0.1:3100','Content-Type':'application/json','Accept':'application/json'})
            response=connection.getresponse(); raw=response.read(4000001)
            sr.require(response.status==200,'native handoff '+method+' '+path+' returned HTTP '+str(response.status))
            sr.require(len(raw)<=4000000,'native handoff response too large')
            return sr.parse_json(raw)
        finally: connection.close()


def perform(config,run_dir,env,http):
    sr.configure_profile(config['task']); sr.validate_config(config)
    p=profile(config['task']); run_id=env.get('PAPERCLIP_RUN_ID')
    sr.require(sr.valid_uuid(run_id) and env.get('PAPERCLIP_AGENT_ID')==p['agent'],'handoff managed identity mismatch')
    run_dir=Path(run_dir)
    sr.require(run_dir.name==run_id,'handoff result directory mismatch')
    sr.require(not (run_dir.parent/'UNKNOWN.json').exists(),'unresolved provider outcome')
    result=sr.parse_json((run_dir/'result.json').read_bytes())
    report=(run_dir/'report.md').read_bytes(); report_sha=hashlib.sha256(report).hexdigest()
    manifest=sr.parse_json(Path(config['manifest']).read_bytes())
    sr.require(sr.sha(Path(config['manifest']).read_bytes())==config['manifest_sha256'],'handoff manifest changed')
    sr.require(result['status']=='MODEL_REPORT_READY_REVIEW_REQUIRED' and result['model']==p['model'] and result['role']==p['role'] and result['runId']==run_id and result['issueId']==p['issue'],'handoff result identity mismatch')
    sr.require(result['sourceSha']==manifest['baseSHA'] and result['archiveSha256']==config['archive_sha256'],'handoff source mismatch')
    sr.require(result['reportMarkdown']==report.decode() and result['requestCount']==sr.MAX_TURNS,'handoff report incomplete')
    sr.require(len(result['readEvidence'])==len(config['read_plan']),'handoff reads incomplete')
    for read,plan in zip(result['readEvidence'],config['read_plan']):
        sr.require(read['name']==plan['name'] and read['offset']==plan['offset'] and read['characters']==plan['length'] and read['sha256']==manifest['reviewFiles'][read['name']],'handoff read evidence mismatch')
    total=dict(input_tokens=0,cached_input_tokens=0,output_tokens=0); provider_ids=[]
    for turn in range(1,sr.MAX_TURNS+1):
        response=sr.parse_json((run_dir/f'{turn:02d}-provider.json').read_bytes())['response']
        receipt=sr.parse_json((run_dir/f'{turn:02d}-usage.json').read_bytes())
        sr.require(response.get('model')==p['model'] and response.get('status')=='completed' and response.get('service_tier')=='default','handoff provider result not completed')
        usage=sr.extract_usage(response)
        sr.require(receipt.get('billingState')=='usage_received' and receipt.get('providerResponseId')==response.get('id') and receipt.get('usage')==usage,'handoff usage not reconciled')
        for key in total: total[key]+=usage[key]
        provider_ids.append(response['id'])
    sr.require(total==result['usage'],'handoff aggregate usage mismatch')
    run=http('GET','/api/heartbeat-runs/'+run_id)
    sr.require(run.get('id')==run_id and run.get('status')=='running' and run.get('agentId')==p['agent'] and run.get('companyId')==config['company_id'] and run.get('issueId')==p['issue'],'handoff current native run mismatch')
    # This deployed adapter is legacy Codex JSONL. Native-mode workflows must
    # use paperclip_finish; never attempt REST to circumvent their execution lock.
    sr.require(run.get('runtimeMode')=='legacy','native-mode handoff requires paperclip_finish; coordinator review required')
    issue=http('GET','/api/issues/'+p['issue'])
    sr.require(issue.get('id')==p['issue'] and issue.get('companyId')==config['company_id'] and issue.get('assigneeAgentId')==p['agent'],'handoff issue ownership changed')
    sr.require(issue.get('status') in ('todo','in_progress','in_review'),'handoff would change a blocked or terminal issue')
    receipt_path=run_dir/'native-handoff.json'
    if receipt_path.exists():
        prior=sr.parse_json(receipt_path.read_bytes())
        sr.require(prior['run_id']==run_id and prior['report_sha256']==report_sha and issue['status']=='in_review','handoff prior receipt mismatch')
        return prior
    intent=run_dir/'native-handoff-intent.json'
    sr.require(not intent.exists(),'prior handoff outcome needs coordinator reconciliation; no automatic PATCH retry')
    comment='Consegna deterministica del rapporto — '+sr.stamp()+'.\n\nRuolo '+p['role']+', run '+run_id+', modello '+p['model']+'. Rapporto completo prodotto su snapshot '+result['sourceSha']+'; '+str(sr.MAX_TURNS)+' POST e '+str(len(result['readEvidence']))+' letture con ricevute.\n\nArtefatto '+str(run_dir/'report.md')+'; SHA256 '+report_sha+'.\n\nIl rapporto richiede revisione: owner effettivo Astra nella chat; revisore nativo designato '+LEAD+'. L’assegnazione resta al worker fino all’uscita per non cancellare il suo run; il coordinatore la trasferisce dopo succeeded. Copertura limitata agli input dichiarati, nessuna approvazione umana o scientifica dell’intero corpus e nessuna modifica al prodotto. Il costo sarà registrato dalla contabilità nativa; questa consegna non è una fattura. Stato richiesto in_review, mai done; gate finali invariati.'
    body={'status':'in_review','comment':comment,'commentClientRequestId':comment_id(run_id)}
    sr.immutable(intent,{'at':sr.stamp(),'run_id':run_id,'issue_id':p['issue'],'report_sha256':report_sha,'body':body})
    updated=http('PATCH','/api/issues/'+p['issue'],body)
    sr.require(updated.get('status')=='in_review' and updated.get('assigneeAgentId')==p['agent'],'handoff response did not preserve own assignment')
    receipt={'observed_at':sr.stamp(),'status':'NATIVE_REVIEW_DISPOSITION_RECORDED','run_id':run_id,'role':p['role'],'issue_id':p['issue'],'agent_id':p['agent'],'designated_reviewer_agent_id':LEAD,'source_sha':result['sourceSha'],'report_sha256':report_sha,'provider_response_ids':provider_ids,'issue_status':'in_review','assignment_change':'DEFERRED_UNTIL_RUN_SUCCEEDED','billing_authority':'native Paperclip accounting; not this receipt','provider_requests_dispatched':0,'product_mutation':False}
    sr.immutable(receipt_path,receipt)
    return receipt


def main():
    sr.require(len(sys.argv)==2 and sys.argv[1] in sr.ROLES,'fixed handoff role required')
    role=sys.argv[1]; config=sr.parse_json((BASE/role/'live-config.json').read_bytes()); run_id=os.environ.get('PAPERCLIP_RUN_ID')
    transport=NativeHandoffHttp(os.environ.get('PAPERCLIP_API_KEY'),run_id,config['issue_id'])
    directory=BASE/role/'live-spool'/run_id
    try:
        receipt=perform(config,directory,os.environ,transport)
        return 0
    except Exception as error:
        if directory.is_dir() and not (directory/'native-handoff-failure.json').exists():
            sr.immutable(directory/'native-handoff-failure.json',{'at':sr.stamp(),'status':'COORDINATOR_HANDOFF_REQUIRED','errorType':type(error).__name__,'message':str(error)[:250],'provider_requests_dispatched':0})
        raise


if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception as error:
        print('CRIC handoff requires coordinator: '+type(error).__name__+': '+str(error)[:250],file=sys.stderr)
        raise SystemExit(2)
