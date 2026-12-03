import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { once } from 'node:events';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';

const root = path.resolve(process.argv[2] || '');
const require = createRequire(path.join(root, 'package.json'));
const { Client } = require('@modelcontextprotocol/sdk/client/index.js');
const { StdioClientTransport } = require('@modelcontextprotocol/sdk/client/stdio.js');
const { chromium } = require('playwright');
const { version: sdkVersion } = JSON.parse(await readFile(path.join(root, 'node_modules/@modelcontextprotocol/sdk/package.json'), 'utf8'));
const head = execFileSync('git', ['rev-parse', 'HEAD'], {cwd:root, encoding:'utf8'}).trim();
assert.match(process.argv[3] || '', /^[a-f0-9]{40}$/);
assert.equal(head, process.argv[3]);
assert.ok(process.argv[4], 'Percorso della ricevuta richiesto');
assert.equal(execFileSync('git', ['status','--porcelain','--untracked-files=no','--','.'], {cwd:root,encoding:'utf8'}).trim(), '');
const scratch = await mkdtemp(path.join(tmpdir(), 'cric-mcp-c2-'));
const library = path.join(scratch, 'c2.json');
const env = {PATH:process.env.PATH, ASTRA_HOSTED:'0', ASTRA_DATA:scratch, PYTHONDONTWRITEBYTECODE:'1'};
const py = code => execFileSync('python3', ['-c',code], {cwd:root,env,encoding:'utf8'}).trim();
const digest = value => createHash('sha256').update(value).digest('hex');
const fingerprintDatabase = () => py(`
from hashlib import sha256
from server import store
fingerprint = sha256()
with store.connect() as db:
    for row in db.iterdump():
        fingerprint.update(row.encode() + bytes([0]))
print(fingerprint.hexdigest())
`);
const normalize = text => text.replace(/\s+/gu, ' ').trim();
const target = 'C2-L008';
const outside = 'C1-L001';
const client = new Client({name:'cric-c2-local-evidence',version:'1.0.0'});
const transport = new StdioClientTransport({
  command:'python3', cwd:root, env,
  args:['-m','tools.assistente_editoriale','mcp','--library',library,'--course','C2','--allow','search','--allow','read']
});
let service, browser;
try {
  const count = Number(py(`
from pathlib import Path
from server import store
from server.editorial.service import editorial_library
store.initialize()
with store.connect() as db:
    rows = store.published(db)
    assert any(r["id"] == "C1-L001" and r["course"] == "C1" for r in rows)
    snapshot = editorial_library(rows, "C2")
    assert all(r["course"] == "C2" and r["kind"] == "lesson" for r in snapshot["records"])
    (store.DATA / "c2.json").write_text(store.encode(snapshot), encoding="utf-8")
    print(len(snapshot["records"]))
`));
  service = spawn('python3', ['-uc', `
from http.server import ThreadingHTTPServer
from multidiscipline.web import Handler
class Quiet(Handler):
    def log_message(self, *_):
        pass
server = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
print(server.server_port, flush=True)
server.serve_forever()
`], {cwd:root,env,stdio:['ignore','pipe','inherit']});
  const [port] = await Promise.race([
    once(service.stdout,'data'),
    once(service,'exit').then(() => { throw Error('Fixture HTTP non disponibile'); })
  ]);
  const origin = 'http://127.0.0.1:' + Number(String(port).trim());
  browser = await chromium.launch();
  const context = await browser.newContext({locale:'it-IT'});
  await context.route('**/*', route =>
    new URL(route.request().url()).origin === origin ? route.continue() : route.abort());
  const register = await context.request.post(origin + '/api/register', {
    headers:{'X-Astra-Request':'1'},
    data:{email:'fixture-c2@example.test', password:'local-fixture-example'}
  });
  assert.equal(register.status(), 200);
  assert.equal((await context.request.get(origin + '/api/item/' + target)).status(), 403);
  py(`
from server import store
with store.connect() as db:
    uid = db.execute("SELECT id FROM users WHERE email = ?", ("fixture-c2@example.test",)).fetchone()[0]
    db.execute("INSERT INTO access VALUES(?,?,?)", (uid, "C2", "verifica"))
`);
  const originalDatabase = fingerprintDatabase();
  const originalLibrary = digest(await readFile(library));
  await client.connect(transport);
  const protocolServer = client.getServerVersion();
  const toolNames = (await client.listTools()).tools.map(tool => tool.name);
  assert.deepEqual(toolNames, ['search','read']);
  async function tool(name, args) {
    const reply = await client.callTool({name, arguments:args});
    assert.equal(Boolean(reply.isError), false, name);
    return JSON.parse(reply.content[0].text);
  }
  const matches = await tool('search', {query:'Poiseuille'});
  assert.equal(matches[0]?.id, target, 'first search result');
  const lesson = await tool('read', {id:target});
  assert.equal(lesson.id, target);
  assert.equal(lesson.version, matches[0].version);
  assert.ok(lesson.title === matches[0].title);
  const denied = await client.callTool({name:'read',arguments:{id:outside}});
  assert.equal(denied.isError, true);
  assert.match(denied.content[0].text, /fuori dall’ambito editoriale/);
  for (const name of ['propose','write']) {
    await assert.rejects(client.callTool({name,arguments:{}}), {code:-32602});
  }
  await client.close();
  assert.equal(fingerprintDatabase(), originalDatabase, 'MCP ledger');
  assert.equal(digest(await readFile(library)), originalLibrary, 'snapshot unchanged');

  const page = await context.newPage();
  const mutations = [];
  page.on('request', request => { if (!['GET','HEAD'].includes(request.method())) mutations.push(request.method()); });
  const reply = page.waitForResponse(response => new URL(response.url()).pathname === '/api/item/' + target);
  await page.goto(origin + '/#materiale/C2-L008/C2');
  const liveResponse = await reply;
  assert.equal(liveResponse.status(), 200);
  const live = await liveResponse.json();
  assert.equal(live.id, lesson.id);
  assert.equal(live.version, lesson.version);
  assert.ok(live.title === lesson.title);
  const reader = page.locator('.reader');
  await reader.getByRole('heading', {level:1}).waitFor();
  assert.ok(normalize(await reader.locator('h1').innerText()) === normalize(lesson.title), 'rendered title');
  assert.match(await reader.locator('.meta').innerText(), /C2-L008/u);
  assert.equal(await reader.getByRole('button',{name:'Segna come letta'}).count(), 1);
  const rendered = (await reader.locator('.lettura-contenuto p:visible').allTextContents()).map(normalize);
  const passageIndex = lesson.passages.findIndex(part =>
    normalize(part).length > 100 && rendered.some(paragraph => paragraph.includes(normalize(part))));
  assert.ok(passageIndex >= 0, 'recognisable passage in rendered reader DOM');
  assert.equal(live.readVersion, null);
  assert.deepEqual(mutations, []);
  assert.equal(fingerprintDatabase(), originalDatabase, 'reader ledger');
  const receipt = {
    outcome:'PASS', head, sdk:sdkVersion,
    browser:browser.version(), snapshotSource:'fresh SQLite, published rows of bundled seed via canonical editorial_library',
    snapshotCourse:'C2', lessons:count, protocolServer,
    query:'Poiseuille', firstResult:target, edition:lesson.version, toolNames,
    denied:{outsidePublishedLesson:outside, outsideRead:'tool error', propose:-32602, write:-32602},
    browserChecks:{route:'/#materiale/C2-L008/C2', beforeGrant:403, afterGrant:200, idEqual:true,
      editionEqual:true, titleEqual:true, readerPassageEqual:true, passageIndex, readVersion:null, mutatingRequests:0},
    unchanged:{snapshot:true, databaseAfterMcp:true, databaseAfterReader:true},
    limits:['stdio client SDK on loopback fixture, no desktop/cloud MCP host or provider',
      'static export, no live publication, entitlement or revocation propagation',
      'browser session is independently authenticated and granted C2 in fixture',
      'passage compared with visible reader text, no reading or pedagogical timing claim']
  };
  await writeFile(path.resolve(process.argv[4]), JSON.stringify(receipt,null,2) + '\n');
  console.log('PASS: C2-L008, SDK / stdio / Chromium');
} finally {
  await client.close();
  await browser?.close();
  if (service?.exitCode === null) {
    const exit = once(service,'exit');
    service.kill();
    await exit;
  }
  await rm(scratch,{recursive:true,force:true});
}
