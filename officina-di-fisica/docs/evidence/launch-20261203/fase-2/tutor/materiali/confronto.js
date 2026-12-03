'use strict';
const viste = {
  campo: {
    nome: 'Campo', metodo:'Confronta · Rappresenta · Interpreta · Controlla', laboratorio:'Banco di galleggiamento', azione:'Sposta il livello relativo del blocco cambiando la sua densità.', parola:'DAL FENOMENO AL BILANCIO', spiegazione:'Segui il livello dell’acqua', domanda:'Indica prima la parte del blocco che sposta acqua.', consegna:'Consegna il caso misurato', istruzione:'Il caso conserva i dati scelti per la misura. Indica al compagno quale confronto deve fare.', corso:'Un banco per studiare i fluidi', offerta:'Con il tutor confronti previsioni, misure e calcoli su galleggiamento e portata. Tra gli incontri riapri il materiale C2 concordato.', foglio:'Tavola di misura', invito:'Segna il livello nelle due prove', compito:'Cerchia la parte che sposta acqua, indica quale volume cresce e spiega quale volume si ricava per differenza.'
  },
  passo: {
    nome:'Passo', metodo:'Comprendere · Ragionare · Imparare · Consolidare', laboratorio:'1. Osserva il blocco', azione:'Scegli una densità e individua la linea dell’acqua.', parola:'CONTROLLO DEL RAGIONAMENTO', spiegazione:'2. Prevedi prima del calcolo', domanda:'Cresce il volume immerso o quello emerso? Scrivi il motivo prima di aprire il controllo.', consegna:'3. Affida il controllo successivo', istruzione:'Indica il primo passaggio che la persona dovrà rifare da sola sul caso scelto.', corso:'Dalla previsione alla prova', offerta:'In ogni incontro C2 provi un problema, controlli con il tutor il passaggio difficile e riprendi un esempio con un dato cambiato.', foglio:'Previsione · confronto · controllo', invito:'1. Prevedi. 2. Confronta. 3. Controlla.', compito:'Prima della tabella, scrivi quale volume cresce. Ricostruisci quello immerso dal rapporto delle densità e ricava per differenza quello emerso.'
  },
  margine: {
    nome:'Margine', metodo:'Capire · Rifare · Interpretare · Correggere', laboratorio:'La figura accanto al calcolo', azione:'Accosta il dato scelto alla tua riga di lavoro.', parola:'PAGINA DI LAVORO', spiegazione:'A quale volume appartiene il numero?', domanda:'Una persona ha consegnato il volume immerso come risultato emerso. Scrivi quale riga cambieresti.', consegna:'Lascia il passaggio nel quaderno', istruzione:'Aggiungi alla copia soltanto la riga che lo studente deve riprendere.', corso:'Quattro incontri, un quaderno sui fluidi', offerta:'Lavora sui passaggi di densità, equilibrio e portata. Il tutor commenta un errore concreto e indica un problema per il quaderno.', foglio:'Appunti a margine', invito:'Correggi una riga di calcolo', compito:'Sulla prima riga indica il volume cui si riferisce il rapporto tra densità. Sulla seconda scrivi l’operazione che ricava il volume richiesto.'
  }
};
const $ = id => document.getElementById(id);
const query = new URLSearchParams(location.search);
const modo = Object.hasOwn(viste,query.get('modo')) ? query.get('modo') : 'campo';
const tipiFigura = {
  campo:['figura','Blocco a sezione costante. Le parti sono in scala. Acqua a 1000 kg/m³.','Il tratteggio individua la parte immersa nel blocco, la linea il livello dell’acqua.'],
  passo:['passo','Ciascuna delle dieci celle vale 45 cm³. Le celle con tratteggio sono immerse. Acqua a 1000 kg/m³.','Dieci celle uguali rappresentano il volume totale, il tratteggio distingue quelle immerse.'],
  margine:['margine','La barra misura 450 cm³. Il tratteggio indica il volume immerso, la parte chiara quello emerso. Acqua a 1000 kg/m³.','La barra parte da zero, termina a 450 cm³ e distingue la parte immersa con un tratteggio.']
};
const [prefissoFigura,didascalia,descrizione]=tipiFigura[modo];
$('didascalia').textContent=didascalia;
for(const [i,im] of [...document.querySelectorAll('.print-figures img')].entries()) { im.src=`tavole/${prefissoFigura}-${i?900:800}-previsione.svg`;im.alt=`${descrizione} Densità ${i?900:800} kg/m³.`; }
const v = viste[modo]; const studente = query.get('vista')==='studente';
const valori = new Map(misureC2.map(m=>[m.density,[m.immersed_cm3,m.emerged_cm3]]));
for(const r of misureC2){
  const row = $('tabella-stampa').insertRow();
  for(const text of [`${r.density} kg/m³`,`${r.immersed_cm3} cm³`,`${r.emerged_cm3} cm³`]) row.insertCell().textContent=text;
}
let density = query.get('rho')==='900'?900:800;
let sourceBlob;
document.body.dataset.modo=modo;
for(const link of document.querySelectorAll('.selector a')) if(link.search.includes(modo)) link.setAttribute('aria-current','page');
for(const [id,key] of Object.entries({direzione:'nome',metodo:'metodo',laboratorio:'laboratorio',azione:'azione',parola:'parola',spiegazione:'spiegazione',domanda:'domanda','titolo-consegna':'consegna',istruzione:'istruzione','titolo-corso':'corso','testo-corso':'offerta','foglio-direzione':'foglio','foglio-invito':'invito','foglio-task':'compito'})) $(id).textContent=v[key];
if(studente){ document.querySelector('.teacher').remove();document.querySelector('.student').hidden=false; }
function draw(){
  const shown=!$('bilancio').hidden;
  const [under,above]=valori.get(density);
  document.querySelector(`input[value="${density}"]`).checked=true;
  $('figura').src=`tavole/${prefissoFigura}-${density}-${shown?'misura':'previsione'}.svg`;
  $('figura').alt=shown?`Blocco con ${under} cm³ immersi sotto la superficie e ${above} cm³ emersi sopra.`:`Blocco di 450 cm³ e ${density} kg/m³. ${descrizione}`;
  $('formula1').textContent=`Volume immerso = (${density} ÷ 1000) × 450 = ${under} cm³`;
  $('formula2').textContent=`Volume emerso = 450 − ${under} = ${above} cm³`;
  $('distinzione').textContent=`Il valore ${under} cm³ risponde alla domanda sulla parte immersa. Il volume che si vede sopra l’acqua è ${above} cm³.`;
  if(studente) $('dati-studente').textContent=`C2-E007 v1 · 450 cm³ · blocco a ${density} kg/m³ · acqua a 1000 kg/m³.`;
  $('mostra').setAttribute('aria-expanded',String(shown));$('mostra').textContent=shown?'Nascondi il bilancio':'Mostra il bilancio';
  if(!studente) $('pronta').hidden=true;
}
for(const e of document.querySelectorAll('input[name=densita]')) e.addEventListener('change',()=>{density=Number(e.value);draw();});
$('mostra').addEventListener('click',()=>{$('bilancio').hidden=!$('bilancio').hidden;draw();});
if(!studente){
  $('condivisa').addEventListener('input',()=>{$('pronta').hidden=true;});
  $('prepara').addEventListener('click',()=>{
    const link=new URL(location.pathname,location.href);link.search=new URLSearchParams({modo,vista:'studente',rho:String(density)});link.hash='lettore';$('riferimento').href=link;
    if(sourceBlob) URL.revokeObjectURL(sourceBlob);
    const lines=['CRIC · copia di ricerca F2','C2-E007 v1 · SIM-C2-L004-03',`Blocco 450 cm³, densità ${density} kg/m³. Acqua 1000 kg/m³.`,'Confronta volume immerso e volume emerso. Spiega quale cresce e perché.',$('condivisa').value.trim()];
    sourceBlob=URL.createObjectURL(new Blob([lines.join('\n')+'\n'],{type:'text/plain;charset=utf-8'}));$('copia').href=sourceBlob;$('pronta').hidden=false;
  });
}else{
  $('ricevi').addEventListener('change',async()=>{const f=$('ricevi').files[0];if(!f)return;$('restituita').textContent=f.size<=8192?await f.text():'Copia troppo lunga per questa prova.';});
  $('stampa').addEventListener('click',()=>window.print());
}
draw();
