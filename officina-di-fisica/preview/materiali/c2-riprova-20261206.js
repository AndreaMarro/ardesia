'use strict';
const data = {"original": {"prompt": "Da un raccordo escono due rami. In ingresso transitano 36 mL/s, nel primo ramo si misurano 840 mL/min. Quanto scorre in mL/s nel secondo ramo, in stato stazionario?", "answer": 22}, "variants": [{"id": "CRIC-C2-QVAR-PILOT:1:ramo:4:8:ramo", "minutes": "ramo", "inlet": 12, "known": 240, "answer": 8}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:4:8:ingresso", "minutes": "ingresso", "inlet": 720, "known": 4, "answer": 8}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:5:9:ramo", "minutes": "ramo", "inlet": 14, "known": 300, "answer": 9}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:5:9:ingresso", "minutes": "ingresso", "inlet": 840, "known": 5, "answer": 9}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:6:10:ramo", "minutes": "ramo", "inlet": 16, "known": 360, "answer": 10}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:6:10:ingresso", "minutes": "ingresso", "inlet": 960, "known": 6, "answer": 10}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:4:10:ramo", "minutes": "ramo", "inlet": 14, "known": 240, "answer": 10}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:4:10:ingresso", "minutes": "ingresso", "inlet": 840, "known": 4, "answer": 10}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:7:11:ramo", "minutes": "ramo", "inlet": 18, "known": 420, "answer": 11}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:7:11:ingresso", "minutes": "ingresso", "inlet": 1080, "known": 7, "answer": 11}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:6:8:ramo", "minutes": "ramo", "inlet": 14, "known": 360, "answer": 8}, {"id": "CRIC-C2-QVAR-PILOT:1:ramo:6:8:ingresso", "minutes": "ingresso", "inlet": 840, "known": 6, "answer": 8}]};
const $=id=>document.getElementById(id);
const read = raw => {
 const s=raw.trim();
 return /^[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)$/.test(s)?Number(s.replace(',','.')):NaN;
};
const explain = {
 balance:"Il procedimento dichiarato è appropriato. Se il valore non torna, controlla il conto.",
 units:"Hai indicato una sottrazione fra numeri espressi su intervalli diversi. Porta entrambi a mL/s prima di sottrarre.",
 half:"Hai indicato una ripartizione uguale. La continuità impone la somma delle uscite, non che i due rami abbiano la stessa portata.",
 unknown:"Dal solo numero non posso dire quale passaggio hai usato. Confronta conversione e bilancio separatamente."
};
function say(id,t) { $(id).hidden=false; $(id).textContent=t; }
$('original').textContent=data.original.prompt;
let idx=0;
function draw() {
 const v=data.variants[idx], a=v.minutes==='ramo'?'min':'s', i=v.minutes==='ramo'?'s':'min';
 $('problem').textContent='Entrano '+v.inlet+' mL/'+i+'; nel ramo misurato escono '+v.known+' mL/'+a+'.';
 $('try').reset(); $('try-result').hidden=true; $('try-result').textContent='';
 $('try').querySelector('button').disabled=false; $('next').hidden=true;
 $('progress').textContent='Caso '+(idx+1)+' di '+data.variants.length;
}
$('origin').onsubmit=e=>{
 e.preventDefault();
 const n=read($('number').value);
 if(!Number.isFinite(n)) {say('origin-result','Inserisci un numero in mL/s; puoi usare la virgola.');return;}
 const how=new FormData(e.target).get('how');
 const amount = Math.abs(n-data.original.answer)<=.05+Number.EPSILON*22 ? 'Valore corretto.' : 'Valore da rivedere.';
 say('origin-result',amount+' '+explain[how]+' In 1 s nel ramo misurato passano 840 ÷ 60 = 14 mL; per il secondo restano 36 − 14 = 22 mL/s.');
 if($('transfer').hidden) draw();
 $('transfer').hidden=false;
};
$('try').onsubmit=e=>{
 e.preventDefault();
 const n=read($('retry').value); if(!Number.isFinite(n)){say('try-result','Inserisci un numero in mL/s.');return;}
 const v=data.variants[idx], goodNumber=n===v.answer, goodReason=$('method').value==='sum';
 const a=v.minutes==='ramo'?v.known/60:v.known, q=v.minutes==='ramo'?v.inlet:v.inlet/60;
 say('try-result',(goodNumber?'Valore corretto.':'Valore da rivedere.')+' '+(goodReason?'Controllo coerente.':'Il controllo scelto non giustifica il valore.')+' Dopo la conversione: '+q+' − '+a+' = '+v.answer+' mL/s.');
 $('next').hidden=false;
 e.target.querySelector('button').disabled=true;
};
$('next').onclick=()=>{idx=(idx+1)%data.variants.length;draw();$('transfer-title').focus();};
