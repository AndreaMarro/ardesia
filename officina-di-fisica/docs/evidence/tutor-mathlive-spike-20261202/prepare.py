"""Prepare disposable local assets; never changes the source repository."""
from pathlib import Path
import base64,hashlib,json,shutil,subprocess,tarfile,sys
ROOT=Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit('Usage: python3 prepare.py /absolute/path/to/ardesia-checkout')
REPO=Path(sys.argv[1]).resolve()
RUNTIME=ROOT/'.runtime';SITE=RUNTIME/'site'
PIN='3c31fe930efe7ab6cc62a15d8894df9735bdc234'
INTEGRITY='sha512-UOpJsQ6h1eeN0xZULGTl1MwUB/lZLCDuzKeHvKEh7Zra8U/rtgDNrssj5PZdJtBTIV48AfEhtv6rv47AeMOxJA=='
RUNTIME.mkdir(exist_ok=True)
archive=RUNTIME/'mathlive-0.110.0.tgz'
if not archive.exists():
 result=subprocess.run(['npm','pack','mathlive@0.110.0','--ignore-scripts','--json','--pack-destination',str(RUNTIME),'--cache',str(RUNTIME/'npm-cache')],capture_output=True,text=True,check=True)
 (ROOT/'npm-pack.json').write_text(result.stdout)
assert 'sha512-'+base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode()==INTEGRITY
with tarfile.open(archive) as tf:
 for member in tf.getmembers():
  p=Path(member.name)
  assert not p.is_absolute() and '..' not in p.parts
 tf.extractall(RUNTIME/'npm',filter='data')
pkg=RUNTIME/'npm/package'
meta=json.loads((pkg/'package.json').read_text());assert meta['version']=='0.110.0'
(SITE/'mathlive').mkdir(parents=True,exist_ok=True)
for name in ['mathlive.mjs','fonts']:
 p=pkg/name
 if p.is_dir():shutil.copytree(p,SITE/'mathlive'/name,dirs_exist_ok=True)
 else:shutil.copyfile(p,SITE/'mathlive'/name)
(ROOT/'licenses').mkdir(exist_ok=True)
shutil.copyfile(pkg/'LICENSE.txt',ROOT/'licenses/MathLive-LICENSE.txt')
files=['static/js/ui.js','static/js/recupero/bozza.js','static/js/recupero/cinematica.js','static/vendor/katex.min.js','static/vendor/katex.min.css','static/vendor/KaTeX-LICENSE']
tracked=subprocess.check_output(['git','-C',str(REPO),'ls-tree','-r','--name-only',PIN,'officina-di-fisica/static/vendor/fonts/'],text=True).splitlines()
files += [p.removeprefix('officina-di-fisica/') for p in tracked]
source=[]
for f in files:
 data=subprocess.check_output(['git','-C',str(REPO),'show',PIN+':officina-di-fisica/'+f])
 out=SITE/'cric'/f;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 source.append({'path':'officina-di-fisica/'+f,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
shutil.copyfile(SITE/'cric/static/vendor/KaTeX-LICENSE',ROOT/'licenses/KaTeX-LICENSE')
for name in ['index.html','spike.mjs','style.css']:shutil.copyfile(ROOT/name,SITE/name)
assets=[{'path':p.relative_to(SITE).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(SITE.rglob('*')) if p.is_file()]
record={'runtimeCommit':PIN,'mathlive':{'version':meta['version'],'license':meta.get('license'),'registry':'https://registry.npmjs.org/mathlive/-/mathlive-0.110.0.tgz','integrity':INTEGRITY,'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest()},'nativeSources':source,'servedAssets':assets,'runtimeDirectory':'.runtime','runtimeExcludedFromFinalManifest':True}
(ROOT/'asset-provenance.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'mathlive':meta['version'],'nativeFiles':len(source),'servedAssets':len(assets)}))
