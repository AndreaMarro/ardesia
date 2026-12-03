import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import fs from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';

const [app, prima, dopo, ricevuta] = process.argv.slice(2);
assert.ok(app && prima && dopo && ricevuta, 'Indicare cartella app, tavole prima/dopo e ricevuta.');
const require = createRequire(path.join(path.resolve(app), 'package.json'));
const { chromium } = require('playwright');
const { PNG } = require('pngjs');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const names = (await fs.readdir(prima)).sort();
assert.deepEqual((await fs.readdir(dopo)).sort(), names);
const browser = await chromium.launch();
const result = { utc: new Date().toISOString(), motore: `Chromium ${browser.version()}`, file: [], confrontiPixel: [], metodo: 'Medesimo motore e pixel ratio 1. Due larghezze per ciascuna figura. Confronto di tutti i canali RGBA dei PNG decodificati.' };
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 }, deviceScaleFactor: 1 });
  await page.setContent('<style>html,body{margin:0;background:#fff}img{display:block;height:auto}</style><img id="figura" alt="Figura di prova">');
  const image = page.locator('#figura');
  async function render(svg, width) {
    await image.evaluate(async (im, args) => {
      im.style.width = `${args.width}px`;
      im.src = `data:image/svg+xml;base64,${args.svg}`;
      await im.decode();
    }, { svg: svg.toString('base64'), width });
    return PNG.sync.read(await image.screenshot());
  }
  for (const name of names) {
    const old = await fs.readFile(path.join(prima, name));
    const current = await fs.readFile(path.join(dopo, name));
    const graph = /^(figura|passo|margine)-(800|900)-(misura|previsione)\.svg$/.test(name);
    const license = name.endsWith('-OFL.txt');
    const trimEnd = text => text.replace(/[ \t]+(?=\r?$)/gm, '');
    const expected = graph || license ? Buffer.from(trimEnd(old.toString('utf8')), 'utf8') : old;
    assert.ok(expected.equals(current), name);
    if (license) assert.match(current.toString('utf8'), /SIL OPEN FONT LICENSE/);
    result.file.push({ name, sha256Prima: sha(old), sha256Dopo: sha(current), byteRimossi: old.length-current.length, verifica: graph || license ? 'Solo spazi e tab a fine riga' : 'Identità byte per byte' });
    if (!graph) continue;
    for (const width of [266, 600]) {
      const a = await render(old, width);
      const b = await render(current, width);
      assert.deepEqual([a.width, a.height], [b.width, b.height]);
      let changed = 0;
      for (let k=0; k<a.data.length; k+=4) if (!a.data.subarray(k,k+4).equals(b.data.subarray(k,k+4))) changed++;
      result.confrontiPixel.push({ name, width: a.width, height: a.height, pixel: a.width*a.height, pixelDiversi: changed, primaRGBA: sha(a.data), dopoRGBA: sha(b.data) });
      assert.equal(changed, 0, name);
    }
  }
} finally { await browser.close(); }
assert.equal(result.confrontiPixel.length,24);
await fs.writeFile(ricevuta, JSON.stringify(result,null,2)+'\n');
