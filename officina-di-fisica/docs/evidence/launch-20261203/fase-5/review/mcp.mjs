// Secondo host di controllo per verificare le identità dietro lo stesso raccordo editoriale.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import path from 'node:path';
import { banco, lab, prefix, read, settled, sha256 } from './comune.mjs';
const [project, destination, stage = 'head'] = process.argv.slice(2);
const l = await lab(project, destination);
l.report.fase = stage;
const require = createRequire(
  path.join(path.resolve(process.env.PACKAGE_PLAYWRIGHT || project), 'package.json'),
);
const { Client } = require('@modelcontextprotocol/sdk/client/index.js');
const { StdioClientTransport } = require('@modelcontextprotocol/sdk/client/stdio.js');
const mime = 'text/html;profile=mcp-app',
  uri = 'ui://cric/lettore-v1.html',
  handoff = l.base + '/#raccolte';
const note = 'Foglietto personale senape',
  title = 'Promemoria del tutore verde',
  instruction = 'Segna i centimetri cubi che restano sopra l’acqua.';
const library = path.join(l.folder, 'lezioni.json');
execFileSync(l.python, [
  '-c',
  'from server import store\nfrom server.editorial.service import editorial_library\nwith store.connect() as db: data=editorial_library(store.published(db),"C2")\n(store.DATA/"lezioni.json").write_text(store.encode(data),encoding="utf-8")',
], { cwd: l.app, env: l.env });
const clients = [];
async function openMcp(widget) {
  const c = new Client({ name: 'secondo-host-controllo', version: '1' }, {
    capabilities: widget ? { extensions: { 'io.modelcontextprotocol/ui': { mimeTypes: [mime] } } } : {},
  });
  clients.push(c);
  await c.connect(
    new StdioClientTransport({
      command: l.python,
      cwd: l.app,
      env: l.env,
      args: [
        '-m',
        'tools.assistente_editoriale',
        'mcp',
        '--library',
        library,
        '--course',
        'C2',
        '--allow',
        'search',
        '--allow',
        'read',
        '--reader-origin',
        l.base,
      ],
    }),
  );
  const tools = (await c.listTools()).tools;
  assert.deepEqual(tools.map((s) => s.name), ['search', 'read']);
  const search = await c.callTool({ name: 'search', arguments: { query: 'Archimede' } });
  const lesson = JSON.parse(search.content[0].text).find((x) => x.id === 'C2-L004');
  assert.ok(lesson);
  const result = await c.callTool({ name: 'read', arguments: { id: lesson.id } });
  assert.deepEqual(JSON.parse(result.content[0].text), result.structuredContent);
  assert.equal(result.structuredContent.version, lesson.version);
  assert.equal(result.structuredContent.reader.collectionsUrl, handoff);
  assert.equal(result.structuredContent.reader.source, 'Biblioteca esportata');
  const link = result.content[1].text.match(/^\[([^\]]+)\]\((http:\/\/[^)\s]+)\)$/u);
  assert.equal(link[2], handoff);
  let resource = null;
  if (widget) {
    assert.equal(tools[1]._meta.ui.resourceUri, uri);
    resource = (await c.readResource({ uri })).contents[0];
    assert.equal(resource.mimeType, mime);
    assert.deepEqual(resource._meta.ui.csp, { connectDomains: [], resourceDomains: [] });
  } else assert.equal(tools[1]._meta?.ui, undefined);
  return { result, resource, tools, search, linkText: link[1] };
}

