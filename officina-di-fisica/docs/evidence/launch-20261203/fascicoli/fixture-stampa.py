"""Private isolated renderer fixture; prints built-in C6 in disposable storage. Not a product route."""
from http.server import BaseHTTPRequestHandler
import os,json,subprocess,sys,tempfile
from pathlib import Path
from urllib.parse import urlparse
root=Path(__file__).resolve().parents[1]
program = """import os,sys
from pathlib import Path
from server import store
store.initialize()
with store.connect() as db: rows=store.published(db)
os.environ['ASTRA_HOSTED']='1'
from server import printing
printing.generate(rows,'C6','dispensa',Path(sys.argv[1]))
"""
class handler(BaseHTTPRequestHandler):
 def do_POST(self):
  kind=urlparse(self.path).path
  if kind not in ('/api/before','/api/after') or os.environ.get('VERCEL_ENV')!='preview':
   self.send_error(404);return
  # Only the seed is available. The process receives no durable database credentials.
  with tempfile.TemporaryDirectory() as work:
   env={k:v for k,v in os.environ.items() if not k.startswith('TURSO_')}
   env.update(ASTRA_HOSTED='0',ASTRA_DATA=work,PYTHONDONTWRITEBYTECODE='1')
   env.pop('FONTCONFIG_FILE',None);env.pop('XDG_DATA_HOME',None)
   if kind=='/api/after':
    from server.adapters.cloud_chrome import VERSION
    env['FONTCONFIG_FILE']=str(root/'multidiscipline/fonts.conf')
    env['XDG_DATA_HOME']=str(Path(tempfile.gettempdir())/('officina-chromium-'+VERSION)/'fonts')
   res=subprocess.run([sys.executable,'-c',program,work],cwd=root,env=env,capture_output=True,timeout=160)
   if res.returncode:
    tail=res.stderr.decode(errors='replace').splitlines()[-1:]
    print('print fixture failed:',tail,flush=True)
    self.send_error(500);return
   pdf=(Path(work)/'C6-dispensa.pdf').read_bytes()
   self.send_response(200);self.send_header('Content-Type','application/pdf');self.send_header('Content-Length',str(len(pdf)));self.end_headers();self.wfile.write(pdf)
