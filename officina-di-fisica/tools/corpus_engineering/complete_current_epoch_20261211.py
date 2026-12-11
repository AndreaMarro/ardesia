"""Finish the current local candidate with original producers, never publish it.

The downloaded artifact supplies JSON/PNG observations only. All executable code
comes from this immutable checkout. Native completion validation precedes the
unchanged browser runner, so valid observed cases are reused without rendering.
"""
from datetime import datetime, timezone
import json
import os
import subprocess
import sys

from .deposit_observations_20261211 import download, github_json
from .pipeline import canonical, sha, load_checkpoint
from .runtime_fingerprint import runtime_fingerprint
from .refresh_current_epoch_20261211 import APP, REPO, RUNTIME, CURRENT, OUTPUT, ARCHIVE

LOGS = OUTPUT / 'completion-logs'
WRITTEN = {}


def save(relative, raw):
    target = APP / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    destination = OUTPUT / 'officina-di-fisica' / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)
    WRITTEN['officina-di-fisica/' + relative] = sha(raw)


def encoded(value):
    return (canonical(value) + '\n').encode()


def checked(name, arguments, *, timeout=7200, env=None):
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / (name + '.log')
    with log.open('wb') as stream:
        result = subprocess.run(arguments, cwd=APP, stdout=stream, stderr=subprocess.STDOUT,
                                timeout=timeout, env=env)
    if result.returncode:
        raise ValueError('Original producer refused ' + name + '; see ' + str(log.relative_to(OUTPUT)))
    print('Original producer completed:', name, flush=True)
    return log.read_text()


def native_preview(spec, before):
    token = os.environ['GH_TOKEN']
    run = github_json('/repos/AndreaMarro/ardesia/actions/runs/' + str(spec['runId']), token)
    if (run['head_sha'] != spec['producerCommit'] or run['path'] != spec['producerWorkflow']
            or run['status'] != 'completed' or run['conclusion'] != 'success'):
        raise ValueError('A successful exact preview producer is required')
    files = download(spec, token)
    if (json.loads(files['runtime-before.json']) != before
            or json.loads(files['runtime-after.json']) != before):
        raise ValueError('Downloaded preview belongs to different runtime bytes')
    registry = json.loads((APP / 'editorial/batches/registry.json').read_bytes())
    names = [r['id'] for r in registry['batches']]
    names += [r['revisionPackage'] for r in registry['activityBatches'] if r.get('revisionPackage')]
    if len(names) != 219 or len(set(names)) != 219:
        raise ValueError('Expected the actual219 current packages')
    report_names = {name + '/report.json' for name in names}
    marker_names = {name + '/completion.json' for name in names}
    if ({p for p in files if p.endswith('/report.json')} != report_names
            or {p for p in files if p.endswith('/completion.json')} != marker_names):
        raise ValueError('The actual preview artifact has missing or extra packages')
    allowed = report_names | marker_names | {'request.json', 'runtime-before.json', 'runtime-after.json'}
    if any(name not in allowed and not name.endswith('.png') for name in files):
        raise ValueError('Unexpected artifact data; no executable input is accepted')
    target = APP / 'var/current-preview-resume-20261211'
    if target.exists():
        raise ValueError('Fresh temporary preview directory required')
    for name in sorted(report_names | marker_names):
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[name])
    for name in names:
        old = (APP / 'editorial/reviews' / (name + '-browser.json')).read_bytes()
        archived = ARCHIVE + '/' + name + '-browser.json'
        if (APP / archived).exists() and (APP / archived).read_bytes() != old:
            raise ValueError('Previous browser report archive contains other bytes')
        save(archived, old)
    origin = {'observedAt': datetime.now(timezone.utc).isoformat(), 'source': spec,
              'sourceRun': {key: run[key] for key in ('id', 'head_sha', 'path', 'status', 'conclusion')},
              'sourceRequestSha256': sha(files['request.json']),
              'runtimeBeforeSha256': sha(files['runtime-before.json']),
              'runtimeAfterSha256': sha(files['runtime-after.json']),
              'sourceFiles': len(files), 'selectedReports': len(names),
              'screenshotsKeptInSourceArtifact': sum(name.endswith('.png') for name in files),
              'downloadedCodeExecuted': False, 'globalPriorRegistryReused': False,
              'scope': 'Reuse only exact per-package observations through native validators; run the unchanged global registry runner again. No cached global PASS is attributed to the changed registry.',
              'humanApproval': 'NOT_RUN', 'publicationAction': 'NONE'}
    save(CURRENT + '/preview-origin.json', encoded(origin))
    # Standard native persistence checks every package/marker first. If one is
    # stale or missing, stop here rather than starting another browser process.
    checked('preview-native-preflight', ['node', 'tools/corpus_engineering/persist_previews.mjs', str(target), RUNTIME])
    output = checked('preview-original-runner', ['node', 'tests/corpus/browser-batches.mjs'],
                     env={**os.environ, 'ASTRA_RESULTS': str(target), 'ASTRA_BROWSER_WORKERS': '4'})
    summary = json.loads(output.strip().splitlines()[-1])
    if (summary.get('batches'), summary.get('reused'), summary.get('rendered'), summary.get('failed')) != (219, 219, 0, 0):
        raise ValueError('Expected all219 actual cases to be reused with zero new browser renders')
    if summary['registrySha256'] != sha((APP / 'editorial/batches/registry.json').read_bytes()):
        raise ValueError('The new global registry check has other bytes')
    for name in names:
        relative = 'editorial/reviews/' + name + '-browser.json'
        save(relative, (APP / relative).read_bytes())
    terminal = APP / ('editorial/reviews/runtime' + RUNTIME[:12] + '-terminal-evidence')
    for file in sorted(terminal.iterdir()):
        if not file.is_file() or file.suffix != '.json':
            raise ValueError('Only original JSON terminal evidence is retained')
        save(file.relative_to(APP).as_posix(), file.read_bytes())
    save(CURRENT + '/preview-global-resume.json', encoded(summary))
    return summary


