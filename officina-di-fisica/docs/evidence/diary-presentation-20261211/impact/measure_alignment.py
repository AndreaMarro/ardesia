"""Recheck the aligned branch with the exact original fingerprint implementation."""
import datetime,hashlib,importlib.util,io,json,os,shutil,subprocess,sys,tarfile
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

repo,deps,proof=map(Path,sys.argv[1:4]);out=proof/'alignment-runtime.json'
assert not out.exists(), 'Keep prior observations'
git=['git','-c','gc.auto=0','-C',str(repo)]
head=subprocess.check_output([*git,'rev-parse','HEAD'],text=True).strip()
upstream=subprocess.check_output([*git,'rev-parse','refs/remotes/origin/fix/cric-runtime-evidence-20261211'],text=True).strip()
helper=proof/'measured-001/runtime_fingerprint.py'
spec=importlib.util.spec_from_file_location('unaltered_runtime_fingerprint',helper)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
roots=['server','static','content','contracts','migrations','policies','extensions','package.json','package-lock.json','tools/corpus_engineering/draft_import.py']
result={}
for label,ref,expected_file in [('base',upstream,'base-runtime.json'),('candidate',head,'candidate-runtime.json')]:
    expected=json.loads((proof/'measured-001'/expected_file).read_text())
    assert hashlib.sha256(helper.read_bytes()).hexdigest()==expected['protocolSha256']
    assert subprocess.check_output([*git,'show',ref+':officina-di-fisica/tools/corpus_engineering/runtime_fingerprint.py'])==helper.read_bytes()
    present=subprocess.check_output([*git,'ls-tree','--name-only',ref+':officina-di-fisica'],text=True).splitlines()
    raw=subprocess.check_output([*git,'archive',ref+':officina-di-fisica','--',*[name for name in roots if name.split('/')[0] in present]])
    with TemporaryDirectory(prefix='aligned-diary-runtime-',dir=proof) as temporary:
        dest=Path(temporary)
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            assert sum(member.size for member in archive.getmembers())<=64*1024*1024
            archive.extractall(dest,filter='data')
        for name in ['axe-core/axe.min.js','axe-core/package.json','playwright/package.json']:
            target=dest/'node_modules'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(deps/name,target)
        os.environ['ASTRA_EXTENSIONS']=str(dest/'extensions')
        actual=module.runtime_fingerprint(dest)
        assert actual==expected,(label,actual['sha256'])
        result[label]={'commit':ref,'runtimeSha256':actual['sha256'],'files':len(actual['files']),'entireManifestMatchesEarlierMeasurement':True}
result.update(recordedAt=datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),helperSHA256=hashlib.sha256(helper.read_bytes()).hexdigest(),providerRequests=0,corpusBrowserRuns=0)
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
