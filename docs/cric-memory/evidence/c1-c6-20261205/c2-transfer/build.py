import json, hashlib, subprocess, sys
from pathlib import Path
here = Path(__file__).parent
repo = here.parent.parent
catalog = Path(sys.argv[1]) if len(sys.argv)>1 else repo / '.c2-pilot/officina-di-fisica/content/C2.json'
original, = [r for r in json.loads(catalog.read_text()) if r['id'] == 'C2-Q044']
assert (original['version'], original['skill'], original['answer']['value']) == (1, 'C2-L005', 22)
output = subprocess.check_output(['node', str(here/'fixture-space.cjs')], text=True)
rows = json.loads(output.split('\n',1)[1])
new = []
for r in rows:
    if r['mode'] != 'ramo': continue
    a, total = r['given']['A'], r['given']['ingresso']
    for minutes in ['ramo', 'ingresso']:
        y = dict(id=r['id']+':'+minutes, minutes=minutes, inlet=total if minutes=='ramo' else total*60,
                 known=a*60 if minutes=='ramo' else a, answer=r['answer'])
        # Independent check in volumes over 1 minute (all values are volumes of water).
        inlet_min = y['inlet'] * (60 if minutes=='ramo' else 1)
        known_min = y['known'] * (1 if minutes=='ramo' else 60)
        assert inlet_min - known_min == 60*y['answer'] > 0
        assert y['answer'] != total / 2 and y['answer'] != y['inlet']-y['known']
        new.append(y)
assert len(new) == len({x['id'] for x in new}) == 12
data = dict(original=dict(prompt=original['prompt'],answer=22), variants=new)
template = (here/'template.html').read_text()
assert template.count('__PAYLOAD__') == 1
artifact = here/'C2-recupero-portate.html'
artifact.write_text(template.replace('__PAYLOAD__', json.dumps(data, ensure_ascii=False).replace('<','\\u003c')))
print('Fixture canonica Space:',output.splitlines()[0])
print('12 trasformazioni validate con bilancio su 60 s; SHA256',hashlib.sha256(artifact.read_bytes()).hexdigest())
