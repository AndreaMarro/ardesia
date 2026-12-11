"""Root coordinator: one explicit invoke, read-only observation, exact restoration."""
from __future__ import annotations

import copy
from decimal import Decimal
import json
from pathlib import Path
import sys

from prepare_model_report import OPS, HERE, EXPECTED, COMPANY, PROJECT, PRODUCER, GATE, now, once, sha


def main(mode):
    if not __debug__:
        raise RuntimeError('Optimized Python is not supported')
    assert HERE == EXPECTED
    assert mode in ('dispatch', 'observe', 'restore')
    auth = json.loads((HERE / 'root-preparation-authorization.json').read_bytes())
    for name, digest in auth['filesSHA256'].items():
        assert Path(name).name == name and sha((HERE / name).read_bytes()) == digest, name
    assert auth['filesSHA256']['control_model_report.py'] == sha(Path(__file__).read_bytes())
    sys.path.insert(0, str(OPS / 'rilascio'))
    from flow import req, pick
    sys.path.insert(0, str(OPS / 'lancio-20261211/harness-v2/swarm-v2'))
    from dispatch_remaining import native_budget
    import delivery_contract as dc
    prepared = json.loads((HERE / 'prepared.json').read_bytes())
    contract = json.loads((HERE / 'model-contract.json').read_bytes())
    before = json.loads((HERE / 'agent-before.private.json').read_bytes())
    assert prepared['issueId'] == contract['reportIssueId'] and prepared['gateId'] == GATE
    assert prepared['producerAgentId'] == before['agentId'] == PRODUCER
    assert prepared['contractSHA256'] == dc.digest(contract)

    def observed():
        agent = req('agents/' + PRODUCER)
        gate = req('issues/' + GATE)
        issue = req('issues/' + prepared['issueId'])
        runs = req('companies/' + COMPANY + '/heartbeat-runs?agentId=' + PRODUCER + '&limit=100&summary=true')
        assert agent['id'] == PRODUCER and agent['companyId'] == COMPANY
        assert (issue['id'], issue['companyId'], issue['projectId']) == (prepared['issueId'], COMPANY, PROJECT)
        assert (gate['id'], gate['companyId'], gate['projectId']) == (GATE, COMPANY, PROJECT)
        return agent, gate, issue, runs

    agent, gate, issue, runs = observed()
    relevant = [r for r in runs if r.get('issueId') == issue['id'] or
                (r.get('contextSnapshot') or {}).get('issueId') == issue['id']]
    active = [r for r in runs if r['status'] in ('running', 'queued')]

    if mode == 'dispatch':
        import model_entrypoint as entry
        binding = json.loads((HERE / 'model-binding.json').read_bytes())
        config = json.loads((HERE / 'live-config.json').read_bytes())
        entry.verify_package(HERE, binding, contract, config)
        assert dc.gate_fingerprint(gate) == contract['finalGateFingerprint'], 'Gate changed; do not dispatch'
        assert dc.timestamp(contract['expiresAt']) > now()
        assert not any(p.exists() for p in entry.stop_paths(HERE))
        assert not active and not relevant, 'Existing execution; observe instead'
        assert issue['status'] == 'in_progress' and issue['scope'] == 'board'
        assert issue['assigneeAgentId'] == PRODUCER and issue.get('assigneeUserId') is None
        assert issue.get('checkoutRunId') is None and issue.get('executionRunId') is None
        assert issue.get('executionPolicy') is None and issue.get('executionState') is None
        assert issue.get('parentId') is None and issue.get('reviewPolicy') in (None, 'anyone')
        expected_adapter = copy.deepcopy(before['adapterConfig'])
        expected_adapter.update(command=str(HERE / 'model_entrypoint.py'), cwd=str(HERE),
                                model='gpt-6-luna', timeoutSec=480)
        assert agent['status'] == 'idle' and agent['adapterType'] == 'codex_local'
        assert agent['adapterConfig'] == expected_adapter
        assert agent['runtimeConfig'] == before['runtimeConfig']
        assert agent['budgetMonthlyCents'] == before['budgetMonthlyCents']
        overview = req('companies/' + COMPANY + '/budgets/overview')
        assert overview['companyId'] == COMPANY and not overview.get('activeIncidents')
        policies = []
        for kind, identifier in [('company', COMPANY), ('project', PROJECT), ('agent', PRODUCER)]:
            needed = Decimal('0.05') + (Decimal('1.133') if kind != 'agent' else Decimal('0'))
            policies += native_budget(overview, kind, identifier, needed)
        payload = {'forceFreshSession': True,
            'reason': 'Singolo rapporto v4: controverifica estratto pubblico CRIC 72–74',
            'triggerDetail': 'manual', 'idempotencyKey': 'cric-model-v4-' + contract['id'],
            'payload': {'issueId': issue['id']}}
        once(HERE / 'dispatch-intent.json', {'recordedAt': now().isoformat(),
            'contractSHA256': dc.digest(contract), 'beforeRunIds': [r['id'] for r in runs],
            'budgetPolicies': policies, 'payload': payload, 'retryAuthorized': False})
        runtime = copy.deepcopy(before['runtimeConfig'])
        runtime['heartbeat'].update(enabled=False, wakeOnDemand=True, maxConcurrentRuns=1)
        patched = req('agents/' + PRODUCER, {'runtimeConfig': runtime}, 'PATCH')
        assert patched['runtimeConfig'] == runtime and patched['adapterConfig'] == expected_adapter
        assert patched['budgetMonthlyCents'] == before['budgetMonthlyCents']
        # A wake that has already produced a run must be adopted, never followed by another invoke.
        fresh_agent, fresh_gate, fresh_issue, fresh_runs = observed()
        assert dc.gate_fingerprint(fresh_gate) == contract['finalGateFingerprint'], 'Gate changed; observe and restore'
        new_runs = [r for r in fresh_runs if r['id'] not in {r['id'] for r in runs}]
        if new_runs or fresh_issue.get('executionRunId') or fresh_issue.get('checkoutRunId'):
            receipt = {'recordedAt': now().isoformat(), 'status': 'EXECUTION_OBSERVED_BEFORE_INVOKE',
                'runs': [pick(r, 'id status issueId startedAt finishedAt') for r in new_runs],
                'explicitInvokeRequests': 0, 'action': 'RECONCILE_EXISTING_RUN'}
        else:
            try:
                result = req('agents/' + PRODUCER + '/heartbeat/invoke', payload, 'POST')
                once(HERE / 'invoke-response.private.json', {'recordedAt': now().isoformat(), 'result': result})
                receipt = {'recordedAt': now().isoformat(), 'status': 'INVOKE_RETURNED_NOT_COMPLETION',
                    'result': pick(result, 'id runId status agentId issueId'), 'explicitInvokeRequests': 1}
            except Exception as error:
                receipt = {'recordedAt': now().isoformat(), 'status': 'INVOKE_UNCERTAIN_DO_NOT_REPLAY',
                    'errorType': type(error).__name__, 'explicitInvokeRequests': 1}
        once(HERE / 'dispatch-receipt.json', receipt)
        print(json.dumps(receipt, ensure_ascii=False))
        return

    if mode == 'restore':
        assert not active, 'Active execution: do not interrupt by restoring configuration'
        original_keys = ('adapterConfig', 'runtimeConfig', 'budgetMonthlyCents')
        if all(agent[k] == before[k] for k in original_keys):
            receipt = {'recordedAt': now().isoformat(), 'status': 'RESTORED_EXACT_RECONCILED_READ_ONLY',
                'issueId': issue['id'], 'issueStatus': issue['status'],
                'gateUnchanged': dc.gate_fingerprint(gate) == contract['finalGateFingerprint'],
                'timerEnabled': agent['runtimeConfig']['heartbeat']['enabled'],
                'wakeOnDemand': agent['runtimeConfig']['heartbeat']['wakeOnDemand'],
                'budgetConfigurationUnchanged': True, 'nativeMutationsThisCall': 0}
            if not (HERE / 'restored.json').exists():
                once(HERE / 'restored.json', receipt)
            print(json.dumps(receipt, ensure_ascii=False))
            return
        expected_adapter = copy.deepcopy(before['adapterConfig'])
        expected_adapter.update(command=str(HERE / 'model_entrypoint.py'), cwd=str(HERE),
                                model='gpt-6-luna', timeoutSec=480)
        assert agent['adapterConfig'] == expected_adapter, 'Concurrent configuration change; reconcile'
        assert agent['budgetMonthlyCents'] == before['budgetMonthlyCents']
        runtime_awake = copy.deepcopy(before['runtimeConfig'])
        runtime_awake['heartbeat'].update(enabled=False, wakeOnDemand=True, maxConcurrentRuns=1)
        assert agent['runtimeConfig'] in (before['runtimeConfig'], runtime_awake)
        intent_path = HERE / 'restore-intent.json'
        backup_sha = sha((HERE / 'agent-before.private.json').read_bytes())
        if intent_path.exists():
            prior = json.loads(intent_path.read_bytes())
            assert prior['agentId'] == PRODUCER and prior['backupSHA256'] == backup_sha
        else:
            once(intent_path, {'recordedAt': now().isoformat(),
                'agentId': PRODUCER, 'backupSHA256': backup_sha, 'activeRunCount': 0})
        req('agents/' + PRODUCER, {k: before[k] for k in
            ('adapterConfig', 'runtimeConfig', 'budgetMonthlyCents')}, 'PATCH')
        agent, gate, issue, runs = observed()
        assert all(agent[k] == before[k] for k in ('adapterConfig', 'runtimeConfig', 'budgetMonthlyCents'))
        receipt = {'recordedAt': now().isoformat(), 'status': 'RESTORED_EXACT',
            'issueId': issue['id'], 'issueStatus': issue['status'],
            'gateUnchanged': dc.gate_fingerprint(gate) == contract['finalGateFingerprint'],
            'timerEnabled': agent['runtimeConfig']['heartbeat']['enabled'],
            'wakeOnDemand': agent['runtimeConfig']['heartbeat']['wakeOnDemand'],
            'budgetConfigurationUnchanged': True}
        once(HERE / 'restored.json', receipt)
        print(json.dumps(receipt, ensure_ascii=False))
        return

    intent_path = HERE / 'dispatch-intent.json'
    old_ids = set(json.loads(intent_path.read_bytes())['beforeRunIds']) if intent_path.exists() else set()
    new_runs = [r for r in runs if r['id'] not in old_ids] if intent_path.exists() else []
    summary = {'recordedAt': now().isoformat(), 'mode': 'READ_ONLY',
        'agentStatus': agent['status'], 'issue': pick(issue, 'id identifier status executionRunId checkoutRunId'),
        'gateUnchanged': dc.gate_fingerprint(gate) == contract['finalGateFingerprint'], 'activeRunCount': len(active),
        'newRuns': [pick(r, 'id status issueId startedAt finishedAt errorCode') for r in new_runs],
        'heartbeat': agent['runtimeConfig']['heartbeat']}
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) == 2 else '')
