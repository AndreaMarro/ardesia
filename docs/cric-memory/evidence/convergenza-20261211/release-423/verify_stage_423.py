from pathlib import Path
import json,hashlib,datetime
from zoneinfo import ZoneInfo
OUT=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/landing-release-423-0723')
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((OUT/'verification-input.json').read_text())
prep=json.loads((OUT/'preparation-receipt.json').read_text())
tree=raw['provider'];context=tree['context']
assert raw['deployment']['state']=='READY' and raw['deployment']['projectId']==prep['projectId']
assert context['totalFiles']==context['returnedFiles']==27 and context['truncated'] is False
found={row['path']:row['uid'] for row in tree['files']}
expected={'src/'+p:hashlib.sha1((OUT/'site'/p).read_bytes()).hexdigest() for p in prep['publicFiles']}
assert found==expected
assert raw['authenticatedResponse']['status']==200
body=raw['authenticatedResponse']['body'].encode()
assert sha(body)==prep['publicFiles']['index.html']
(OUT/'authenticated-index.html').write_bytes(body)
(OUT/'provider-files.json').write_text(json.dumps(tree,indent=2)+'\n')
receipt={'recordedAt':datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'sourceMerge':raw['sourceMerge'],'deploymentId':raw['deploymentId'],'providerFilesCompared':27,'providerFilesMatch':True,'providerTreeComplete':True,'authenticatedHomeStatus':200,'authenticatedHomeSHA256':sha(body),'manifestSHA256':prep['manifestSHA256'],'stagingPromoted':False,'publicDiaryUnchanged':True,'publicMaterialsUnchanged':True,'accessNote':'Authenticated Vercel access; no credentials or share URL persisted.','metadataLimit':raw['metadataLimit']}
(OUT/'stage-verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
old=OUT.parent/'landing-release-420-0557/audit_public_landing.py'
script=old.read_text().replace('fonti-pubbliche-20261211/manifest.json','orientamento-fonti-20261211/manifest.json').replace('1aefc0ff4c89bc2a9ac133934ded15a212ad9ccddfe1281579f2f7cec8745c58',prep['manifestSHA256']).replace('8f51c8ec3e029f6947c2b43ec51c1e7bbc09da60',raw['sourceMerge']).replace('dpl_91R7EcqsKVUedpARkeeW4eBJX9NH',raw['deploymentId'])
script=script.replace("OUT=Path(__file__).parent","OUT=Path(__file__).parent\nassert not (OUT/'public-byte-audit.json').exists(), 'Do not overwrite original public audit'")
(OUT/'audit_public_landing.py').write_text(script)
print(json.dumps(receipt))
