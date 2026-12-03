import assert from 'node:assert/strict';
import {execFileSync, spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
import fs from 'node:fs/promises';
import {createRequire} from 'node:module';
import os from 'node:os';
import path from 'node:path';

const [beforePackage, afterPackage, output, intermediatePackage, behaviorPackage] = process.argv.slice(2).map(p => path.resolve(p));
if (!beforePackage || !afterPackage || !output)
  throw new Error('Uso: node ripeti.mjs PACKAGE_BASE PACKAGE_FINALE DIRECTORY_NUOVA [PACKAGE_PRIMA_CORREZIONE] [PACKAGE_RIUSO]');
const {chromium} = createRequire(path.join(afterPackage, 'package.json'))('playwright');
const digest = value => createHash('sha256').update(value).digest('hex');
const viewport = {width: 1280, height: 1000};
const python = process.env.PYTHON || 'python3';
const fixtureId = 'TEST-C6-E007-REVIEW';
const report = {startedUtc:new Date().toISOString(), viewport, deviceScaleFactor:1,
  python:execFileSync(python,['--version'],{encoding:'utf8'}).trim(),
  method:'Two isolated local servers. Extra cross-course example exists only as a database test fixture and is validated by the real editor. Each browser context uses its own ordinary guest or demo session.',
  builds:[]};
const boot = `
from http.server import ThreadingHTTPServer
from server import store, editor
from multidiscipline.web import Handler
original = store.catalog_seed
def with_cross_course_fixture():
    extra = None
    for r in original():
        if r['id'] == 'C2-E007':
            extra = dict(r, id='${fixtureId}', course='C6', title='Controprova sintetica di riuso', order=9999)
        yield r
    assert extra is not None
    yield extra
store.catalog_seed = with_cross_course_fixture
store.initialize()
with store.connect(readonly=True) as db:
    graph = {r['id']: r for r in store.published(db)}
    example = graph['${fixtureId}']
    assert example['skill'] == 'C2-L004' and example['course'] == 'C6'
    editor.validate(db, example, graph)
s = ThreadingHTTPServer(('127.0.0.1',0),Handler)
print(s.server_port,flush=True)
s.serve_forever()`;

const ledger = `
from server import store
import json
with store.connect(readonly=True) as db:
    print(json.dumps({table: db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
                      for table in ('reads','attempts','runs','lab_events','heads','versions')}))`;
const hooks = `
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from multidiscipline import frontend as f
js = Path('static/js/app.js').read_text()
results = []
for idx,(anchor,_) in enumerate(f._READER_LABS,1):
    assert js.count(anchor)==1
    with TemporaryDirectory() as d:
        save_static = f._STATIC
        f._STATIC = Path(d)
        name = f._STATIC / 'js/app.js'
        name.parent.mkdir()
        try:
            for name_of_change,altered in [('assente',js.replace(anchor,'')),('duplicata',js + anchor)]:
                name.write_text(altered)
                for entry,changes in [('/',f._APP),('/index.html',f._PHYSICS_HOST)]:
                    try:
                        f._apply_hooks('js/app.js',changes)
                    except ValueError as exc:
                        assert 'needs review' in str(exc)
                        results.append({'ancora':idx,'tipo':name_of_change,'ingresso':entry,'rifiutata':True})
                    else:
                        raise AssertionError('La composizione accetta una sola occorrenza per ogni ancora')
        finally:
            f._STATIC = save_static
print(json.dumps(results))`;
await fs.mkdir(output,{recursive:true});
const browser = await chromium.launch({...(process.env.ASTRA_CHROME ? {executablePath:process.env.ASTRA_CHROME}:{}),
  args:['--enable-unsafe-swiftshader']});
report.browser = browser.version();

async function exercise(pkg, label) {
  const isBefore = label === 'prima';
  const isIntermediate = label === 'intermedia';
  const started = Date.now();
  const archive = await fs.mkdtemp(path.join(os.tmpdir(),'cric-review-reader-'));
  const env = {PATH:process.env.PATH,ASTRA_DATA:archive,ASTRA_HOSTED:'0',PYTHONDONTWRITEBYTECODE:'1'};
  const server = spawn(python,['-u','-c',boot],{cwd:pkg,env,stdio:['ignore','pipe','pipe']});
  let stderr = '';
  server.stderr.on('data',b => stderr = (stderr+b).slice(-2000));
  const closed = once(server,'exit');
  const context = await browser.newContext({viewport,deviceScaleFactor:1,locale:'it-IT',reducedMotion:'reduce'});
  const guest = await browser.newContext({viewport,deviceScaleFactor:1,locale:'it-IT',reducedMotion:'reduce'});
  const localDigest = async file => digest(await fs.readFile(path.join(pkg,file)));
  const info = {label,checkout:execFileSync('git',['rev-parse','HEAD'],{cwd:pkg,encoding:'utf8'}).trim(),
    sourceBefore:await localDigest('static/js/app.js'),composerBefore:await localDigest('multidiscipline/frontend.py'),
    moduleResponseHashes:{}, guest:{}, readerChecks:[], pageErrors:[]};
  const clean = () => execFileSync('git',['status','--porcelain','--untracked-files=no'],{cwd:pkg,encoding:'utf8'}).trim()==='';
  assert.ok(clean(),'Il checkout deve avere i file tracciati puliti prima della prova');
  report.builds.push(info);
  try {
    const portText = await Promise.race([once(server.stdout,'data').then(([value]) => value.toString().trim()),
      closed.then(([code]) => {throw Error('Server terminato, codice '+code+' '+stderr);})]);
    assert.match(portText,/^\d+$/);
    const base = 'http://127.0.0.1:'+portText;
    for (const [id,expected] of [['C2-E001',200],['C2-E007',403],['SIM-C2-L001-01',200],['SIM-C2-L004-03',403]]) {
      const response = await guest.request.get(base+'/api/item/'+id);
      info.guest[id] = response.status();
      assert.equal(response.status(),expected);
    }
    const auth = await context.request.post(base+'/api/demo',{data:{},headers:{'X-Astra-Request':'1'}});
    assert.equal(auth.status(),200);
    info.stateBefore = JSON.parse(execFileSync(python,['-c',ledger],{cwd:pkg,env,encoding:'utf8'}));
    for (const module of ['/js/app.js','/multidiscipline/js/app.js']) {
      const response = await context.request.get(base+module);
      assert.equal(response.status(),200);
      info.moduleResponseHashes[module] = digest(await response.body());
    }
    const course = await (await context.request.get(base+'/api/course/C6')).json();
    const index = await (await context.request.get(base+'/api/simulazioni/C6')).json();
    const outlines = Object.fromEntries(index.lessons.map(r => [r.id, r.experiments.length]));
    const lessonRecords = course.items.filter(r => r.kind==='lesson');
    let pairs = 0;
    for (const lesson of lessonRecords) {
      const record = await (await context.request.get(base+'/api/item/'+lesson.id)).json();
      const projected = course.items.filter(item => item.kind==='experiment' && item.skill===lesson.id).length;
      assert.equal(record.experiments.length,projected,lesson.id);
      assert.equal(projected,outlines[lesson.id]||0,lesson.id);
      pairs += projected;
    }
    info.lessonCatalogue = {lessons:lessonRecords.length,experiments:pairs,
      sameCountsInItemCourseAndSimulationIndex:true};
    const extra = course.items.find(item => item.id===fixtureId);
    const related = course.items.filter(item => item.kind==='experiment' && item.skill===extra.skill);
    info.crossCourse = {id:extra.id,course:extra.course,skill:extra.skill,editorValidated:true,
      experimentsBySkill:related.map(item=>item.id), countWithRecordCourseFilter:related.filter(item=>item.course===extra.course).length};
    assert.equal(related.length,3);
    assert.equal(info.crossCourse.countWithRecordCourseFilter,0);
    for (const entry of ['/','/index.html']) {
      const page = await context.newPage();
      page.setDefaultTimeout(12000);
      page.on('pageerror',err => info.pageErrors.push(err.message));
      const progress = [];
      page.on('response',response => {
        const pathname = new URL(response.url()).pathname;
        if (pathname === '/api/item/SIM-C2-L004-03' || pathname.startsWith('/js/banchi/'))
          progress.push({path:pathname,status:response.status()});
      });
      for (const [id,courseId,lesson,poiseuille] of [
        ['C2-E007','C2','C2-L004',false],['C2-E007','C6','C2-L004',false],
        [fixtureId,'C6','C2-L004',false],['C2-E015','C6','C2-L008',true],['C2-L006','C6','C2-L006',false],
      ]) {
        await page.goto(base+entry+'#materiale/'+id+'/'+courseId);
        const reader = page.locator('article.reader');
        await reader.locator('.meta').filter({hasText:id}).waitFor();
        await page.locator('main:not([aria-busy="true"])').waitFor();
        const target = '#laboratori/'+courseId+'/'+lesson;
        const lab = reader.locator('a[href="#lab/LAB-C2/'+courseId+'"]');
        const sims = reader.locator('a[href="'+target+'"]');
        const result = {entry,id,course:courseId,title:await reader.locator('h1').innerText(),
          poiseuille:await lab.count(),simulations:await sims.count(),simulationDestination:await sims.count() ? target:null};
        info.readerChecks.push(result);
        assert.equal(result.poiseuille,isBefore ? Number(id!==fixtureId) : Number(poiseuille),entry+' '+id);
        assert.equal(result.simulations,id===lesson ? 1 : Number(!isBefore && !(isIntermediate && id===fixtureId)),entry+' '+id);
        if ((isBefore || label==='dopo') && id==='C2-E007' && courseId==='C2' && entry==='/') {
          await reader.locator('figure img').first().waitFor();
          await page.evaluate(async () => {
            await Promise.all([...document.images].filter(el=>el.getClientRects().length).map(el=>el.decode()));
            await document.fonts.ready;
            await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
          });
          const height = await page.evaluate(()=>document.scrollingElement.scrollHeight);
          await page.screenshot({path:path.join(output,label+'-E007.png'),fullPage:true,animations:'disabled'});
          const bytes = await fs.readFile(path.join(output,label+'-E007.png'));
          assert.equal(bytes.readUInt32BE(16),viewport.width);
          assert.equal(bytes.readUInt32BE(20),height);
          assert.equal(await page.evaluate(()=>document.scrollingElement.scrollHeight),height);
          info.screenshot = {file:label+'-E007.png',sha256:digest(bytes),width:viewport.width,height,
            capture:'full page at fixed viewport',urlPath:'/#materiale/C2-E007/C2'};
        }
        if (!isBefore && !isIntermediate && id===fixtureId) {
          const begin=Date.now();
          await sims.click();
          const targetBench=page.locator('a[href^="#banco/SIM-C2-L004-03/"]');
          await targetBench.click();
          try {
            await page.getByRole('heading',{name:'Condizioni di galleggiamento e immersione',exact:true}).waitFor();
          } catch (error) {
            result.diagnostic={route:new URL(page.url()).hash.split('?')[0],responses:progress.slice(-15),
              headings:await page.locator('main h1, main h2').allTextContents()};
            throw error;
          }
          result.openedSimulation='SIM-C2-L004-03';
          result.elapsedToBenchMs=Date.now()-begin;
        }
      }
      await page.close();
    }
    const guestPage = await guest.newPage();
    await guestPage.goto(base+'/#materiale/C2-E001/C2');
    const freeReader=guestPage.locator('.reader');
    await freeReader.locator('.meta').filter({hasText:'C2-E001'}).waitFor();
    info.guest.freeExampleSuggestsOwnLesson = !!await freeReader.locator('a[href="#laboratori/C2/C2-L001"]').count();
    assert.equal(info.guest.freeExampleSuggestsOwnLesson,!isBefore);
    info.stateAfter = JSON.parse(execFileSync(python,['-c',ledger],{cwd:pkg,env,encoding:'utf8'}));
    assert.deepEqual(info.stateAfter,info.stateBefore,'La navigazione ha scritto nel quaderno o nelle edizioni');
    info.sourceAfter = await localDigest('static/js/app.js');
    info.composerAfter = await localDigest('multidiscipline/frontend.py');
    assert.equal(info.sourceBefore,info.sourceAfter);
    assert.equal(info.composerBefore,info.composerAfter);
    info.trackedCleanBeforeAndAfter=clean();
    assert.ok(info.trackedCleanBeforeAndAfter);
    if (label==='dopo') info.hookChecks=JSON.parse(execFileSync(python,['-c',hooks],{cwd:pkg,env,encoding:'utf8'}));
    assert.deepEqual(info.pageErrors,[]);
    info.durationMs=Date.now()-started;
  } finally {
    await Promise.all([context.close(),guest.close()]);
    if (server.exitCode===null && server.signalCode===null) server.kill();
    await closed;
    await fs.rm(archive,{recursive:true,force:true});
  }
}
try {
  await exercise(beforePackage,'prima');
  if (intermediatePackage) await exercise(intermediatePackage,'intermedia');
  if (behaviorPackage) await exercise(behaviorPackage,'riuso');
  await exercise(afterPackage,'dopo');
  const first=report.builds[0],last=report.builds.at(-1);
  assert.equal(first.sourceBefore,last.sourceBefore,'Il sorgente scientifico deve coincidere con il canone di partenza');
  report.signedSourceMatchesBase=true;
  if (behaviorPackage) {
    const evaluated=report.builds.find(x=>x.label==='riuso');
    assert.deepEqual(evaluated.moduleResponseHashes,last.moduleResponseHashes,'I due moduli devono servire gli stessi byte verificati nella prima correzione di riuso');
    report.servedModulesMatchReviewedBehavior=true;
  }
  report.status='PASS';
} catch (error) {
  report.status='FAIL';
  report.failure=error.message;
  process.exitCode=1;
} finally {
  await browser.close();
  report.finishedUtc = new Date().toISOString();
  await fs.writeFile(path.join(output,'verifica.json'),JSON.stringify(report,null,2)+'\n');
  console.log(report.status, report.failure||'', report.builds.map(b=>b.label+': '+b.readerChecks.length).join(', '));
}
