"""Root-only one-shot preparation. Does not dispatch a run or call a provider."""
import copy
import datetime as dt
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid
from zoneinfo import ZoneInfo

OPS = Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(OPS / 'rilascio'))
from flow import req, pick
sys.path.insert(0, str(OPS / 'lancio-20261211/harness-v2/swarm-v2'))
from dispatch_remaining import native_budget
sys.path.insert(0, str(HERE))
import delivery_contract as dc

COMPANY = 'f481b77b-34ab-40a9-8e1d-5d7456b74dbd'
PROJECT = '090d98eb-333b-4bba-8c95-236e8fd27dae'
PRODUCER = 'cd239dc3-848b-4cb7-98ee-57bb96c695cb'
GATE = '1d103270-1512-49c4-8f64-aad4fc224def'
SOURCE = '4cc39cd3269afba9a8383e699d0d8113e1e0927f'


def now():
    return dt.datetime.now(ZoneInfo('Europe/Rome'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def once(path, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def main():
    assert not (HERE / 'preparation-intent.json').exists(), 'Prior intent exists: reconcile, never replay'
    assert HERE.name == 'native-probe-v4-20261211-2'
    planner = HERE / 'delivery_contract.py'
    entrypoint = HERE / 'native_delivery_probe.py'
    assert sha(planner.read_bytes()) == 'a785224869c1fe6bfa7d3197a6c33ea07d195d344f1eb8ff1709c0d71140621f'
    gate = req('issues/' + GATE)
    assert gate['status'] == 'backlog' and gate['statusVersion'] == 1
    assert gate['assigneeAgentId'] == '74efe95f-3bea-40c2-b62e-eaf4a204bbe1'
    original = req('agents/' + PRODUCER)
    hb = original['runtimeConfig']['heartbeat']
    assert original['status'] == 'idle' and original['adapterType'] == 'codex_local'
    assert hb['enabled'] is False and hb['wakeOnDemand'] is False and hb['maxConcurrentRuns'] == 1
    runs = req('companies/' + COMPANY + '/heartbeat-runs?agentId=' + PRODUCER + '&limit=100&summary=true')
    assert not any(x['status'] in ('running', 'queued') for x in runs)
    overview = req('companies/' + COMPANY + '/budgets/overview')
    assert overview['companyId'] == COMPANY and not overview.get('activeIncidents')
    policies = []
    for kind, identifier in [('company', COMPANY), ('project', PROJECT), ('agent', PRODUCER)]:
        policies += native_budget(overview, kind, identifier, Decimal('0'))

    input_dir = HERE / 'probe-inputs'
    input_dir.mkdir(mode=0o700, exist_ok=True)
    files = []
    for name in ['sources/PRINCIPIO-UNIFICATORE-20261211.md', 'evidence/convergenza-20261211/PIANO-OPERATIVO-PRINCIPIO-20261211.md']:
        git_path = 'docs/cric-memory/' + name
        raw = subprocess.run(['git', 'show', SOURCE + ':' + git_path], cwd=OPS / 'memory', capture_output=True, check=True).stdout
        dest = input_dir / Path(name).name
        fd = os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        files.append({'name': dest.name, 'sourcePath': git_path, 'sha256': sha(raw), 'bytes': len(raw)})
    manifest = {'recordedAt': now().isoformat(), 'sourceCommit': SOURCE, 'purpose': 'Deterministic byte-integrity check only; no semantic model review', 'files': files}
    once(HERE / 'probe-input-manifest.json', manifest)
    cid = str(uuid.uuid4())
    boundary = now().isoformat()
    title = 'Rapporto · Controprova della consegna v4 corretta (senza modello)'
    description = (boundary + ' · cric-delivery-v4:' + cid + '\n\n'
                   'Incarico limitato a una prova deterministica della consegna di un rapporto. Nessuna chiamata a modelli o provider. '
                   'Leggere gli input fissati alla revisione ' + SOURCE + '; verificarne gli hash, registrare il solo documento report, '
                   'rileggerlo e provare il conflitto su una seconda creazione senza revisione. '
                   'Concludere soltanto questo incarico dopo conferma della consegna. AND-283 resta un gate distinto, aperto, '
                   'con proprietario e policy invariati. Nessun contenuto di prodotto viene approvato. '
                   'Accettazione: byte registrati identici, HTTP 409 sulla controprova del nuovo documento unlocked, gate invariato, '
                   'run nativo riuscito dopo uscita e ripristino del binding precedente da parte del coordinatore. '
                   'Una sola esecuzione; un esito incerto richiede riconciliazione, senza ripetere chiamate o mutazioni.')
    payload = {'projectId': PROJECT, 'title': title, 'description': description, 'status': 'in_progress',
               'scope': 'board', 'priority': 'medium', 'assigneeAgentId': PRODUCER}
    once(HERE / 'preparation-intent.json', {'at': boundary, 'contractId': cid, 'payload': payload,
                                          'providerRequests': 0, 'dispatchRequests': 0, 'budgetPolicies': policies})
    once(HERE / 'agent-before.private.json', {'recordedAt': boundary, 'agentId': PRODUCER,
                                            'adapterConfig': original['adapterConfig'], 'runtimeConfig': original['runtimeConfig'],
                                            'budgetMonthlyCents': original['budgetMonthlyCents']})
    issue = req('companies/' + COMPANY + '/issues', payload, 'POST')
    once(HERE / 'created-issue.json', {'at': now().isoformat(), 'issue': pick(issue, 'id identifier title companyId projectId status scope createdAt assigneeAgentId assigneeUserId reviewPolicy executionPolicy executionState parentId')})
    assert issue['scope'] == 'board' and issue['status'] == 'in_progress' and issue['assigneeAgentId'] == PRODUCER
    assert issue.get('executionPolicy') is None and issue.get('executionState') is None and issue.get('reviewPolicy') in (None, 'anyone')
    assert issue.get('parentId') is None and issue.get('assigneeUserId') is None
    current_gate = req('issues/' + GATE)
    assert dc.gate_fingerprint(current_gate) == dc.gate_fingerprint(gate)
    issued = now()
    contract = {'schema': 'cric.report-delivery.v4', 'mode': 'report_only', 'workMode': 'delivery_probe',
                'deliverable': 'bounded_report', 'issueScope': 'board', 'dispatchMode': 'single_explicit',
                'id': cid, 'companyId': COMPANY, 'projectId': PROJECT, 'producerAgentId': PRODUCER,
                'reportIssueId': issue['id'], 'finalGateIssueId': GATE, 'reportTitle': title,
                'issuedAt': issued.isoformat(), 'expiresAt': (issued + dt.timedelta(minutes=30)).isoformat(),
                'newIssueNotBefore': boundary, 'entrypointSHA256': sha(entrypoint.read_bytes()),
                'reportDescriptionSHA256': sha(description.encode()), 'finalGateFingerprint': dc.gate_fingerprint(gate),
                'inputManifestSHA256': sha((HERE / 'probe-input-manifest.json').read_bytes())}
    once(HERE / 'probe-contract.json', contract)
    once(HERE / 'probe-binding.json', {'recordedAt': now().isoformat(), 'contractSHA256': dc.digest(contract),
                                    'plannerSHA256': sha(planner.read_bytes()), 'review': 'Root source review plus independent science_quality review; no paid-model permission in this executable'})
    adapter = copy.deepcopy(original['adapterConfig'])
    adapter.update(command=str(entrypoint), cwd=str(HERE), timeoutSec=120)
    entrypoint.chmod(0o700)
    patched = req('agents/' + PRODUCER, {'adapterConfig': adapter}, 'PATCH')
    assert patched['runtimeConfig'] == original['runtimeConfig'] and patched['budgetMonthlyCents'] == original['budgetMonthlyCents']
    assert patched['adapterConfig']['command'] == str(entrypoint)
    receipt = {'recordedAt': now().isoformat(), 'status': 'PREPARED_NOT_DISPATCHED', 'issueId': issue['id'],
               'identifier': issue['identifier'], 'producerAgentId': PRODUCER, 'gateId': GATE,
               'contractSHA256': dc.digest(contract), 'entrypointSHA256': sha(entrypoint.read_bytes()),
               'plannerSHA256': sha(planner.read_bytes()), 'providerRequests': 0, 'dispatchRequests': 0,
               'timerEnabled': False, 'wakeOnDemand': False, 'budgetPoliciesUnchanged': True}
    once(HERE / 'prepared.json', receipt)
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == '__main__':
    main()
