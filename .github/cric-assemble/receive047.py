"""Verify the bounded 047 artifact, its review, selector and its Git delivery."""
from pathlib import Path
import hashlib,io,json,os,stat,subprocess,sys,zipfile
spec={'run':48627203317,'head':'9d6c15c564b7c7e58bd2c2f3b61ed2e2b1e10f4f','branch':'ops/cric-assemble-estremi-20261210','workflow':'.github/workflows/cric-estremi-047.yml','name':'catture-047-5f74'}
source='96fe9695a4f5a253d121a4b7438e3c7beda9d912';fix='97e148137232b6c643bb123e704deb7524d4e1dc';rt='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859';old='f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744';scope='officina-di-fisica/editorial/reviews/experiments-pressure-hydrostatics-047-5f74-20261210';ref='refs/heads/evidence/cric-047-5f74-20261210';selector='officina-di-fisica/tests/corpus/test_release_science.py';sha=lambda b:hashlib.sha256(b).hexdigest();root=Path(sys.argv[1]).resolve();repo=Path(sys.argv[2]).resolve();root.mkdir(parents=True,exist_ok=True)
def api(path):return json.loads(subprocess.check_output(['gh','api','repos/AndreaMarro/ardesia/'+path]))
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
r=api('actions/runs/'+str(spec['run']));assert (r['head_sha'],r['head_branch'],r['path'],r['status'],r['conclusion'])==(spec['head'],spec['branch'],spec['workflow'],'completed','success');jobs=api('actions/runs/'+str(spec['run'])+'/jobs')['jobs'];assert len(jobs)==1 and jobs[0]['name']=='catture' and jobs[0]['conclusion']=='success'
art,=[a for a in api('actions/runs/'+str(spec['run'])+'/artifacts')['artifacts'] if a['name']==spec['name'] and not a['expired']];assert art['size_in_bytes']<24*1024*1024
pack=root/'artifact.zip'
if not pack.is_file():
 with pack.open('xb') as f:subprocess.run(['gh','api','repos/AndreaMarro/ardesia/actions/artifacts/'+str(art['id'])+'/zip'],stdout=f,check=True)
assert pack.stat().st_size==art['size_in_bytes'] and 'sha256:'+sha(pack.read_bytes())==art['digest']
with zipfile.ZipFile(pack) as z:
 assert z.testzip() is None
 for i in z.infolist():
  if i.is_dir():continue
  assert not stat.S_ISLNK(i.external_attr>>16) and (i.filename.startswith('vista/') or i.filename in ('ricevuta.json','pressione-047.bundle'))
  target=(root/i.filename).resolve();assert root in target.parents;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(i))
rec=json.loads((root/'ricevuta.json').read_bytes());bundle=root/'pressione-047.bundle';assert rec['base']==fix and rec['runtime']==rt and rec['sorgente_richiesta_test_selettore']==source and rec['bundle_sha256']==sha(bundle.read_bytes()) and int(rec['run'])==spec['run'];assert [rec[k] for k in ('casi','png','svg','stati_geometrici','occlusioni_censite','proiezioni_da_approfondire')]==[40,188,94,140,0,0]
assert git('bundle','list-heads',str(bundle)).decode().split()==[rec['commit'],ref];git('bundle','verify',str(bundle));git('fetch','-q','--no-tags','--no-write-fetch-head',str(bundle),ref);new=rec['commit'];assert git('rev-parse',new+'^').decode().strip()==fix
changed=git('diff','--name-only',fix,new).decode().splitlines();assert len(changed)==291 and all(p.startswith(scope+'/') or p==selector for p in changed); readblob=lambda rev,p:git('show',rev+':'+p); assert readblob(new,selector)==readblob(fix,selector).replace(b'047-f7a1-20261210',b'047-5f74-20261210');review=json.loads(readblob(new,scope+'/review.json'));assert sha(readblob(new,scope+'/review.json'))==rec['review_sha256'] and review['runtimeProfileSha256']==rt
for f,checksum in review['files'].items(): assert f==Path(f).name and sha(readblob(new,scope+'/'+f))==checksum
oldroot=scope.replace('047-5f74','047-f7a1');assert json.loads(readblob(new,scope+'/actual-runtime.json'))==json.loads(readblob(fix,oldroot+'/actual-runtime.json'))
for n in rec['protocolli']: assert readblob(new,scope+'/'+n)==readblob(fix,oldroot+'/'+n).replace(old.encode(),rt.encode())
sel={}
for f,v in json.loads((root/'vista/index.json').read_bytes()).items():
 assert v['sha256']==sha((root/'vista'/f).read_bytes());sel.update(v['sources'])
assert len(sel)==188 and all(review['files'][f]==v for f,v in sel.items())
if '--overlay' in sys.argv:
 for p in changed:
  t=(repo/p).resolve();assert repo in t.parents;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(readblob(new,p))
verified={'run':spec['run'],'job':jobs[0]['id'],'source':source,'commit':new,'artifact':art['id'],'artifactSha256':art['digest'],'bundleSha256':rec['bundle_sha256'],'reviewSha256':rec['review_sha256'],'verifiedFiles':len(review['files']),'changedPaths':len(changed),'png':188,'svg':94,'states':140};(root/'ricevuta-verificata.json').write_text(json.dumps(verified,indent=2)+'\n');print(json.dumps(verified),flush=True)
