import assert from 'node:assert/strict';
import {spawn, execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {readFile, mkdtemp, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {createInterface} from 'node:readline';
import {createServer} from 'node:http';

export const digest = value => createHash('sha256').update(value).digest('hex');
const py = process.env.PYTHON || 'python3';
export async function core(app) {
  const data = await mkdtemp(path.join(tmpdir(), 'cric-mcp-apps-'));
  const env = {PATH:process.env.PATH, ASTRA_DATA:data, ASTRA_HOSTED:'0', ASTRA_HTTPS:'0', PYTHONDONTWRITEBYTECODE:'1'};
  function python(source, ...args) {
    return execFileSync(py, ['-c',source,...args], {cwd:app, env, encoding:'utf8'}).trim();
  }
  const proc = spawn(py, ['-Bu','app.py','serve','--port','0'],{cwd:app,env,stdio:['ignore','pipe','inherit']});
  const stopped = once(proc,'exit');
  const [line] = await Promise.race([once(createInterface({input:proc.stdout}),'line'),stopped.then(()=>{throw Error('Core non avviato');})]);
  const origin = line.match(/http:\/\/127\.0\.0\.1:\d+/u)[0];
  const library = path.join(data,'lezioni.json');
  const exported = Number(python([
    'from server import store','from server.editorial.service import editorial_library',
    'with store.connect() as db: snapshot=editorial_library(store.published(db),"C2")',
    '(store.DATA / "lezioni.json").write_text(store.encode(snapshot), encoding="utf-8")',
    'print(len(snapshot["records"]))'].join('\n')));
  function grant(email) {
    python('from server import store\nimport sys\nwith store.connect() as db: db.execute("INSERT INTO access SELECT id, ?, ? FROM users WHERE email = ?", ("C2","verifica",sys.argv[1]))',email);
  }
  function ledger() {
    return python(['import json','from server import store',
      'tables = ("reads","attempts","lab_events","resource_case_documents","resource_collections","resource_collection_deliveries")',
      'with store.connect() as db: print(json.dumps({table: db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] for table in tables}))'].join('\n'));
  }
  async function stop() { if (proc.exitCode === null && !proc.killed) { proc.kill(); await stopped; } }
  return {env, data, library, exported, grant, ledger, origin, py, stop,
    hash:async()=>digest(await readFile(library)), close:async()=>{await stop(); await rm(data,{recursive:true,force:true});}};
}
export async function host(bundle, javascript) {
  const server = createServer((req,res)=>{
    let mime='text/html; charset=utf-8', body='';
    if (req.url === '/app') body='<!doctype html><html lang="it"><title>Host MCP</title><p>Lezione esportata</p><iframe title="Scheda MCP" sandbox="allow-scripts" style="width:95%;height:220px"></iframe><script src="/js"></script>';
    else if (req.url === '/plain') {
      const match = /^\[([^\]]+)\]\((https?:\/\/[^\s)<"]+)\)$/u.exec(bundle.result.content[1].text);
      assert.equal(match[2],bundle.allowed);
      body='<!doctype html><html lang="it"><title>Host MCP testuale</title><h1>Biblioteca esportata</h1><a href="'+match[2]+'">'+match[1]+'</a>';
    } else if (req.url === '/js') { mime='text/javascript'; body=javascript; }
    else if (req.url === '/bundle') { mime='application/json'; body=JSON.stringify(bundle); }
    else res.statusCode=404;
    res.setHeader('content-type',mime); res.end(body);
  });
  server.listen(0,'127.0.0.1'); await once(server,'listening');
  return {origin:'http://127.0.0.1:'+server.address().port, close:()=>new Promise(resolve=>{server.close(resolve);server.closeAllConnections();})};
}
