"""Compare only portable results of two genuine local replays on the head and its merge."""
import json
from pathlib import Path
import sys

head, merged = map(Path, sys.argv[1:])
load = lambda folder, name: json.loads((folder / name).read_text())
a, b = [load(p, 'lezione.json') for p in (head, merged)]
assert a['status'] == b['status'] == 'PASS' and a['checkoutClean'] and b['checkoutClean']
assert a['sha'] != b['sha'] and a['tree'] == b['tree']
rows = []
for before, after in zip(a['sessions'], b['sessions'], strict=True):
    assert before['browser'] == after['browser'] and before['version'] == after['version']
    assert before['versionedCases'] == after['versionedCases']
    assert before['access'] == after['access'] == {'foreign': 404, 'courseRevoked': 403, 'deliveryWithdrawn': 404}
    assert before['limitedDevices'] == after['limitedDevices']
    assert all(c['activeBeforeExplicitNewIntent'] == 1 and c['distinctAfterExplicitNewIntent'] == 2 for c in after['limitedDevices'])
    numbers = []
    for first, later in zip(before['sources'], after['sources'], strict=True):
        saved = later['after']; assert later['before'] == saved
        for key in ['x', 'volume', 'readings', 'view', 'viewport']:
            assert first['after'][key] == saved[key]
        numbers.append({'parameters': {'x': saved['x'], 'volume': saved['volume']}, 'view': saved['view'], 'readings': saved['readings']})
    assert before['shared']['nativeValuesCopied'] == after['shared']['nativeValuesCopied'] == 0
    assert after['actionsAfterExampleSearch'] == 2 and after['actionsAfterSavedSearch'] == 1
    assert after['retry']['sameRequestId'] and after['retry']['sameDelivery'] and after['retry']['newIntentAfterAcknowledgement']
    times = {event['gesture']: event['ms'] for event in after['actions']}
    rows.append({'browser': after['browser'], 'version': after['version'], 'cases': numbers,
                 'twoActionsAfterExampleSearchMs': times['Apri il banco direttamente dall’esempio']-times['Invia ricerca'],
                 'oneActionAfterCaseSearchMs': times['Riapri il caso precedente dal risultato']-times['Cerca 800 nei casi salvati'],
                 'actionsRecorded': len(after['actions']), 'totalMs': after['ms'], 'nativeValuesCopied': 0,
                 'limitedDevices': after['limitedDevices']})
for p in (head, merged):
    control = load(p, 'controlli.json'); paper = load(p, 'carte.json')
    assert control['status'] == 'PASS' and control['clean'] and set(paper) == {'E007-v1', 'Caso-800', 'Caso-900'}
    assert all(v['status'] == 'PASS' and v['coordinateDifferencePtBetweenReaders'] < .02 for v in paper.values())
    for s in control['sessions']:
        assert s['aperturaConE007'] == [800, 450, 360, 90] and s['controlliModificati'] == s['riaperto'] == [900, 500, 450, 50]
        assert s['equilibrioAlLimite'] == [1000, 50, 50, 0]
summary = {'status':'PASS', 'head': a['sha'], 'merge': b['sha'], 'tree': b['tree'], 'sessions': rows,
           'pdfOriginalsComparedPerRevision': 3, 'pdfAnnotatedCopiesPerRevision': 3, 'pdfReaders': ['PDFKit', 'Poppler GLib']}
(merged / 'confronto-head.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
print(summary['head'], '→', summary['merge'], summary['status'])
