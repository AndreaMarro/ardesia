"""Offline narrow-write tests; no native or provider operation is performed."""
import copy
import json
from unittest import mock
import unittest

import native_handoff_v3 as handoff
import swarm_runner as sr
import test_swarm_runner as fixtures
from test_swarm_runner import RUN, COMPANY


class FakeHandoff:
    def __init__(self,test):
        self.run=copy.deepcopy(test.native.run); self.run['runtimeMode']='legacy'
        self.issue={'id':test.config['issue_id'],'companyId':COMPANY,'assigneeAgentId':test.config['agent_id'],'status':'in_progress'}
        self.calls=[]; self.timeout=False
    def __call__(self,method,path,body=None):
        self.calls.append((method,path,body))
        if method=='PATCH':
            if self.timeout: raise TimeoutError('simulated native PATCH lost response')
            self.issue['status']=body['status']
            return copy.deepcopy(self.issue)
        return copy.deepcopy(self.run if 'heartbeat-runs' in path else self.issue)
    def patches(self): return [x for x in self.calls if x[0]=='PATCH']


class HandoffTests(fixtures.Tests):
    # Base tests also rerun against the v2 profiles; these tests add the narrow
    # coordinator contract. They do not claim a real authenticated PATCH occurred.
    def prepare_result(self):
        self.path=self.runner().run(); self.http=FakeHandoff(self)
    def finish(self): return handoff.perform(self.config,self.path.parent,self.env,self.http)
    def test_comment_correlation_is_schema_valid_uuid(self):
        import uuid
        value=handoff.comment_id(RUN)
        self.assertEqual(str(uuid.UUID(value)),value)
        self.assertEqual(value,handoff.comment_id(RUN))
        self.assertEqual(uuid.UUID(value).version,5)
    def test_handoff_positive_preserves_assignee(self):
        self.prepare_result(); receipt=self.finish()
        self.assertEqual(receipt['status'],'NATIVE_REVIEW_DISPOSITION_RECORDED')
        self.assertEqual(self.http.issue['assigneeAgentId'],self.config['agent_id'])
        body=self.http.patches()[0][2]
        self.assertEqual(set(body),{'status','comment','commentClientRequestId'})
        self.assertEqual(body['status'],'in_review'); self.assertEqual(body['commentClientRequestId'],handoff.comment_id(RUN))
        self.assertNotIn('assigneeAgentId',body); self.assertNotIn('blockedByIssueIds',body)
        self.assertTrue((self.path.parent/'native-handoff.json').exists())
    def test_handoff_replay_no_second_patch(self):
        self.prepare_result(); self.finish(); self.finish(); self.assertEqual(len(self.http.patches()),1)
    def test_handoff_native_mode_requires_finish_not_rest(self):
        self.prepare_result(); self.http.run['runtimeMode']='native'
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.patches())
    def test_handoff_wrong_agent(self):
        self.prepare_result(); self.env['PAPERCLIP_AGENT_ID']=COMPANY
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.calls)
    def test_handoff_owner_changed(self):
        self.prepare_result(); self.http.issue['assigneeAgentId']=handoff.LEAD
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.patches())
    def test_handoff_blocked_issue_preserved(self):
        self.prepare_result(); self.http.issue['status']='blocked'
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.patches())
    def test_handoff_terminal_issue_preserved(self):
        self.prepare_result(); self.http.issue['status']='done'
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.patches())
    def test_handoff_missing_provider_receipt(self):
        self.prepare_result(); (self.path.parent/'02-provider.json').unlink()
        with self.assertRaises(FileNotFoundError): self.finish()
        self.assertFalse(self.http.calls)
    def test_handoff_incomplete_provider_result(self):
        self.prepare_result(); p=self.path.parent/'03-provider.json'; r=json.loads(p.read_text()); r['response']['status']='incomplete';p.write_text(json.dumps(r))
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.calls)
    def test_handoff_report_changed(self):
        self.prepare_result(); (self.path.parent/'report.md').write_text('changed')
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertFalse(self.http.calls)
    def test_handoff_unknown_patch_no_retry(self):
        self.prepare_result(); self.http.timeout=True
        with self.assertRaises(TimeoutError): self.finish()
        self.http.timeout=False
        with self.assertRaises(sr.Rejected): self.finish()
        self.assertEqual(len(self.http.patches()),1)
    def test_handoff_transport_denies_other_issue(self):
        http=handoff.NativeHandoffHttp('test-native-key',RUN,self.config['issue_id'])
        with self.assertRaises(sr.Rejected): http('PATCH','/api/issues/'+COMPANY,{'status':'done'})
    def test_handoff_transport_denies_assignment_and_gate_fields(self):
        http=handoff.NativeHandoffHttp('test-native-key',RUN,self.config['issue_id'])
        for extra in ['assigneeAgentId','blockedByIssueIds','executionPolicy']:
            with self.assertRaises(sr.Rejected): http('PATCH','/api/issues/'+self.config['issue_id'],{'status':'in_review','comment':'x','commentClientRequestId':handoff.comment_id(RUN),extra:[]})
    def test_handoff_transport_uses_only_native_key(self):
        http=handoff.NativeHandoffHttp('native-only-key',RUN,self.config['issue_id'])
        connection=mock.MagicMock(); response=connection.getresponse.return_value;response.status=200;response.read.return_value=b'{}'
        with mock.patch.object(handoff.http.client,'HTTPConnection',return_value=connection) as constructor:
            http('GET','/api/issues/'+self.config['issue_id'])
        constructor.assert_called_once_with('127.0.0.1',3100,timeout=12)
        headers=connection.request.call_args.kwargs['headers']
        self.assertEqual(headers['Authorization'],'Bearer native-only-key');self.assertEqual(headers['X-Paperclip-Run-Id'],RUN)


if __name__=='__main__': unittest.main(verbosity=2)
