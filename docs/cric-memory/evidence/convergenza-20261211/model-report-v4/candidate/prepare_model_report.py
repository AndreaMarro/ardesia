"""Root-owned preparation only. Never calls a provider or dispatches a heartbeat."""
from __future__ import annotations

import copy
import datetime as dt
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid
from zoneinfo import ZoneInfo

OPS = Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
HERE = Path(__file__).resolve().parent
EXPECTED = OPS / 'lancio-20261211/harness-v2/handoff-model-v4-20261211'
COMPANY = 'f481b77b-34ab-40a9-8e1d-5d7456b74dbd'
PROJECT = '090d98eb-333b-4bba-8c95-236e8fd27dae'
PRODUCER = 'cd239dc3-848b-4cb7-98ee-57bb96c695cb'
GATE = '1d103270-1512-49c4-8f64-aad4fc224def'


def now():
    return dt.datetime.now(ZoneInfo('Europe/Rome'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def once(path, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    directory = os.open(Path(path).parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main():
    if not __debug__:
        raise RuntimeError('Optimized Python is not supported for native preparation')
    assert HERE == EXPECTED
    assert not (HERE / 'preparation-intent.json').exists(), 'Prior intent: reconcile, never replay'
    auth = json.loads((HERE / 'root-preparation-authorization.json').read_bytes())
    assert auth['decision'] == 'PREPARE_SINGLE_NATIVE_MODEL_REPORT'
    assert auth['maxProviderUsd'] == '0.05'
    required_before_import = {
        'model_entrypoint.py', 'bounded_runner.py', 'delivery_contract.py',
        'native_delivery_probe.py', 'pilot_profile.py', 'input_broker.py', 'transport_argv.py',
        'root-review-targets.json', 'prepare_model_report.py', 'inputs.zip',
        'input-manifest.json', 'inputs-build-receipt.json', 'source-release-receipt.json'}
    assert required_before_import <= set(auth['filesSHA256']), 'Incomplete authorization pins'
    for name, digest in auth['filesSHA256'].items():
        assert Path(name).name == name and sha((HERE / name).read_bytes()) == digest, name
    assert auth['filesSHA256']['prepare_model_report.py'] == sha(Path(__file__).read_bytes())
    sys.path.insert(0, str(HERE))
    import model_entrypoint as entry
    import bounded_runner as runner
    import delivery_contract as dc
    import pilot_profile
    from input_broker import Broker
    required_pins = set(entry.CODE_FILES) | {
        'prepare_model_report.py', 'inputs.zip', 'input-manifest.json',
        'inputs-build-receipt.json', 'source-release-receipt.json'}
    assert required_pins <= set(auth['filesSHA256']), 'Authorization omits reviewed code or input data'
    broker = Broker(HERE / 'inputs.zip', HERE / 'input-manifest.json')
    assert broker.spec['readPlans'][pilot_profile.ROLE]
    assert not any(p.exists() for p in entry.stop_paths(HERE)), 'STOP present'
    sys.path.insert(0, str(OPS / 'rilascio'))
    from flow import req, pick
    sys.path.insert(0, str(OPS / 'lancio-20261211/harness-v2/swarm-v2'))
    from dispatch_remaining import native_budget
    gate = req('issues/' + GATE)
    assert (gate['id'], gate['companyId'], gate['projectId']) == (GATE, COMPANY, PROJECT)
    assert gate['status'] == 'backlog' and gate['statusVersion'] == 1
    assert gate['assigneeAgentId'] == '74efe95f-3bea-40c2-b62e-eaf4a204bbe1'
    original = req('agents/' + PRODUCER)
    assert (original['id'], original['companyId']) == (PRODUCER, COMPANY)
    hb = original['runtimeConfig']['heartbeat']
    assert original['status'] == 'idle' and original['adapterType'] == 'codex_local'
    assert hb['enabled'] is False and hb['wakeOnDemand'] is False and hb['maxConcurrentRuns'] == 1
    runs = req('companies/' + COMPANY + '/heartbeat-runs?agentId=' + PRODUCER + '&limit=100&summary=true')
    assert not any(row['status'] in ('running', 'queued') for row in runs)
    overview = req('companies/' + COMPANY + '/budgets/overview')
    assert overview['companyId'] == COMPANY and not overview.get('activeIncidents')
    policies = []
    for kind, identifier in [('company', COMPANY), ('project', PROJECT), ('agent', PRODUCER)]:
        needed = Decimal('0.05') + (Decimal('1.133') if kind != 'agent' else Decimal('0'))
        policies += native_budget(overview, kind, identifier, needed)
    manifest = json.loads((HERE / 'input-manifest.json').read_bytes())
    cid, boundary = str(uuid.uuid4()), now().isoformat()
    title = 'Rapporto · Controverifica dei tre esempi pubblici di idrostatica'
    description = (boundary + ' · cric-delivery-v4:' + cid + '\n\n'
        'Incarico circoscritto di revisione avversaria dei tre esempi nelle pagine pubbliche 72–74 '
        'dell’estratto CRIC. PDF fissato a b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9. '
        'Leggere integralmente i due estratti ammessi, rispondere ai tre ID di revisione del coordinatore '
        'e registrare soltanto il documento report. Non è un test NotebookLM né la ripetizione delle '
        '18 prove AND-279; fonti esterne e impaginazione non sono verificate dal modello. '
        'Tre richieste massime a gpt-6-luna; riserva massima 0.05 USD alle tariffe configurate, '
        'con contabilità nativa e ricevute provider distinte dalla fattura. Nessun tool di scrittura '
        'del prodotto o rete scelto dal modello. AND-283 resta un gate distinto e invariato. '
        'Accettazione di questo incarico: rapporto conservato con byte identici, usage completo '
        'riconciliato, solo questa issue done, run riuscito e configurazione ripristinata. '
        'La revisione scientifica indipendente resta al coordinatore; nessuna approvazione umana '
        'o integrale del libro. Un solo dispatch esplicito. Esiti incerti richiedono riconciliazione, '
        'senza ripetere l’inferenza. Piano V4 e checkpoint 26a0e4c994ae4a3f196396cad20bc0979f818fbc.')
    payload = {'projectId': PROJECT, 'title': title, 'description': description,
        'status': 'in_progress', 'scope': 'board', 'priority': 'medium', 'assigneeAgentId': PRODUCER}
    once(HERE / 'preparation-intent.json', {'recordedAt': boundary, 'contractId': cid,
        'payload': payload, 'providerRequests': 0, 'dispatchRequests': 0,
        'authorizationSHA256': sha((HERE / 'root-preparation-authorization.json').read_bytes()),
        'budgetPolicies': policies})
    once(HERE / 'agent-before.private.json', {'recordedAt': boundary, 'agentId': PRODUCER,
        'adapterConfig': original['adapterConfig'], 'runtimeConfig': original['runtimeConfig'],
        'budgetMonthlyCents': original['budgetMonthlyCents']})
    issue = req('companies/' + COMPANY + '/issues', payload, 'POST')
    once(HERE / 'created-issue.json', {'recordedAt': now().isoformat(),
        'issue': pick(issue, 'id identifier title companyId projectId status scope createdAt assigneeAgentId assigneeUserId reviewPolicy executionPolicy executionState parentId')})
    assert dc.valid_uuid(issue['id']) and issue['id'] != GATE
    assert (issue['companyId'], issue['projectId']) == (COMPANY, PROJECT)
    assert issue['title'] == title and issue['description'] == description
    assert dc.timestamp(issue['createdAt']) >= dc.timestamp(boundary)
    assert issue['scope'] == 'board' and issue['status'] == 'in_progress'
    assert issue['assigneeAgentId'] == PRODUCER and issue.get('assigneeUserId') is None
    assert issue.get('executionPolicy') is None and issue.get('executionState') is None
    assert issue.get('reviewPolicy') in (None, 'anyone') and issue.get('parentId') is None
    assert dc.gate_fingerprint(req('issues/' + GATE)) == dc.gate_fingerprint(gate)
    issued = now()
    contract = {'schema': 'cric.report-delivery.v4', 'mode': 'report_only', 'workMode': 'model_report',
        'deliverable': 'bounded_report', 'issueScope': 'board', 'dispatchMode': 'single_explicit',
        'id': cid, 'companyId': COMPANY, 'projectId': PROJECT, 'producerAgentId': PRODUCER,
        'reportIssueId': issue['id'], 'finalGateIssueId': GATE, 'reportTitle': title,
        'issuedAt': issued.isoformat(), 'expiresAt': (issued + dt.timedelta(minutes=25)).isoformat(),
        'newIssueNotBefore': boundary, 'entrypointSHA256': sha((HERE / 'model_entrypoint.py').read_bytes()),
        'reportDescriptionSHA256': sha(description.encode()), 'finalGateFingerprint': dc.gate_fingerprint(gate),
        'inputManifestSHA256': sha((HERE / 'input-manifest.json').read_bytes())}
    config = {'schema': 'cric.readonly-swarm.v2', 'pilot_id': 'c2-excerpt-v4-' + issued.strftime('%Y%m%d-%H%M%S'),
        'company_id': COMPANY, 'project_id': PROJECT, 'agent_id': PRODUCER, 'issue_id': issue['id'],
        'task': pilot_profile.ROLE, 'archive': str(HERE / 'inputs.zip'), 'manifest': str(HERE / 'input-manifest.json'),
        'archive_sha256': sha((HERE / 'inputs.zip').read_bytes()), 'manifest_sha256': contract['inputManifestSHA256'],
        'expires_at': contract['expiresAt'], 'read_plan': manifest['readPlans'][pilot_profile.ROLE]}
    pins = {name: auth['filesSHA256'][name] for name in entry.CODE_FILES}
    review = {'recordedAt': now().isoformat(), 'reviewer': 'Astra coordinatore',
        'decision': 'APPROVED_FOR_SINGLE_MODEL_REPORT', 'contractSHA256': dc.digest(contract),
        'configSHA256': dc.digest(config), 'codeSHA256': pins, 'inputManifestSHA256': contract['inputManifestSHA256'],
        'maxProviderUsd': '0.05', 'scope': auth['reviewScope'],
        'preparationAuthorizationSHA256': sha((HERE / 'root-preparation-authorization.json').read_bytes())}
    once(HERE / 'model-contract.json', contract)
    once(HERE / 'live-config.json', config)
    once(HERE / 'root-model-review.json', review)
    binding = {'schema': 'cric.model-report-binding.v4', 'contractSHA256': dc.digest(contract),
        'configSHA256': dc.digest(config), 'codeSHA256': pins, 'dispatchAuthorized': True,
        'rootReviewSHA256': sha((HERE / 'root-model-review.json').read_bytes())}
    once(HERE / 'model-binding.json', binding)
    entry.verify_package(HERE, binding, contract, config)
    pilot_profile.bind_assignment(contract)
    runner.configure_profile(pilot_profile.ROLE)
    runner.validate_config(config)
    adapter = copy.deepcopy(original['adapterConfig'])
    adapter.update(command=str(HERE / 'model_entrypoint.py'), cwd=str(HERE), model=runner.MODEL, timeoutSec=480)
    (HERE / 'model_entrypoint.py').chmod(0o700)
    patched = req('agents/' + PRODUCER, {'adapterConfig': adapter}, 'PATCH')
    assert patched['runtimeConfig'] == original['runtimeConfig']
    assert patched['budgetMonthlyCents'] == original['budgetMonthlyCents']
    assert patched['adapterConfig'] == adapter
    receipt = {'recordedAt': now().isoformat(), 'status': 'PREPARED_NOT_DISPATCHED',
        'issueId': issue['id'], 'identifier': issue['identifier'], 'producerAgentId': PRODUCER,
        'gateId': GATE, 'contractSHA256': dc.digest(contract), 'codeSHA256': pins,
        'providerRequests': 0, 'dispatchRequests': 0, 'timerEnabled': False,
        'wakeOnDemand': False, 'budgetPoliciesUnchanged': True, 'maxProviderUsd': '0.05'}
    once(HERE / 'prepared.json', receipt)
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == '__main__':
    main()
