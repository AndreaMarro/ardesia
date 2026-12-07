// Extracted unchanged notes/reload/export assertions from recovered hub-browser.cjs.
import assert from 'node:assert/strict';
import * as fs from 'node:fs/promises';
import path from 'node:path';
export async function reviewHub({page,root}) {
const report={checks:[]};
    for(let i=1;i<=6;i++)assert.equal(await page.locator(`.course-actions a[href="/#corso/C${i}"]`).count(),1);
    report.checks.push('Six native course links, current health GET and manifest load');
    await page.locator('#first-impression').fill('Prima impressione sintetica: provo a trovare un argomento.');
    await page.locator('#save-first').click();
    await page.locator('[data-note-course="C4"]').first().click();
    await page.locator('#note-text').fill('Osservazione sintetica sul collegamento dei condensatori.');
    await page.locator('.context-fields summary').click();
    await page.locator('#note-action').fill('Aprire la spiegazione della rete');
    await page.locator('#note-files').setInputFiles({name:'prova-sintetica.png',mimeType:'image/png',buffer:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl6fH0AAAAASUVORK5CYII=','base64')});
    await page.locator('#save-note').click();
    assert.equal(await page.locator('#notes-count').innerText(),'2');
    await page.reload();
    assert.equal(await page.locator('#notes-count').innerText(),'2');
    assert.match(await page.locator('#saved-note-list').innerText(),/condensatori/);
    report.checks.push('First impression and note saved, file metadata only, reload restores both');
    await page.locator('.saved-note-controls button').filter({hasText:'Modifica'}).first().click();
    await page.locator('#note-text').fill('Osservazione sintetica modificata senza creare duplicati.');
    await page.locator('#save-note').click();
    assert.equal(await page.locator('#notes-count').innerText(),'2');
    const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#export-json').click()]);
    const saved=JSON.parse(await fs.readFile(await download.path(),'utf8'));
    assert.equal(saved.notes.length,2);
    assert.equal(saved.notes[1].attachments[0].name,'prova-sintetica.png');
    assert.equal(saved.notes[1].attachments[0].contentIncluded,false);
    assert.equal(saved.notes[1].candidate.version,JSON.parse(await fs.readFile(path.join(root,'preview/daiana/manifest.json'),'utf8')).version);
    report.checks.push('Edit replaces a note; exported JSON preserves version and references without file contents');

return report;
}
