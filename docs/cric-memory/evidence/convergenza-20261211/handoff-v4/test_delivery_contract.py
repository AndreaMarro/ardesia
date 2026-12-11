"""Offline regression tests. All identities and API observations below are fixtures."""
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import unittest
import tempfile
from unittest.mock import Mock
import uuid

import delivery_contract as dc


def ident(number):
    return str(uuid.UUID(int=number))


def fixture():
    now = dt.datetime.fromisoformat('2026-12-11T03:03:00+01:00')
    gate = dict(id=ident(5),companyId=ident(1),projectId=ident(2),status='blocked',statusVersion=7,
                assigneeAgentId=None,assigneeUserId='fixture-real-board-owner',reviewPolicy='human_only',
                executionPolicy={'requiredQualityReview':{'version':1,'deliverables':[{'key':'final','label':'Prodotto'}]}},executionState=None)
    description = 'Incarico limitato a produrre e registrare il rapporto. Il prodotto resta al gate distinto. cric-delivery-v4:' + ident(6)
    contract = dict(schema='cric.report-delivery.v4',mode='report_only',workMode='model_report',dispatchMode='single_explicit',deliverable='bounded_report',issueScope='board',id=ident(6),
                    issuedAt='2026-12-11T03:02:00+01:00',expiresAt='2026-12-11T03:30:00+01:00',newIssueNotBefore='2026-12-11T03:00:00+01:00',
                    companyId=ident(1),projectId=ident(2),producerAgentId=ident(3),reportIssueId=ident(4),finalGateIssueId=ident(5),
                    inputManifestSHA256='a'*64,entrypointSHA256='b'*64,reportTitle='Rapporto · verifica indipendente della memoria',
                    reportDescriptionSHA256=hashlib.sha256(description.encode()).hexdigest(),finalGateFingerprint=dc.gate_fingerprint(gate))
    pinned = dc.digest(contract)
    task = dict(id=ident(4),companyId=ident(1),projectId=ident(2),scope='board',status='in_progress',statusVersion=1,
                assigneeAgentId=ident(3),assigneeUserId=None,createdAt='2026-12-11T03:01:00+01:00',title=contract['reportTitle'],description=description,
                parentId=None,blockedBy=[],blocks=[],executionPolicy=None,executionState=None,reviewPolicy=None)
    snapshot = dict(observedAt=now.isoformat(),reportIssue=task,finalGate=gate,
                    run=dict(id=ident(7),status='running',runtimeMode='legacy',companyId=ident(1),agentId=ident(3),issueId=ident(4),contextSnapshot={'projectId':ident(2)}),
                    launcher=dict(kind='cric-report-delivery-v4',issueId=ident(4),agentId=ident(3),contractSHA256=pinned,entrypointSHA256='b'*64,timerEnabled=False,wakeOnDemand=True,maxConcurrentRuns=1,lease={'contractSHA256':pinned,'runId':ident(7)}),
                    reportDocumentState={'path':'/api/issues/'+ident(4)+'/documents/report','status':404,'observedAt':now.isoformat()})
    report = ('# Rapporto di prova offline\n\n' + 'Questo testo è una fixture, non una revisione eseguita da un modello.\n'*8).encode()
    artifact = dict(modelState='completed',usageReconciled=True,runId=ident(7),issueId=ident(4),inputManifestSHA256='a'*64,
                    reportSHA256=hashlib.sha256(report).hexdigest(),document=dict(id=ident(8),issueId=ident(4),companyId=ident(1),
                    key='report',format='markdown',latestRevisionId=ident(9),body=report.decode()))
    return contract,pinned,snapshot,report,artifact,now


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.contract,self.pinned,self.snapshot,self.report,self.artifact,self.now = fixture()

    def admit(self):
        return dc.preflight(self.contract,self.pinned,self.snapshot,self.now)

    def plan(self):
        return dc.plan_delivery(self.contract,self.admit(),self.snapshot,self.artifact,self.report,self.now)

    def rejected_before_cost(self):
        provider = Mock(return_value='SHOULD_NOT_RUN')
        with self.assertRaises((dc.Rejected,KeyError,ValueError)):
            dc.call_bounded_provider(self.contract,self.pinned,lambda:self.snapshot,provider,self.now)
        provider.assert_not_called()

    def test_valid_preflight_precedes_one_provider_callback(self):
        events=[]
        def read(): events.append('native-read'); return self.snapshot
        def provider(): events.append('provider'); return 'fixture-result'
        admission,result=dc.call_bounded_provider(self.contract,self.pinned,read,provider,self.now)
        self.assertEqual(events,['native-read','provider'])
        self.assertEqual(result,'fixture-result')
        self.assertEqual(admission.report_issue_id,ident(4))

    def test_contract_hash_change_prevents_cost(self):
        self.contract['expiresAt']='2026-12-12T03:30:00+01:00';self.rejected_before_cost()

    def test_stale_observation_prevents_cost(self):
        self.snapshot['observedAt']='2026-12-11T03:00:00+01:00';self.rejected_before_cost()

    def test_missing_gate_snapshot_prevents_cost(self):
        del self.snapshot['finalGate']['reviewPolicy'];self.rejected_before_cost()

    def test_native_mode_requires_native_finish_not_rest(self):
        self.snapshot['run']['runtimeMode']='native';self.rejected_before_cost()

    def test_wrong_run_issue_prevents_cost(self):
        self.snapshot['run']['issueId']=ident(5);self.rejected_before_cost()

    def test_old_ticket_wrapper_prevents_cost(self):
        self.snapshot['launcher']['issueId']='1c0aebc4-a362-4ced-80fd-594d3f5c9571';self.rejected_before_cost()

    def test_disabled_demand_wake_is_not_a_prepared_dispatch(self):
        self.snapshot['launcher']['wakeOnDemand']=False;self.rejected_before_cost()

    def test_enabled_timer_prevents_cost(self):
        self.snapshot['launcher']['timerEnabled']=True;self.rejected_before_cost()

    def test_parallel_runs_not_admitted(self):
        self.snapshot['launcher']['maxConcurrentRuns']=2;self.rejected_before_cost()

    def test_other_run_lease_prevents_cost(self):
        self.snapshot['launcher']['lease']['runId']=ident(99);self.rejected_before_cost()

    def test_atomic_lease_rejects_another_run_and_keeps_same_run(self):
        with tempfile.TemporaryDirectory() as folder:
            first=dc.claim_launch_lease(folder,self.pinned,ident(7),self.now)
            self.assertEqual(dc.claim_launch_lease(folder,self.pinned,ident(7),self.now),first)
            with self.assertRaises(dc.Rejected):dc.claim_launch_lease(folder,self.pinned,ident(99),self.now)

    def test_existing_document_prevents_cost_and_registration(self):
        self.snapshot['reportDocumentState']['status']=200;self.rejected_before_cost()
        with self.assertRaises(dc.Rejected):dc.plan_report_registration(self.contract,self.admit(),self.snapshot,self.report,self.now)

    def test_wrong_executable_prevents_cost(self):
        self.snapshot['launcher']['entrypointSHA256']='c'*64;self.rejected_before_cost()

    def test_historical_issue_cannot_be_relabelled(self):
        self.snapshot['reportIssue']['createdAt']='2026-12-10T23:59:00+01:00';self.rejected_before_cost()

    def test_broad_feature_title_prevents_cost(self):
        self.snapshot['reportIssue']['title']='Completa tutto il prodotto e pubblica';self.rejected_before_cost()

    def test_contract_requires_explicit_board_scope(self):
        for value in [None,'task','agent','channel','chat']:
            with self.subTest(value=value):
                self.contract['issueScope']=value
                self.pinned=dc.digest(self.contract)
                self.snapshot['launcher']['contractSHA256']=self.pinned
                self.snapshot['launcher']['lease']['contractSHA256']=self.pinned
                self.rejected_before_cost()

    def test_old_task_or_other_native_scope_prevents_cost(self):
        for value in ['task','agent','channel','chat',None]:
            with self.subTest(value=value):
                self.snapshot['reportIssue']['scope']=value
                self.rejected_before_cost()

    def test_unassigned_gate_cannot_be_admitted_even_when_pinned(self):
        self.snapshot['finalGate']['assigneeAgentId']=None
        self.snapshot['finalGate']['assigneeUserId']=None
        self.contract['finalGateFingerprint']=dc.gate_fingerprint(self.snapshot['finalGate'])
        self.pinned=dc.digest(self.contract)
        self.snapshot['launcher']['contractSHA256']=self.pinned
        self.snapshot['launcher']['lease']['contractSHA256']=self.pinned
        self.rejected_before_cost()

    def test_human_quality_policy_on_report_is_not_weakened(self):
        self.snapshot['reportIssue']['executionPolicy']=copy.deepcopy(self.snapshot['finalGate']['executionPolicy']);self.rejected_before_cost()

    def test_existing_human_review_eligibility_is_respected(self):
        self.snapshot['reportIssue']['reviewPolicy']='human_only';self.rejected_before_cost()

    def test_parent_or_blocking_relation_prevents_implicit_wake(self):
        for field,value in [('parentId',ident(5)),('blocks',[{'id':ident(5)}]),('blockedBy',[{'id':ident(5)}])]:
            with self.subTest(field=field):
                original=copy.deepcopy(self.snapshot['reportIssue'][field]);self.snapshot['reportIssue'][field]=value
                self.rejected_before_cost();self.snapshot['reportIssue'][field]=original

    def test_blocked_terminal_or_reviewing_report_never_closed(self):
        for state in ['blocked','in_review','done','cancelled','backlog','todo']:
            with self.subTest(state=state):
                self.snapshot['reportIssue']['status']=state;self.rejected_before_cost()

    def test_gate_policy_change_prevents_cost(self):
        self.snapshot['finalGate']['reviewPolicy']='anyone';self.rejected_before_cost()

    def test_gate_must_remain_distinct(self):
        self.contract['finalGateIssueId']=self.contract['reportIssueId'];self.pinned=dc.digest(self.contract)
        self.rejected_before_cost()

    def test_plan_changes_only_own_report_without_unsupported_snapshot_fields(self):
        before=copy.deepcopy(self.snapshot);plan=self.plan()
        self.assertEqual(plan['path'],'/api/issues/'+ident(4))
        self.assertEqual(set(plan['body']),{'status','comment','commentClientRequestId'})
        self.assertEqual(plan['body']['status'],'done')
        self.assertNotIn('expectedExecutionPolicy',plan['body'])
        self.assertEqual(str(uuid.UUID(plan['body']['commentClientRequestId'])),plan['body']['commentClientRequestId'])
        self.assertEqual(self.snapshot,before)
        self.assertEqual(plan['outcomes']['nativeDelivery'],'NOT_EXECUTED')
        self.assertNotIn('expectedStatusVersion',plan['body'])

    def test_comment_correlation_is_deterministic(self):
        self.assertEqual(self.plan()['body']['commentClientRequestId'],self.plan()['body']['commentClientRequestId'])

    def test_registration_is_own_report_after_observed_absence(self):
        plan=dc.plan_report_registration(self.contract,self.admit(),self.snapshot,self.report,self.now)
        self.assertEqual(plan['method'],'PUT')
        self.assertEqual(plan['path'],'/api/issues/'+ident(4)+'/documents/report')
        self.assertIsNone(plan['body']['baseRevisionId'])
        self.assertEqual(plan['body']['body'].encode(),self.report)

    def test_missing_registered_document_stops_delivery(self):
        del self.artifact['document']
        with self.assertRaises(dc.Rejected):self.plan()

    def test_registered_document_from_other_task_stops_delivery(self):
        self.artifact['document']['issueId']=ident(5)
        with self.assertRaises(dc.Rejected):self.plan()

    def test_registered_text_change_stops_delivery(self):
        self.artifact['document']['body']+='alterazione'
        with self.assertRaises(dc.Rejected):self.plan()

    def test_incomplete_or_uncertain_model_is_not_deliverable(self):
        for key,value in [('modelState','incomplete'),('usageReconciled',False)]:
            original=self.artifact[key];self.artifact[key]=value
            with self.assertRaises(dc.Rejected):self.plan()
            self.artifact[key]=original

    def test_recheck_after_cost_catches_changed_gate(self):
        admission=self.admit();self.snapshot['finalGate']['statusVersion']+=1
        with self.assertRaises(dc.Rejected):dc.plan_delivery(self.contract,admission,self.snapshot,self.artifact,self.report,self.now)

    def test_confirm_requires_actual_matching_response(self):
        plan=self.plan()
        with self.assertRaises(dc.Rejected):dc.confirm_delivery(plan,{'id':ident(4),'status':'in_progress'},self.snapshot['finalGate'])
        actual=dc.confirm_delivery(plan,{'id':ident(4),'status':'done'},self.snapshot['finalGate'])
        self.assertEqual(actual['nativeDelivery'],'CONFIRMED')
        self.assertEqual(actual['finalGate'],'UNCHANGED')

    def test_error_evidence_keeps_code_not_secrets_or_body(self):
        raw=json.dumps({'error':'sensitive free text TOKEN_DO_NOT_KEEP','details':{'code':'invalid_issue_disposition','missing':'review_path'}}).encode()
        evidence=dc.safe_error(422,raw)
        self.assertEqual(evidence['code'],'invalid_issue_disposition')
        self.assertEqual(evidence['missing'],'review_path')
        self.assertNotIn('TOKEN_DO_NOT_KEEP',json.dumps(evidence))
        self.assertFalse(evidence['responseBodyRetained'])

    def test_delivery_probe_cannot_call_a_provider(self):
        self.contract['workMode']='delivery_probe';self.pinned=dc.digest(self.contract)
        self.snapshot['launcher']['contractSHA256']=self.pinned
        self.snapshot['launcher']['lease']['contractSHA256']=self.pinned
        self.rejected_before_cost()

    def test_zero_cost_probe_does_not_claim_model_completion(self):
        self.contract['workMode']='delivery_probe';self.pinned=dc.digest(self.contract)
        self.snapshot['launcher']['contractSHA256']=self.pinned
        self.snapshot['launcher']['lease']['contractSHA256']=self.pinned
        self.artifact['modelState']='not_requested';self.artifact['providerRequests']=0
        plan=self.plan()
        self.assertEqual(plan['outcomes']['model'],'not_requested')
        self.assertIn('nessun modello è stato richiesto',plan['body']['comment'])
        self.artifact['providerRequests']=1
        with self.assertRaises(dc.Rejected):self.plan()


if __name__=='__main__':
    unittest.main(verbosity=2)
