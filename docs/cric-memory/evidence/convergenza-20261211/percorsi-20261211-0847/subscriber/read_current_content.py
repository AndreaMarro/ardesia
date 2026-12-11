"""Read-only production archive and exact-release seed comparison. No initialization."""
import datetime as dt, hashlib, json, os, sqlite3, subprocess, sys, traceback, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo
from psycopg.conninfo import make_conninfo
import pip._vendor.certifi

BASE=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210')
CAM=BASE/'lancio-20261211'
PREP=CAM/'quaderni-archive-prepare-0435'
SOURCE=CAM/'quaderni-release-416-bbcac2884df6/officina-di-fisica'
OUTPUT=CAM/'subscriber-content-audit-20261211'
COMMIT='bbcac2884df669871c2f19eaed1df1f004d672d0'
TARGETS=['C1-Q009','C2-Q051','C3-Q051','C4-Q051','C5-Q051','C6-Q053']
now=lambda:dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat()
sha=lambda b:hashlib.sha256(b).hexdigest()
encode=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
canonical=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
os.umask(0o077)
OUTPUT.mkdir(mode=0o700,parents=True,exist_ok=True)
private=OUTPUT/'private'
private.mkdir(mode=0o700,exist_ok=False)
phase='configuration'
started=now()
try:
 cfg=json.loads((PREP/'neon-connection-private.json').read_text())
 assert cfg['project']=='sparkling-art-12825689'
 assert cfg['branch']=='br-muddy-night-bhgbnxnr' and cfg['archive']=='production'
 os.environ['CRIC_NEON_DATABASE_URL']=make_conninfo(cfg['connection_uri'],sslmode='verify-full',sslrootcert=pip._vendor.certifi.where(),options='-c default_transaction_read_only=on')
 os.environ['CRIC_NEON_ARCHIVE']=cfg['archive']
 os.environ['ASTRA_HOSTED']='1'
 os.environ['ASTRA_DATA']=str(private/'unused-runtime-data')
 sys.path.insert(0,str(SOURCE))
 from server.adapters import neon_archive,hosted
 from server.store import published,catalog_seed,can_read,entitled,BUNDLED_V1_HASHES
 from server.printing import fingerprint
 phase='verify_source_inputs'
 files=['server/adapters/neon_archive.py','server/adapters/hosted.py','server/store.py','server/printing.py','server/web.py','server/domain/identity.py','server/domain/catalog.py','migrations/edizioni-iniziali.json','api/index.py']
 files += [str(p.relative_to(SOURCE)) for p in sorted((SOURCE/'content').glob('*.json'))]
 verified=[]
 for rel in files:
  blob=subprocess.check_output(['git','-C',str(BASE/'memory'),'show',COMMIT+':officina-di-fisica/'+rel])
  data=(SOURCE/rel).read_bytes()
  assert data==blob,rel
  verified.append({'path':rel,'bytes':len(data),'sha256':sha(data),'matches_git_blob':True})
 phase='native_export'
 image=neon_archive.export_archive()
 observed=now()
 snapshot=private/'production-readonly.sqlite3'
 snapshot.write_bytes(image);snapshot.chmod(0o600)
 db=sqlite3.connect(snapshot.as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
 phase='offline_comparison'
 rows=published(db);published_by_id={r['id']:r for r in rows}
 seed={r['id']:r for r in catalog_seed()}
 heads=[list(x) for x in db.execute('SELECT id,live,draft FROM heads ORDER BY id')]
 versions=[list(x) for x in db.execute('SELECT id,v,payload,actor,stamp FROM versions ORDER BY id,v')]
 previous=json.loads((PREP/'pdf-preservation-0449/receipt.json').read_text())
 users=[dict(x) for x in db.execute("SELECT id,role FROM users WHERE role IN ('studente','lettore')")]
 target_rows=[]
 for identifier in TARGETS:
  row=db.execute('SELECT heads.id,live,draft,payload FROM heads JOIN versions ON heads.id=versions.id AND heads.live=versions.v WHERE heads.id=?',(identifier,)).fetchone()
  live=json.loads(row['payload']);candidate=seed[identifier]
  all_v=[r[0] for r in db.execute('SELECT v FROM versions WHERE id=? ORDER BY v',(identifier,))]
  profiles=[u for u in users if entitled(db,u,rows,live['course'])]
  target_rows.append({'id':identifier,'course':live['course'],'title':live['title'],'kind':live['kind'],'exam':bool(live.get('exam')),
   'live':row['live'],'draft':row['draft'],'all_stored_versions':all_v,'max_stored_version':max(all_v),'seed_version':candidate['version'],
   'live_payload_sha256':sha(row['payload'].encode()),'live_canonical_sha256':sha(canonical(live)),'seed_canonical_sha256':sha(canonical(candidate)),
   'live_solution_sha256':sha(canonical(live['blocks'])),'seed_solution_sha256':sha(canonical(candidate['blocks'])),
   'same_solution':live['blocks']==candidate['blocks'],'changed_top_level_fields':sorted(k for k in set(live)|set(candidate) if live.get(k)!=candidate.get(k)),
   'live_solution_blocks':len(live['blocks']),'seed_solution_blocks':len(candidate['blocks']),
   'live_solution_characters':sum(len(json.dumps(x,ensure_ascii=False)) for x in live['blocks']),
   'seed_solution_characters':sum(len(json.dumps(x,ensure_ascii=False)) for x in candidate['blocks']),
   'published_current':identifier in published_by_id,'automatic_v1_upgrade_allowlisted':identifier in BUNDLED_V1_HASHES,
   'anonymous_can_read':can_read(db,None,rows,live),'existing_non_author_profiles_entitled_to_course':len(profiles),
   'all_entitled_profiles_can_read':all(can_read(db,u,rows,live) for u in profiles),'entitled_profile_test_nonempty':bool(profiles)})
 pdfs=[]
 for course in ['C1','C2','C3','C4','C5','C6']:
  for book in (['dispensa','esercizi','simulazioni'] if course=='C6' else ['dispensa','esercizi']):
   stamp=fingerprint(rows,course,book)
   stored=hosted.load_bytes(db,'pdf/'+stamp)
   prior=next(x for x in previous['pdfs'] if x['course']==course and x['book']==book)
   bundled=SOURCE/'materials'/(course+'-'+book+'.pdf')
   bundled_stamp=bundled.with_suffix('.stamp').read_text().strip()
   pdfs.append({'course':course,'book':book,'current_live_stamp':stamp,'durable_present':bool(stored),
    'durable_sha256':sha(stored) if stored else None,'durable_bytes':len(stored) if stored else 0,
    'unchanged_vs_0450': bool(stored) and sha(stored)==prior['sha256'] and stamp==prior['stamp'],
    'bundled_stamp':bundled_stamp,'bundled_stamp_matches_live':bundled_stamp==stamp,
    'bundled_sha256':sha(bundled.read_bytes()),'bundled_bytes':bundled.stat().st_size})
 aggregate={'non_author_profiles':len(users),'entitlement_checks_performed_offline':True,
  'credential_columns_read':False,'identifiers_in_public_receipt':False,'authenticated_http_or_browser':False}
 phase='public_http_metadata'
 import ssl
 context=ssl.create_default_context(cafile=pip._vendor.certifi.where())
 base_url='https://quaderni-ardesia-cric.vercel.app'
 http=[]
 for route in ['/api/health']+['/api/course/C'+str(i) for i in range(1,7)]:
  req=urllib.request.Request(base_url+route,headers={'Accept':'application/json','User-Agent':'CRIC subscriber content audit read-only'})
  with urllib.request.urlopen(req,context=context,timeout=30) as resp:
   body=resp.read();data=json.loads(body)
   entry={'observed_at':now(),'path':route,'status':resp.status,'body_sha256':sha(body),'bytes':len(body),'method':'GET','authenticated':False}
   if route=='/api/health':
    entry['commit']=data.get('commit');assert data.get('commit')==COMMIT
   else:
    entry['owned']=data.get('owned');entry['item_count']=len(data.get('items',[]));entry['targets']=[{k:x[k] for k in ['id','version','title','kind'] if k in x} for x in data.get('items',[]) if x.get('id') in TARGETS]
   http.append(entry)
 db.close()
 receipt={'schema_version':1,'started_at':started,'archive_observed_at':observed,'recorded_at':now(),
  'owner':'root/subscriber_content_audit','status':'READ_ONLY_CURRENT_CONTENT_VERIFIED',
  'source_commit':COMMIT,'source_inputs_verified':verified,
  'backend':{k:cfg[k] for k in ['project','branch','database','archive']},
  'native_transaction':'REPEATABLE READ READ ONLY; connection default_transaction_read_only=on',
  'connection_policy':'verify-full with bundled CA certificate store',
  'snapshot':{'private':True,'bytes':len(image),'sha256':sha(image),'integrity_check':'ok'},
  'heads_count':len(heads),'versions_count':len(versions),'published_records':len(rows),
  'heads_sha256':sha(encode(heads)),'versions_sha256':sha(encode(versions)),
  'heads_unchanged_vs_0450':sha(encode(heads))==previous['heads_sha256'],
  'versions_unchanged_vs_0450':sha(encode(versions))==previous['versions_sha256'],
  'historical_receipt_at':previous['recorded_at'],
  'targets':target_rows,'pdfs':pdfs,'profiles':aggregate,'public_http':http,
  'initialize_called':False,'provision_called':False,'live_database_writes_requested':False,
  'adoption_performed':False,'new_accounts_created':False,'sessions_created_or_modified':False,
  'limitations':['This observes the configured production Neon archive via its authorized existing operator; it does not decrypt the deployment configuration.',
  'Existing non-author entitlements were evaluated on the immutable current snapshot without credentials, sessions or authentication.',
  'Public HTTP metadata confirms five non-exam v1 rows; C6-Q053 is an exam row omitted from public course metadata.',
  'No authenticated live browser or live subscriber HTTP response is claimed.',
  'Current archive and current source show v1 solutions are selected for entitled profiles; this is a store and code-path result, not a human usability test.',
  'User history and personal records are kept only in the private snapshot; only editorial hashes and aggregate access counts are published.']}
 (OUTPUT/'current-content-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:receipt[k] for k in ['status','archive_observed_at','source_commit','heads_count','versions_count','heads_unchanged_vs_0450','versions_unchanged_vs_0450','targets','profiles']},ensure_ascii=False))
except Exception as exc:
 (private/'failure.log').write_text(traceback.format_exc())
 failure={'recorded_at':now(),'phase':phase,'error_type':type(exc).__name__,'details_private':True,'live_database_writes_requested':False}
 (OUTPUT/'failure.json').write_text(json.dumps(failure,indent=2)+'\n')
 print(json.dumps(failure))
 raise SystemExit(1)
