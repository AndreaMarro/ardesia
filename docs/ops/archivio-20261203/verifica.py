"""Verifica il catalogo storico e le impronte delle consegne su un tree Git esplicito."""
import argparse
from collections import Counter
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ref', default='HEAD')
args = parser.parse_args()
root = Path(__file__).resolve().parents[3]
directory = Path(__file__).resolve().parent.relative_to(root)

def git(*args):
    return subprocess.check_output(['git', '-C', str(root), *args])

def read(name):
    return git('show', f'{args.ref}:{directory / name}')

def records(name):
    return list(csv.DictReader(StringIO(read(name).decode())))

snapshot = json.loads(read('ingresso.json'))
prs, branches, commits = (records(name) for name in ['pull-request.csv', 'rami.csv', 'commit-del-giorno.csv'])
assert len({r['numero'] for r in prs}) == len(prs)
assert Counter(r['stato'] for r in prs) == snapshot['prPerStato']
assert len({r['ramo'] for r in branches}) == len(branches)
assert Counter(r['riscontro'] for r in branches) == snapshot['ramiPerRiscontro']
assert len({r['sha'] for r in commits}) == len(commits) == snapshot['commitDelGiornoDistintiSulleTreRef']
by_pr = {p['numero']: p for p in prs}
for row in branches:
    for number in row['pr_punta_esatta'].split():
        pull = by_pr[number]
        assert (pull['sha_head'], pull['ramo']) == (row['sha'], row['ramo'])
for name, sha in snapshot['ref'].items():
    assert next(r['sha'] for r in branches if r['ramo'] == name) == sha
originals = json.loads(read('commit-recuperati.json'))
assert len({r['tag'] for r in originals}) == len(originals) == 5
assert all(r['tag'].endswith(r['sha'][:12]) and r['sha'] != r['equivalentePubblico'] for r in originals)
actions = records('artefatti-ci.csv')
audit = json.loads(read('revisione/riscontro.json'))['artefattiCIAudit']
assert len({r['artefatto'] for r in actions}) == len(actions) == audit['totale']
assert len({r['run'] for r in actions}) == audit['run']
health = snapshot['pubblico']; assert health['healthBefore'] == health['healthAfter']
assert all(health['guestGET'][f'/api/course/C{i}']['mode'] == 'verifica' for i in range(1,7))
files = json.loads(read('file-recuperati.json'))
for file in files:
    raw = read(file['percorso'])
    assert hashlib.sha256(raw).hexdigest() == file['sha256'] and len(raw) == file['byte'], file['percorso']
print(f'{args.ref}: {len(prs)} PR, {len(branches)} rami, {len(commits)} commit del giorno, '
      f"{len(snapshot['issueAperte'])} issue aperte e {len(files)} file recuperati verificati.")
