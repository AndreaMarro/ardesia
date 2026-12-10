"""Receive a terminal, successful preintegration. No remote writes."""
from pathlib import Path
import hashlib
import fcntl
import re
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

WORK = Path(os.environ['CRIC_RECEIVER_WORK']).resolve()
REQUEST = json.loads((WORK/'neon-science'/'receiver-inputs.json').read_text())
REPO = Path(os.environ['CRIC_RECEIVER_CHECKOUT']).resolve()
GITHUB = 'AndreaMarro/ardesia'
BRANCH = 'feat/cric-neon-evidence-20261210'
PREVIEW = (48568895284, 'ad819785f079404e81bdc9e814c80adc98148ea4', 'cric-preview-evidence.yml')
PREINTEGRATION = (REQUEST['run'], REQUEST['head'], 'cric-preintegration-evidence.yml')
ARTIFACT_SHA = REQUEST['producerArtifactSha256']
RUNTIME = 'f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'



def git(*args):
    return subprocess.check_output(['git', *map(str, args)], cwd=REPO, text=True).strip()


def api(resource):
    return json.loads(subprocess.check_output(['gh', 'api', f'repos/{GITHUB}/{resource}']))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def receipt(run):
    number, head, workflow = run
    observed = api(f'actions/runs/{number}')
    require(observed['id'] == number and observed['head_sha'] == head and
            observed['path'] == '.github/workflows/' + workflow and
            observed['head_branch'] == BRANCH and observed['repository']['full_name'] == GITHUB,
            'Run identity mismatch')
    require(observed['status'] == 'completed' and observed['conclusion'] == 'success',
            f'Run {number} is {observed["status"]}/{observed["conclusion"]}')
    return {key: observed[key] for key in ('id', 'run_attempt', 'head_sha', 'head_branch', 'path', 'status', 'conclusion', 'html_url')}


def artifact(run, name):
    catalog = api(f'actions/runs/{run}/artifacts?per_page=100')
    selected = [a for a in catalog['artifacts'] if a['name'] == name and not a['expired']]
    require(len(selected) == 1, 'Expected exactly one attributable unexpired artifact')
    return {k: selected[0][k] for k in ('id', 'name', 'digest', 'size_in_bytes')}


