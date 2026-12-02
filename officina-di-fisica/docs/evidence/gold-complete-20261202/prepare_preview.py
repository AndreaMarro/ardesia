from pathlib import Path
HERE=Path(__file__).resolve().parent
src=(HERE/'comparison/original-figure-preview.mjs').read_text()
src=src.replace("const root='/workspace/scratch/4b0b9a73354c/ardesia-cric-commerce/officina-di-fisica';", "const root=path.resolve(out,'../.runtime-3c31/officina-di-fisica');")
src=src.replace("const proposal='/workspace/scratch/4b0b9a73354c/review/gold-proposal-reader-adjustment-20261202';", "const proposal=path.resolve(out,'../source-gold');\nconst candidate=JSON.parse(await fs.readFile(path.resolve(out,'../candidate-Q071.json'),'utf8'));\nconst candidateAssets=JSON.parse(await fs.readFile(path.resolve(out,'../candidate-assets.json'),'utf8'));")
src=src.replace("createRequire(path.join(root,'package.json'))('playwright')", "createRequire('/workspace/scratch/4b0b9a73354c/ardesia-cric/officina-di-fisica/package.json')('playwright')")
src=src.replace("node /workspace/scratch/4b0b9a73354c/review/gold-reader-preview-corrected-20261202/preview.mjs", "ASTRA_CHROME=/tmp/chromium node review/gold-complete-20261202/preview/preview.mjs")
src=src.replace("threshold:{minimumEffectiveFontCssPx:14,status:'local proposal criterion, not a WCAG certification'}", "threshold:{minimumEffectiveFontCssPx:14,status:'local proposal criterion, not a WCAG certification'},scope:'Full unversioned candidate in real author UI; not saved, adopted, scientifically approved or published; no inherited corpus CI'")
src=src.replace("const runtimeFiles=['static/js/editor.js','static/js/ui.js','static/js/lettura.js','static/style.css','server/editor.py','server/web.py','server/store.py','multidiscipline/frontend.py','multidiscipline/web.py','multidiscipline/static/discipline.css','content/C2.json'];", "const runtimeFiles=['app.py','static/js/editor.js','static/js/ui.js','static/js/lettura.js','static/js/app.js','static/js/account.js','static/style.css','static/index.html','server/editor.py','server/web.py','server/store.py','server/domain/authoring.py','server/application/publication.py','multidiscipline/frontend.py','multidiscipline/web.py','multidiscipline/resource_frontend.py','multidiscipline/static/discipline.css','content/C2.json'];")
src=src.replace(" assert.equal(report.head,'3c31fe930efe7ab6cc62a15d8894df9735bdc234');", " assert.equal(report.head,'3c31fe930efe7ab6cc62a15d8894df9735bdc234');\n report.nativeBaseline='3c31fe930efe7ab6cc62a15d8894df9735bdc234';\n const unchanged=spawnSync('git',['diff','--exit-code',report.nativeBaseline,'--',...runtimeFiles],{cwd:root,encoding:'utf8'});assert.equal(unchanged.status,0,unchanged.stdout);\n report.worktreeStatusAtStart=spawnSync('git',['status','--short'],{cwd:root,encoding:'utf8'}).stdout;\n report.note='Dedicated detached checkout of the exact canonical commit. Actual runtime file bytes and clean baseline diff are bound here; no prior CI is inherited.';")
src=src.replace("service=spawn('python3',['-uc',boot]", "service=spawn('python3',['-uc',boot]")
start=src.index(" const items=[")
end=src.index(" await page.getByRole('button',{name:'Anteprima',exact:true}).click();",start)
src=src[:start]+r''' // Schema preflight is the real canonical importer with commit:false.
 const preflightPackage={schema:'astra/1',records:[{...candidate,baseVersion:original.base}],assets:candidateAssets};
 const preflight=await context.request.post(base+'/api/author/import',{headers:{'X-Astra-Request':'1'},data:{package:preflightPackage,commit:false}});
 assert.equal(preflight.status(),200,await preflight.text());report.preflight=await preflight.json();
 report.requests.push({method:'POST',path:'/api/author/import',commit:false,transport:'Playwright APIRequestContext, actual HTTP'});
 assert.deepEqual(report.preflight,{errors:[],count:1,saved:false});
 report.previewBase=original.base;report.proposalAssignedVersion=null;
 const fill=async(key,value)=>{const field=page.locator('[data-key="'+key+'"]');await field.fill(value);await field.blur();};
 await fill('prompt',candidate.prompt);
 await fill('error.message',candidate.error.message);
 await fill('error.target',candidate.error.target);
 while(await page.locator('[data-path^="blocks."][data-op="remove"]').count())
   await page.locator('[data-path^="blocks."][data-op="remove"]').last().click();
 const items=[];report.uploads=[];
 for(let index=0;index<candidate.blocks.length;index++){
  const block=candidate.blocks[index];
  await page.locator('[data-type-for="blocks"]').selectOption(block.type);
  await page.locator('[data-add-block="blocks"]').click();
  if(block.type==='figure'){
   const asset=candidateAssets.find(a=>'/asset/'+a.id===block.src);assert.ok(asset);
   const response=page.waitForResponse(r=>r.url()===base+'/api/author/upload'&&r.request().method()==='POST');
   await page.locator('[data-upload="blocks.'+index+'"]').setInputFiles(path.join(proposal,asset.name));
   const uploaded=await response;assert.equal(uploaded.status(),200,await uploaded.text());const payload=await uploaded.json();
   await page.getByText('File collegato alla copia di lavoro.',{exact:true}).waitFor();
   const raw=await fs.readFile(path.join(proposal,asset.name));assert.equal(payload.src,block.src);
   const fetched=await context.request.get(base+payload.src);assert.equal(fetched.status(),200);assert.equal(hash(await fetched.body()),hash(raw));
   report.uploads.push({file:asset.name,src:payload.src,sha256:hash(raw),bytes:raw.length,caption:block.text});
   items.push({file:asset.name,src:payload.src,svg:raw.toString('utf8')});
  }
  await fill('blocks.'+index+'.text',block.text);
 }
 const workingCopy=await page.evaluate(()=>Object.entries(localStorage).filter(([key])=>key.startsWith('astra-autore|')&&key.includes('|C2-Q071|')).map(([key,value])=>JSON.parse(value)));
 assert.equal(workingCopy.length,1);const actual={...workingCopy[0].record};report.inheritedEditorialMetadata={version:actual.version,review:actual.review};delete actual.version;delete actual.review;
 assert.deepEqual(actual,candidate,'All student-facing fields and all candidate blocks must reach the native author working copy');
 report.workingCopySha256=hash(JSON.stringify(actual));report.blockCounts={total:candidate.blocks.length,formulas:candidate.blocks.filter(b=>b.type==='formula').length,figures:items.length};
 await fs.writeFile(path.join(out,'observed-working-copy.json'),JSON.stringify(actual,null,2)+'\n');
''' +src[end:]
src=src.replace(" assert.equal(await page.locator('#edit-preview .figure img').count(),2);", " assert.equal(await page.locator('#edit-preview .figure img').count(),2);\n assert.equal(await page.locator('#edit-preview .katex-error').count(),0);\n assert.equal(await page.locator('#edit-preview .lettura-contenuto .katex').count(),candidate.blocks.filter(b=>b.type==='formula').length);\n assert.equal(await page.locator('#edit-preview .lettura-strumenti').count(),0,'This author preview has no step selector; the student consumer of this new solution remains NOT_RUN');\n report.formulasRendered=await page.locator('#edit-preview .lettura-contenuto .katex').count();\n report.plainText=await page.locator('#edit-preview').innerText();")
src=src.replace("  report.measurements.push(entry);", "  entry.formulaBoxes=await page.locator('#edit-preview .lettura-contenuto .math').evaluateAll(nodes=>nodes.map(el=>({width:el.getBoundingClientRect().width,scrollWidth:el.scrollWidth,clientWidth:el.clientWidth,overflow:el.scrollWidth-el.clientWidth})));\n  assert.ok(entry.page.overflow<=1,'No horizontal overflow of full page');assert.ok(entry.preview.overflow<=1,'No horizontal overflow of full preview');\n  assert.equal(entry.formulaBoxes.length,candidate.blocks.filter(b=>b.type==='formula').length,'All candidate formulas must have measured native math boxes');\n  assert.ok(entry.formulaBoxes.every(f=>f.overflow<=1),'Every displayed formula fits without horizontal scrolling');\n  report.measurements.push(entry);")
src=src.replace(" const current=await api(context,base,'/api/author/item/C2-Q071');", " await page.locator('[data-close-preview]').click();\n assert.equal(await page.locator('#edit-preview').isVisible(),false);\n assert.equal(await page.locator('[data-key=\"prompt\"]').inputValue(),candidate.prompt);\n assert.equal(await page.locator('[data-key=\"blocks.'+(candidate.blocks.length-1)+'.text\"]').inputValue(),candidate.blocks.at(-1).text);\n assert.equal(await page.locator('#show-preview').evaluate(el=>el===document.activeElement),true);\n await page.getByRole('button',{name:'Anteprima',exact:true}).click();\n assert.equal(await page.locator('#edit-preview .lettura-contenuto .katex').count(),candidate.blocks.filter(b=>b.type==='formula').length);\n report.returnToWorkingCopy=true;\n const current=await api(context,base,'/api/author/item/C2-Q071');")
src=src.replace("/^(\\/api\\/author\\/)(save|publish|import|restore|withdraw)$/", "/^(\\/api\\/author\\/)(save|publish|restore|withdraw)$/")
src=src.replace("/^\\/api\\/author\\/(save|publish|import|restore|withdraw)$/", "/^\\/api\\/author\\/(save|publish|restore|withdraw)$/")
src=src.replace("report.requests.push({method:r.method(),path:u.pathname});", "report.requests.push({method:r.method(),path:u.pathname,...(u.pathname==='/api/author/import'?{commit:r.postDataJSON()?.commit}: {})});")
src=src.replace(" report.fingerprintsAfter=await fingerprints();", " assert.ok(!report.requests.some(r=>r.path==='/api/author/import'&&r.commit!==false));\n assert.equal(report.requests.filter(r=>r.path==='/api/author/import').length,1);\n report.fingerprintsAfter=await fingerprints();")
(HERE/'preview/preview.mjs').write_text(src)
print('Full-candidate preview driver prepared')
