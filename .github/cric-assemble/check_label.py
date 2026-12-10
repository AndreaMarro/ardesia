"""Bound the one permitted visual change by authentic runtime bytes and independent geometry."""
from copy import deepcopy
import hashlib, json, math, subprocess
from pathlib import Path
OLD='f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
NEW='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859'
PRODUCT='b9e34a00a3c29579478288dffd38ece37608d207'
FIX='97e148137232b6c643bb123e704deb7524d4e1dc'
SOURCE='96fe9695a4f5a253d121a4b7438e3c7beda9d912'
LABEL='Due estremi alla stessa quota'
APP='officina-di-fisica/'
FILE='static/js/banchi/voci/apparati/meccanica.js'
OLD_BLOB='9be7ce68847af3d901374e98c7511921d6177d939c547e9b03f2c07a0ebd857d'
NEW_BLOB='66f9fe5a7a531bf7ee448271dbdd1c0ee1a17939db6c01da2756beff779ddc69'
def sha(b):return hashlib.sha256(b).hexdigest()
def validate_source(fingerprint):
    git=lambda *args:subprocess.check_output(['git',*args]); orig=git('show',PRODUCT+':'+APP+FILE); fixed=git('show',FIX+':'+APP+FILE)
    before=f"b.label([0, 1.12, 0], '{LABEL}');".encode();after=f"b.label([0, 1.2, path[0][2]], '{LABEL}');".encode()
    assert orig.count(before)==fixed.count(after)==1 and orig.replace(before,after)==fixed
    assert sha(orig)==OLD_BLOB and sha(fixed)==NEW_BLOB and fixed==Path(FILE).read_bytes()
    assert git('diff','--name-only',PRODUCT,FIX).decode().splitlines()==[APP+FILE]
    assert git('rev-parse',SOURCE+':officina-di-fisica')==git('rev-parse',FIX+':officina-di-fisica')
    old=json.loads(Path('editorial/reviews/current/035',OLD,'report.json').read_bytes())['runtimeFingerprint'];assert old['sha256']==OLD
    assert fingerprint['sha256']==NEW and old['protocolSha256']==fingerprint['protocolSha256'] and old['files'].keys()==fingerprint['files'].keys()
    delta={k:(old['files'][k],fingerprint['files'][k]) for k in old['files'] if old['files'][k]!=fingerprint['files'][k]};assert delta=={FILE:(OLD_BLOB,NEW_BLOB)}
    return {'changedPath':FILE,'oldFileSha256':OLD_BLOB,'newFileSha256':NEW_BLOB,'previousRuntime':OLD,'currentRuntime':NEW,'runtimeFileCount':len(fingerprint['files'])}
def validate_geometry(old,new):
    assert len(old['frames'])==len(new['frames'])==1245 and old['summary']==new['summary']
    target='SIM-C1-L008-01';inputs=[]
    for first,second in zip(old['frames'],new['frames']):
        if first['id']!=target:
            assert first==second;continue
        expected=deepcopy(first);table=expected['elements'];label,=[e for e in table if e['kind']=='label' and e['text']==LABEL];assert label['p']==[0,1.12,0]
        markers=[e['p'] for e in table if e['kind']=='ball']; assert len(markers)==2 and markers[0][1:]==markers[1][1:];path=next(v['points'] for v in table if v['kind']=='line' and not v['dash']);assert (path[0],path[-1])==tuple(markers)
        x=first['input']; assert math.isclose(sum(math.dist(p,q) for p,q in zip(path,path[1:])),1.55*x,rel_tol=1e-12);inputs.append(x)
        label['p']=[0,1.2,markers[0][2]];assert expected==second,'Geometry differs beyond the expected label position.'
    assert sorted(inputs)==[1,1.5,2,2.5,3,3.5,4,4.5,5]
    return {'identicalFrames':len(new['frames'])-len(inputs),'labelOnlyFrames':len(inputs),'controlValues':sorted(inputs),'targetId':target,'equalEndpointHeight':True,'allPathsAndVectorsIdentical':True}