def sha_file(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def validate_tree(commit, runtime):
    prefix = 'officina-di-fisica/'
    def read(rel):
        return subprocess.check_output(['git', 'show', commit + ':' + prefix + rel], cwd=REPO)
    def data(rel):
        return json.loads(read(rel))

    req = json.loads(git('show', commit + ':.github/cric-preintegration-request.json'))
    registry_file = 'editorial/batches/registry.json'
    registry = data(registry_file)
    require(hashlib.sha256(read(registry_file)).hexdigest() == req['registrySha256'], 'Registry digest mismatch')
    packages = [row['id'] for row in registry['batches']] + [row['revisionPackage'] for row in registry['activityBatches'] if 'revisionPackage' in row]
    terminal = 'editorial/reviews/runtime' + runtime[:12] + '-terminal-evidence/'
    idx = data(terminal + 'index.json')
    require(idx['status'] == 'ALL_TERMINAL_EVIDENCE_SAVED_GLOBAL_GATE_STILL_REQUIRED'
            and idx['runtimeSha256'] == runtime and idx['registrySha256'] == req['registrySha256']
            and [idx['expectedBatches'],idx['savedBatches'],len(idx['entries'])] == [len(packages)] * 3 and
            {i['batch'] for i in idx['entries']} == set(packages), 'Incomplete terminal package index')
    checks = {}
    for entry in idx['entries']:
        batch = entry['batch']
        require(entry['terminalExitCode'] == 0 and entry['caseCount'] > 0
                and entry['reportPath'] == terminal + batch + '-report.json'
                and entry['terminalMarkerPath'] == terminal + batch + '-completion.json', 'Unsuccessful or misplaced terminal proof')
        checks['editorial/batches/' + batch + '.json'] = entry['packageFileSha256']
        checks[entry['reportPath']] = entry['reportSha256']
        checks[entry['terminalMarkerPath']] = entry['terminalMarkerSha256']
    count = sum(e['caseCount'] for e in idx['entries'])
    require(count == idx['savedCases'], 'Terminal evidence total disagrees')
    pointer = data('editorial/corpus/checkpoint.json')
    generation = pointer['generation']
    require(re.fullmatch(r'generations/[0-9a-f]{64}',generation) and pointer['questionCount']==req['expectedQuestionCount'], 'Invalid current generation')
    folder = 'editorial/corpus/' + generation + '/'
    sums = {}
    for line in read(folder+'SHA256SUMS').decode().splitlines():
        checksum, name = line.split('  ',1)
        require(re.fullmatch(r'[0-9a-f]{64}',checksum) and Path(name).name == name and name not in sums, 'Invalid corpus index')
        sums[name] = checksum
    actual_names = set(git('ls-tree','--name-only',commit+':'+prefix+folder[:-1]).splitlines())
    require(set(sums) | {'SHA256SUMS'} == actual_names and sums['manifest.json'] == pointer['manifestSha256'], 'Incomplete generation index')
    checks.update({folder+name:value for name,value in sums.items()})
    manifest = data(folder+'manifest.json')
    require([manifest['questionCount'],manifest['activityCount'],manifest['revisedDraftCount'],manifest['reviewedActivityCount']] ==
            [req[key] for key in ('expectedQuestionCount','expectedActivityCount','expectedQuestionDrafts','expectedReviewedActivities')], 'Wrong corpus counts')
    require(manifest['privateAuthorPreviewCases'] + manifest['privateActivityPreviewCases'] == count, 'Manifest does not account for every browser case')
    # One Git process reads the immutable blobs; at most one small blob is in memory.
    with subprocess.Popen(['git','cat-file','--batch'],cwd=REPO,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as blobs:
        for path, digest in checks.items():
            blobs.stdin.write((commit+':'+prefix+path+'\n').encode()); blobs.stdin.flush()
            fields=blobs.stdout.readline().decode().strip().split()
            require(len(fields)==3 and fields[1]=='blob', 'Missing tested blob: '+path)
            raw=blobs.stdout.read(int(fields[2]));require(blobs.stdout.read(1)==b'\n', 'Corrupt Git blob stream')
            require(hashlib.sha256(raw).hexdigest()==digest, 'Failed file digest: '+path)
        blobs.stdin.close()
        require(blobs.wait()==0,'Git failed to read the verified delivery')
    return {'terminalBatches':len(packages),'terminalCases':count,'checkedFileDigests':len(checks),'generation':generation,'manifestSha256':pointer['manifestSha256']}


def receive():
    lock = WORK / 'verified-delivery.lock'
    with lock.open('a') as guard:
        fcntl.flock(guard,fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(Path(git('rev-parse','--show-toplevel')).resolve() == REPO.resolve() and
                git('rev-parse','HEAD') == PREINTEGRATION[1], 'Worktree identity or parent HEAD differs')
        return receive_locked()


def receive_locked():
    producer = receipt(PREVIEW)
    preview = artifact(PREVIEW[0], 'cric-preview-evidence-' + PREVIEW[1])
    require(preview['digest'] == 'sha256:' + ARTIFACT_SHA and preview['id'] == REQUEST['producerArtifactId'], 'Preview artifact identity changed')
    consumer = receipt(PREINTEGRATION)
    parent = PREINTEGRATION[1]
    incoming = artifact(PREINTEGRATION[0], 'cric-verified-delivery-' + parent)
    require(producer['run_attempt'] == REQUEST['producerAttempt'] and consumer['run_attempt'] == REQUEST['preintegrationAttempt'],
            'A bound workflow attempt changed')
    require(incoming['id'] == REQUEST['compactArtifactId'] and incoming['digest'] == REQUEST['compactArtifactDigest'],
            'Unexpected compact delivery artifact')
    require(git('merge-base','--is-ancestor','4df42bd41c7cbd5b8c294ddb9f0d6dd335de716f',parent) == ''
            and git('merge-base','--is-ancestor',REQUEST['scientificHead'],parent) == ''
            and git('merge-base','--is-ancestor','3bbed3c971b7ed470e7d02fbb68bfffdd1942d6b',parent) == '',
            'A separately verified scientific or HTTPS integration is absent')
    require(git('ls-remote','origin','refs/heads/'+BRANCH).split()[0] == parent, 'Shared branch moved during certification')
    with tempfile.TemporaryDirectory(prefix='verified-delivery-', dir=WORK) as tmp:
        tmp = Path(tmp)
        # Conservative headroom for the compressed download, bundle and fetched Git objects.
        require(shutil.disk_usage(tmp).free > incoming['size_in_bytes'] * 3 + 16 * 1024**2, 'Insufficient space for compact delivery')
        archive = tmp/'artifact.zip'
        with archive.open('xb') as stream:
            subprocess.run(['gh','api',f'repos/{GITHUB}/actions/artifacts/{incoming["id"]}/zip'],stdout=stream,check=True)
        require(archive.stat().st_size == incoming['size_in_bytes'], 'Wrong archive byte count')
        require('sha256:'+sha_file(archive) == incoming['digest'], 'Wrong GitHub archive digest')
        with zipfile.ZipFile(archive) as zipped:
            expected = {'cric-verified-delivery.bundle','cric-verified-delivery.sha256'}
            require({z.filename for z in zipped.infolist()} == expected and len(zipped.infolist()) == 2, 'Unexpected compact archive')
            for z in zipped.infolist():
                require(not z.is_dir() and not stat.S_ISLNK(z.external_attr >> 16), 'Unexpected artifact entry')
                with zipped.open(z) as source, (tmp/z.filename).open('xb') as target:
                    shutil.copyfileobj(source, target)
        archive.unlink()
        bundle=tmp/'cric-verified-delivery.bundle'
        declared=(tmp/'cric-verified-delivery.sha256').read_text().split()
        require(declared == [sha_file(bundle),'var/cric-verified-delivery.bundle'], 'Bundle digest mismatch')
        git('bundle','verify',bundle)
        heads=git('bundle','list-heads',bundle).splitlines()
        require(len(heads)==1 and heads[0].endswith(' refs/heads/cric-verified-delivery'),'Unexpected bundle references')
        commit=heads[0].split()[0]
        dest='refs/cric-receipts/'+str(PREINTEGRATION[0])
        git('fetch','--no-tags',bundle,'refs/heads/cric-verified-delivery:'+dest)
        require(git('rev-parse',dest)==commit and git('show','-s','--format=%P',commit)==parent,'Wrong delivery parent')
        changed=git('diff','--name-only',parent,commit).splitlines()
        require(changed and all(p.startswith(('officina-di-fisica/editorial/corpus/','officina-di-fisica/editorial/reviews/')) for p in changed),'Unexpected tested paths')
        require('officina-di-fisica/editorial/corpus/checkpoint.json' in changed,'The verified corpus checkpoint is absent')
        accepted_paths = dict((line.split('\t', 1)[1], line.split(' ', 2)[:2])
                              for line in git('ls-tree','-r',commit,'officina-di-fisica/editorial/corpus','officina-di-fisica/editorial/reviews').splitlines())
        require(all(accepted_paths.get(path) in (['100644','blob'],['100755','blob']) for path in changed),'Unexpected deletion, symlink or submodule in delivery')
        runtime_files=[p for p in changed if ('/runtime'+RUNTIME[:12]+'-terminal-evidence/') in p]
        require(runtime_files,'Missing runtime-bound terminal evidence')
        runtime = RUNTIME
        audit = validate_tree(commit, runtime)
        require(receipt(PREVIEW)==producer and receipt(PREINTEGRATION)==consumer, 'Run attempt or status changed during receipt')
        require(artifact(PREVIEW[0],preview['name'])==preview and artifact(PREINTEGRATION[0],incoming['name'])==incoming,'An artifact changed during receipt')
        require(git('rev-parse','HEAD') == parent and git('ls-remote','origin','refs/heads/'+BRANCH).split()[0] == parent,'Integration parent changed during receipt')
        report={'producer':producer,'producerArtifact':preview,'preintegration':consumer,'compactArtifact':incoming,'bundleSha256':declared[0],'commit':commit,'parent':parent,'paths':len(changed),'runtimeEvidencePaths':len(runtime_files),'verifiedManifest':audit}
        (WORK/'neon-science'/'verified-delivery-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report,indent=2))

if __name__ == '__main__':
    receive()