def compile_checkpoint():
    destination = APP / 'var/current-corpus-reproduction-20261211'
    if destination.exists():
        raise ValueError('Fresh checkpoint destination required')
    command = [sys.executable, '-m', 'tools.corpus_engineering',
               '--source-ref', '5cfbdcb055ba3ba136f97fb56e997f06e6cf3605',
               '--cric-ref', '5d1dc8dc7b601aef959d10d564c75462be74708d',
               '--destination', str(destination)]
    checked('checkpoint-fresh', command)
    hashes = {p.relative_to(destination).as_posix(): sha(p.read_bytes())
              for p in destination.rglob('*') if p.is_file()}
    checked('checkpoint-incremental', command)
    after = {p.relative_to(destination).as_posix(): sha(p.read_bytes())
             for p in destination.rglob('*') if p.is_file()}
    if hashes != after:
        raise ValueError('Original fresh and incremental checkpoint producers disagree')
    questions, activities, _metadata = load_checkpoint(destination)
    counts = (len(questions), len(activities), sum(r['state'] == 'REVISED_DRAFT' for r in questions),
              sum(r['state'] in ('REVIEWED_EXISTING_EDITION', 'REVISED_ACTIVITY_DRAFT') for r in activities))
    if counts != (4606, 385, 3312, 246):
        raise ValueError('Actual source/draft/activity counts changed: ' + str(counts))
    prior = (APP / 'editorial/corpus/checkpoint.json').read_bytes()
    save(CURRENT + '/prior-corpus-pointer.json', prior)
    for relative in sorted(hashes):
        target = APP / 'editorial/corpus' / relative
        source = destination / relative
        if relative != 'checkpoint.json' and target.exists() and target.read_bytes() != source.read_bytes():
            raise ValueError('Immutable previous generation would be overwritten')
        save('editorial/corpus/' + relative, source.read_bytes())
    load_checkpoint(APP / 'editorial/corpus')
    return {'questions': len(questions), 'activities': len(activities),
            'revisedQuestionDrafts': counts[2], 'reviewedActivities': counts[3],
            'newPointer': json.loads((destination / 'checkpoint.json').read_bytes()),
            'newFiles': len(hashes), 'bytes': sum((destination / p).stat().st_size for p in hashes),
            'freshIncrementalIdentical': True,
            'scope': 'Historical4606 source inventory, distinct from605 principal current questions and606 current catalog questions. Human approval/publication states are unchanged.'}