// Host di prova separato dal server MCP e dal Core. Il frame usa il vero HTML letto sullo stdio.
const bridgeSource = String(function start() {
  const frame = document.querySelector('iframe');
  const direct = new URL(location.href).searchParams.get('apri') === 'si';
  const send = (message) => frame.contentWindow.postMessage({ jsonrpc: '2.0', ...message }, '*');
  window.addEventListener('message', async (event) => {
    if (event.source !== frame.contentWindow) return;
    const m = event.data;
    if (m.method === 'ui/initialize') {
      send({
        id: m.id,
        result: {
          protocolVersion: '2026-01-26',
          hostCapabilities: direct ? { openLinks: {} } : {},
          hostInfo: { name: 'controllo-locale', version: '1' },
        },
      });
    }
    if (m.method === 'ui/notifications/initialized') {
      send({ method: 'ui/notifications/tool-result', params: await (await fetch('/risultato')).json() });
    }
    if (m.method === 'ui/open-link' && direct && m.params.url === document.body.dataset.destinazione) {
      location.assign(m.params.url);
    }
  });
  frame.src = '/risorsa';
});
async function serve(widget, plain) {
  const server = createServer((req, res) => {
    const pathname = new URL(req.url, 'http://127.0.0.1').pathname;
    const routes = {
      '/testo': [
        'text/html',
        '<!doctype html><meta charset="utf-8"><a href="' + handoff + '">' + plain.linkText + '</a>',
      ],
      '/app': [
        'text/html',
        '<!doctype html><meta charset="utf-8"><body data-destinazione="' + handoff +
        '"><iframe title="Scheda" sandbox="allow-scripts"></iframe><script src="/ponte.js"></script>',
      ],
      '/risorsa': ['text/html', widget.resource.text],
      '/risultato': ['application/json', JSON.stringify(widget.result)],
      '/ponte.js': ['text/javascript', '(' + bridgeSource + ')()'],
    };
    const entry = routes[pathname];
    if (!entry) {
      res.writeHead(404);
      res.end();
      return;
    }
    res.setHeader('content-type', entry[0] + '; charset=utf-8');
    res.end(entry[1]);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return {
    origin: 'http://127.0.0.1:' + server.address().port,
    close: () =>
      new Promise((resolve) => {
        server.close(resolve);
        server.closeAllConnections();
      }),
  };
}
async function article(context, route, body, status = 200) {
  const result = await read(context, l.base, prefix + route, body);
  assert.equal(result.http, status, route + ' ' + JSON.stringify(result.body));
  return result.body;
}
async function explore(name, browser, site, samples) {
  const tutor = await l.actor(browser, 'tutor-mcp'),
    member = await l.actor(browser, 'destinatario-mcp'),
    other = await l.actor(browser, 'altro-con-c2'),
    without = await l.actor(browser, 'senza-corso', false);
  const spec = await article(tutor.context, '/spec/' + banco);
  const conditions = structuredClone(spec.initialCase);
  Object.assign(conditions, { parameters: { x: 900, volume: 450 }, view: 'diagram', time: 0 });
  const saved = await article(tutor.context, '/cases', {
    requestId: randomUUID(),
    title,
    note,
    case: conditions,
  });
  const collection = await article(tutor.context, '/collections', {
    requestId: randomUUID(),
    title,
    note,
    caseIds: [saved.id],
  });
  const delivered = await article(tutor.context, '/collections/' + collection.id + '/deliver', {
    requestId: randomUUID(),
    revision: collection.revision,
    recipient: member.email,
    instruction,
  });
  const needles = [
    note,
    title,
    instruction,
    saved.id,
    collection.id,
    delivered.id,
    tutor.email,
    member.email,
    other.email,
    without.email,
  ];
  for (const sample of samples) {
    for (const term of needles) assert.ok(!JSON.stringify(sample).includes(term), term);
  }
  const before = await Promise.all([tutor, member, other, without].map((p) => l.ledger(p)));
  const guest = await l.session(browser);
  const states = [['destinatario', member.context], ['altro-con-C2', other.context], [
    'senza-C2',
    without.context,
  ], ['anonimo', guest]];
  const cases = [];
  for (const [role, context] of states) {
    for (const mode of ['widget', 'testo']) {
      const page = await context.newPage();
      const calls = [];
      page.on('request', (req) => {
        if (req.url().startsWith(l.base)) calls.push([req.method(), new URL(req.url()).pathname]);
      });
      await page.goto(site.origin + (mode === 'widget' ? '/app?apri=si' : '/testo'));
      const click = mode === 'widget'
        ? page.frameLocator('iframe').getByRole('button', { name: samples[0].linkText })
        : page.getByRole('link', { name: samples[1].linkText });
      if (mode === 'widget') {
        await page.frameLocator('iframe').getByRole('heading', {
          name: samples[0].result.structuredContent.title,
        }).waitFor();
      }
      assert.deepEqual(calls, []);
      await click.click();
      await page.waitForURL(handoff);
      let response, readout = null;
      if (role === 'destinatario') {
        const link = page.getByRole('link', { name: instruction });
        await link.click();
        await page.getByRole('link', { name: 'Apri il caso 1' }).click();
        await page.locator('[data-readings]').waitFor();
        readout = (await page.locator('[data-readings]').innerText()).replace(/\s+/gu, ' ');
        assert.match(readout, /Volume immerso 405 cm³/);
        assert.match(readout, /Volume emerso 45 cm³/);
        assert.equal(Number(await page.locator('[data-controls] input[name=volume]').inputValue()), 450);
        assert.equal(Number(await page.locator('[data-controls] input[name=x]').inputValue()), 900);
        response = await article(context, '/deliveries/' + delivered.id);
        assert.equal(response.instruction, instruction);
      } else {
        if (role === 'anonimo') {
          await page.getByRole('link', { name: 'Accedi al tuo quaderno' }).waitFor();
        } else await page.getByText('Non hai ancora ricevuto una raccolta.').waitFor();
        const coreResponse = await read(context, l.base, prefix + '/deliveries/' + delivered.id);
        assert.equal(coreResponse.http, role === 'anonimo' ? 401 : 404);
        assert.equal(await page.getByRole('link', { name: instruction }).count(), 0);
      }
      await settled(page);
      const content = await page.locator('main').innerText();
      for (const personal of [title, note, tutor.email]) assert.ok(!content.includes(personal));
      const post = calls.filter(([method]) => !['GET', 'HEAD'].includes(method));
      assert.deepEqual(post, role === 'destinatario' ? [['POST', prefix + '/validate']] : []);
      cases.push({
        identita: role,
        modalita: mode,
        linkIdentico: true,
        contattiCorePrimaDelGesto: 0,
        successivaApertura: role === 'destinatario'
          ? '900 kg/m³, 450 cm³, 405 e 45 cm³'
          : role === 'anonimo'
          ? 'Accesso richiesto'
          : 'Elenco ricevuto vuoto',
        httpRicevuta: role === 'destinatario' ? 200 : role === 'anonimo' ? 401 : 404,
        postClient: post,
      });
      await page.close();
    }
  }
  const isolated = await guest.newPage();
  let requests = 0;
  isolated.on('request', (req) => {
    if (req.url().startsWith(l.base)) requests++;
  });
  await isolated.goto(site.origin + '/app?apri=no');
  const frame = isolated.frameLocator('iframe');
  await frame.getByRole('heading', { name: samples[0].result.structuredContent.title }).waitFor();
  assert.ok(await frame.getByRole('button').isDisabled());
  assert.ok((await frame.getByRole('status').innerText()).includes(handoff));
  assert.equal(requests, 0);
  const after = await Promise.all([tutor, member, other, without].map((p) => l.ledger(p)));
  assert.deepEqual(before, after);
  l.report.profili.push({
    motore: name,
    versione: browser.version(),
    casi: cases,
    hostSenzaOpenLinks: { bottoneDisattivo: true, indirizzoGenericoLeggibile: true, contattiCore: 0 },
    registriEAccessiInvariati: true,
    marcatoriPersonaliControllati: needles.length,
  });
}
let site;
try {
  const hash = sha256(await readFile(library));
  const widget = await openMcp(true), plain = await openMcp(false);
  assert.deepEqual(widget.result, plain.result);
  l.report.protocollo = {
    lezione: widget.result.structuredContent.id,
    edizione: widget.result.structuredContent.version,
    strumenti: ['search', 'read'],
    exportSHA256: hash,
    htmlWidgetSHA256: sha256(widget.resource.text),
    risorsa: uri,
    csp: widget.resource._meta.ui.csp,
    origine: 'Secondo host locale; SDK MCP stdio e risorsa HTML del prodotto',
    link: '/#raccolte',
  };
  site = await serve(widget, plain);
  for (const name of (process.env.F5_MOTORI?.split(',') || ['chromium', 'webkit'])) {
    const browser = await l.pw[name].launch();
    try {
      await explore(name, browser, site, [widget, plain]);
    } finally {
      await browser.close();
    }
  }
  await l.stop();
  await assert.rejects(fetch(handoff));
  const offline = await openMcp(false);
  assert.deepEqual(offline.result, plain.result);
  assert.equal(sha256(await readFile(library)), hash);
  l.report.coreSpento = {
    lezioneDaStdio: 'C2-L004',
    exportInvariato: true,
    quadernoRaggiungibile: false,
  };
  l.report.esito = 'PASS';
  console.log(stage, 'MCP', l.report.profili.map((x) => [x.motore, x.casi.length]));
} catch (error) {
  l.report.errore = error.message;
  throw error;
} finally {
  await Promise.all(clients.map((c) => c.close()));
  if (site) await site.close();
  await l.close('mcp-identita.json');
}
