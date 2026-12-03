import assert from 'node:assert/strict';

export async function confrontaScale(browser, host, get, post) {
  const ctx=await browser.newContext({viewport:{width:320,height:780},hasTouch:true});
  try {
    await post(ctx,'demo',{});
    const page=await ctx.newPage();
    // This stimulus belongs to the test protocol and has no ID in the product catalog.
    await page.goto(new URL('./scala-invertita.svg',import.meta.url).href);
    const segments=await page.locator('line[id]').evaluateAll(lines=>lines.map(line=>{
      const x0=Number(line.getAttribute('x1')), x1=Number(line.getAttribute('x2')), y=Number(line.getAttribute('y1'));
      return {duration:(x1-x0)/20,velocity:(y-95)/22};
    }));
    assert.deepEqual(segments,[{duration:3,velocity:2},{duration:8,velocity:-1}]);
    const displacement=segments.reduce((total,s)=>total+s.duration*s.velocity,0);
    const distance=segments.reduce((total,s)=>total+s.duration*Math.abs(s.velocity),0);
    assert.deepEqual([displacement,distance],[-2,14]);
    const ordinary=[];
    async function exercise(id,response,readFigure) {
      const course=id.slice(0,2);
      const opened=await post(ctx,'runs',{course,item:id,mode:'practice',requestId:'f3-controprova-'+id});
      const route='run/'+opened.id;
      const before=await get(ctx,route);
      assert.ok(!('key' in before.items[0]) && !('solution' in before.items[0]));
      await page.goto(host+'/#prova/'+opened.id);
      const input=page.locator('#response [name=value]').first();await input.waitFor();
      const representation=readFigure?await readFigure(page):undefined;
      if(await input.getAttribute('type')==='radio'){
        await page.getByRole('radio',{name:response}).check();
      }else await input.fill(response);
      await page.getByRole('button',{name:'Verifica risposta',exact:true}).click();
      await page.locator('.feedback').waitFor();
      const item=(await get(ctx,route)).items[0];
      assert.equal(item.id,id);assert.ok(item.correct && !item.aided && item.hints===0);
      ordinary.push({id,revision:item.version,correct:item.correct,hints:item.hints,aided:item.aided,representation});
    }
    await exercise('C1-Q023','Procede verso x minori e rallenta');
    const sample=await get(ctx,'item/C5-E001');
    await page.goto(host+'/#materiale/C5-E001/C5');
    await page.locator('.reader img[src$="/C5-orologio.svg"]').first().waitFor();
    await exercise('C5-Q002','0.15',async page=>{
      const img=page.locator('.question-shell img[src$="/C5-sei-massimi.svg"]').first();
      await img.waitFor();
      return img.evaluate(async el=>{
        const xml=await (await fetch(el.currentSrc)).text();
        const doc=new DOMParser().parseFromString(xml,'image/svg+xml');
        const maxima=Array.from(doc.querySelectorAll('svg > circle'),p=>Number(p.getAttribute('cx')));
        const times=Array.from(doc.querySelectorAll('text'),p=>p.textContent).filter(t=>/^0,\d{2}$/.test(t)).map(t=>Number(t.replace(',','.')));
        return {source:new URL(el.currentSrc).pathname,alt:el.alt,maxima,times};
      });
    });
    const trace=ordinary[1].representation;
    assert.equal(trace.maxima.length,6);assert.deepEqual(trace.times,[0.1,0.25,0.4,0.55,0.7,0.85]);
    const intervals=trace.maxima.slice(1).map((x,i)=>x-trace.maxima[i]);
    assert.ok(Math.max(...intervals)-Math.min(...intervals)<0.02);
    const period=(trace.times.at(-1)-trace.times[0])/(trace.maxima.length-1);
    assert.equal(period,0.15);
    return {stimoloC1:'scala-invertita.svg, figura del protocollo in un file locale',segments,displacement,distance,
      interpretation:'Con le etichette prescelte il risultato vale −2 m, anche se la parte positiva è disegnata in basso. Solo invertire la convenzione fisica cambia il segno.',
      ordinary,exampleC5:{id:sample.id,revision:sample.version},periodSeconds:period,frequencyHz:1/period,
      frequencyEvidence:'Ricavata dalla procedura del protocollo. Il campo valutato di Q002 chiede il solo periodo.'};
  }finally{await ctx.close();}
}