def main():
    request = json.loads((APP / 'docs/evidence/content-quality-20261211/epoch-generation-request.json').read_bytes())
    spec = request['completion']['previewArtifact']
    if request['completion'].get('runtimeSha256') != RUNTIME:
        raise ValueError('Wrong explicit completion runtime')
    generation = json.loads((OUTPUT / 'generation.json').read_bytes())
    if generation['status'] != 'CANDIDATE_GENERATED' or generation['runtimeSha256'] != RUNTIME:
        raise ValueError('Positive generated scientific candidate required first')
    WRITTEN.update(generation['files'])
    for name, pin in WRITTEN.items():
        if sha((REPO / name).read_bytes()) != pin:
            raise ValueError('Generated candidate bytes changed before completion')
    before = runtime_fingerprint(APP)
    if before['sha256'] != RUNTIME:
        raise ValueError('Runtime differs from fixed observations')
    preview = native_preview(spec, before)
    checkpoint = compile_checkpoint()
    checked('full-corpus-tests', [sys.executable, '-m', 'tools.corpus_engineering.run_tests'])
    checked('all-native-batches', [sys.executable, '-m', 'tools.corpus_engineering.batches'])
    coexistence = APP / 'var/current-coexistence-20261211.json'
    checked('native-coexistence', [sys.executable, '-m', 'tools.corpus_engineering.integration', '--registry', '--output', str(coexistence)])
    if coexistence.read_bytes() != (APP / 'editorial/reviews/registry-coexistence.json').read_bytes():
        raise ValueError('Original combined coexistence differs from generated candidate')
    checked('native-resume-counterprobes', ['node', '--test', 'tests/corpus/browser-batches-resume.test.mjs'])
    release = APP / 'var/current-epoch-release.zip'
    checked('native-release-package', [sys.executable, 'tools/package_release.py', str(release), '--verify'])
    checked('native-release-boundary', [sys.executable, '-m', 'tools.corpus_engineering.release_check', str(release)])
    if runtime_fingerprint(APP) != before:
        raise ValueError('Runtime changed during original validation')
    receipt = {'observedAt': datetime.now(timezone.utc).isoformat(),
               'checkoutCommit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
               'runtimeSha256': RUNTIME, 'status': 'LOCAL_INTEGRATED_CANDIDATE_VALIDATED',
               'preview': preview, 'checkpoint': checkpoint, 'files': WRITTEN,
               'release': {'sha256': sha(release.read_bytes()), 'bytes': release.stat().st_size,
                           'scope': 'Build of this checkout and generated editorial candidate; final Git tree and ordinary PR CI still require review.'},
               'humanApproval': 'NOT_RUN', 'publicationAction': 'NONE',
               'limits': 'No GitHub write, merge, deployment or new browser case. Old checkpoints/observations remain attributable to their own bytes. This is not human approval of every educational item.'}
    (OUTPUT / 'completion.json').write_bytes(encoded(receipt))
    (APP / 'var/current-epoch-release-receipt.json').write_bytes(encoded(receipt['release']))
    print(canonical({'status': receipt['status'], 'files': len(WRITTEN), 'runtimeSha256': RUNTIME}), flush=True)


if __name__ == '__main__':
    main()
