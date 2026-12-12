import { useState } from 'react';
import './CRICPercorsoMobileEProssimaAzione.css';

const courses = [
  {id:'C1',name:'Strumenti e meccanica',topics:'Misure, grafici, forze ed energia'},
  {id:'C2',name:'Fluidi',topics:'Pressione, portata e viscosità'},
  {id:'C3',name:'Termodinamica',topics:'Calore, gas e primo principio'},
  {id:'C4',name:'Elettricità e magnetismo',topics:'Campi, tensioni e circuiti'},
  {id:'C5',name:'Onde, ottica e radiazioni',topics:'Onde, luce e radiazioni'},
  {id:'C6',name:'Ripasso complessivo',topics:'Problemi misti e controllo dei risultati'},
];

export const CRICPercorsoMobileEProssimaAzione = () => {
  const [view,setView] = useState<'home'|'courses'|'course'|'trial'|'contact'>('home');
  const [selected,setSelected] = useState(courses[1]);
  const [answer,setAnswer] = useState('');
  const [showSolution,setShowSolution] = useState(false);
  const [showHint,setShowHint] = useState(false);
  const price = selected.id === 'C6' ? 55 : 39;
  const meetings = selected.id === 'C6' ? 6 : 4;
  const message = `Ciao Andrea, mi interessa ${selected.id} — ${selected.name}: ${meetings} incontri da 90 minuti, ${price} €, materiali inclusi. Quali sono le prossime date?`;
  const go = (next:typeof view) => {setView(next);window.scrollTo({top:0,behavior:'instant'});};
  const openTrial = () => {setSelected(courses[1]);setAnswer('');setShowSolution(false);setShowHint(false);go('trial');};

  return <div className="cric-flow">
    <header className="cric-header">
      <button className="cric-brand" onClick={()=>go('home')} aria-label="CRIC, torna all'inizio"><img src="/assets/segno.svg" alt=""/><span>Cric <span className="brand-person">· Andrea Marro</span></span></button>
      <a href="https://cric.studio/#strumenti" target="_blank" rel="noreferrer">Materiali</a>
    </header>
    <main className="cric-main">
      {view !== 'home' && <button className="back-link" onClick={()=>go(view==='courses'?'home':view==='contact'?'course':'courses')}>← {view==='courses'?'Torna all’inizio':view==='contact'?'Torna al corso':'Tutti i microcorsi'}</button>}
      {view==='home' && <>
        <p className="eyebrow">Semestre filtro · Fisica</p>
        <h1>Fisica per<br/><em>Medicina.</em></h1>
        <div className="teacher"><img src="/assets/andrea-marro.webp" alt="Andrea Marro"/><p>Sei microcorsi online in diretta<br/>con <strong>Andrea Marro</strong></p></div>
        <p className="intro">Scegli l’argomento che vuoi riprendere. Lavoriamo sui passaggi degli esercizi, dal primo ragionamento al controllo del risultato.</p>
        <div className="prices"><div><strong>39 €</strong><span>ciascun corso C1–C5</span><small>4 incontri da 90 minuti</small></div><div><strong>55 €</strong><span>ripasso completo C6</span><small>6 incontri da 90 minuti</small></div></div>
        <p className="conditions">Materiali inclusi. Date da concordare con Andrea.</p>
        <button className="primary" onClick={()=>go('courses')}>Scegli il microcorso <span aria-hidden="true">→</span></button>
        <button className="secondary" onClick={openTrial}>Prova un esercizio di Fluidi</button>
        <p className="microcopy">La prova si apre qui, senza registrarti.</p>
        <section className="material-proof"><img src="/assets/copertina.webp" alt="Copertina del manuale CRIC Fisica per Medicina"/><div><p className="eyebrow">Dentro il corso</p><h2>Puoi vedere<br/>come si studia.</h2><p>Un esercizio spiegato, il diario degli errori e le pagine del manuale.</p><a href="https://cric.studio/#diario" target="_blank" rel="noreferrer">Sfoglia il diario originale ↗</a></div></section>
      </>}
      {view==='courses' && <>
        <p className="eyebrow">Programmi e prezzi</p><h1>Da dove<br/><em>ripartiamo?</em></h1>
        <p className="intro">Puoi seguire anche un solo microcorso. Scegli l’argomento per vedere durata, prezzo e prossimo passo.</p>
        <div className="course-list">{courses.map(course=><button key={course.id} className="course-row" onClick={()=>{setSelected(course);go('course');}}><span className="course-code">{course.id}</span><span className="course-name"><strong>{course.name}</strong><small>{course.topics}</small></span><span className="course-price">{course.id==='C6'?'55':'39'} €<span aria-hidden="true">→</span></span></button>)}</div>
        <p className="conditions">Online in diretta · materiali inclusi<br/>C1–C5: 4 × 90 minuti. C6: 6 × 90 minuti.</p>
      </>}
      {view==='course' && <>
        <p className="eyebrow">{selected.id} · Microcorso online</p><h1>{selected.name}</h1>
        <p className="intro">{selected.topics}. Lezioni in diretta con Andrea, esercizi spiegati e materiali per riprendere i passaggi.</p>
        <div className="single-price"><strong>{price} €</strong><p>{meetings} incontri da 90 minuti<br/>{meetings*1.5} ore · materiali inclusi</p></div>
        <p className="conditions">Le date delle lezioni si concordano con Andrea.</p>
        <button className="primary" onClick={()=>go('contact')}>Chiedi le prossime date <span aria-hidden="true">→</span></button>
        <p className="microcopy">Nessun pagamento in questo passaggio.</p>
        {selected.id==='C2'?<button className="secondary" onClick={openTrial}>Prima voglio provare un esercizio</button>:<a className="secondary" href={`https://cric.studio/#prova-${selected.id.toLowerCase()}`} target="_blank" rel="noreferrer">Prova l’esercizio di {selected.id} ↗</a>}
        <section className="included"><h2>Tra una lezione e l’altra</h2><p>Ritrovi le spiegazioni e puoi tornare sui passaggi che hanno richiesto aiuto.</p><a href="https://cric.studio/#diario" target="_blank" rel="noreferrer">Guarda il diario dimostrativo ↗</a><a href="https://cric.studio/#strumenti" target="_blank" rel="noreferrer">Esplora quiz, laboratori e libro ↗</a></section>
      </>}
      {view==='trial' && <>
        <p className="eyebrow">Una prova da C2 · Fluidi</p><h1>Venti centimetri<br/><em>sott’acqua.</em></h1>
        <p className="intro">Due sonde sono nello stesso recipiente d’acqua in quiete. B è 20 cm più in basso di A. Quale misura la pressione maggiore? Di quanto?</p>
        <p className="data-line">ρ = 1 000 kg/m³ · g ≈ 10 m/s²</p>
        <fieldset className="answers"><legend>Scegli il ragionamento che ti convince.</legend>{[['2000','B misura 2 000 Pa in più'],['200','B misura 200 Pa in più'],['same','Misurano la stessa pressione']].map(([value,label])=><label key={value}><input type="radio" name="pressure" value={value} checked={answer===value} onChange={()=>{setAnswer(value);setShowSolution(false)}}/><span>{label}</span></label>)}</fieldset>
        <button className="plain-button" onClick={()=>setShowHint(!showHint)} aria-expanded={showHint}>{showHint?'Nascondi l’indizio':'Mi serve un indizio'}</button>
        {showHint&&<p className="hint">Conta il dislivello verticale. Prima di usare Δp = ρgΔh, esprimi 20 cm in metri.</p>}
        <button className="primary" onClick={()=>setShowSolution(true)}>Confronta i passaggi <span aria-hidden="true">↓</span></button>
        {showSolution&&<section className="solution" aria-live="polite"><h2>{answer==='2000'?'Il risultato coincide.':answer?'Rivediamo insieme il dislivello.':'Seguiamo il ragionamento.'}</h2><ol><li>L’acqua è in quiete e le sonde sono nello stesso liquido connesso: vale la legge di Stevino.</li><li>20 cm = 0,20 m. Il dislivello è positivo scendendo.</li><li>Δp = 1 000 × 10 × 0,20 = <strong>2 000 Pa = 2 kPa</strong>.</li><li>B è più in basso: misura 2 kPa in più. La pressione sulla superficie contribuisce a entrambe le letture e si elimina nella differenza.</li></ol><p>Questo risultato da solo non dice se saprai risolvere un esercizio diverso. È un primo passaggio da confrontare.</p><a href="https://cric.studio/prove/c2/#tubi-c2" target="_blank" rel="noreferrer">Prova anche il confronto fra due tubi ↗</a></section>}
        <section className="next-course"><p><strong>C2 · Fluidi</strong><br/>39 € · 4 incontri da 90 minuti<br/>Online in diretta · materiali inclusi</p><button className="secondary" onClick={()=>go('contact')}>Chiedi ad Andrea le prossime date</button><a href="https://cric.studio/#diario" target="_blank" rel="noreferrer">Vedi come ritrovi un errore nel diario ↗</a></section>
      </>}
      {view==='contact' && <>
        <p className="eyebrow">Il prossimo passo</p><h1>Parliamo<br/><em>delle date.</em></h1>
        <p className="intro">Il messaggio contiene già il microcorso che hai scelto. Puoi modificarlo in WhatsApp prima di inviarlo.</p>
        <section className="message-preview" aria-label="Anteprima del messaggio"><p>{message}</p></section>
        <a className="primary" href={`https://wa.me/393461653930?text=${encodeURIComponent(message)}`} target="_blank" rel="noreferrer">Apri il messaggio su WhatsApp <span aria-hidden="true">↗</span></a>
        <p className="microcopy">L’apertura di WhatsApp non invia il messaggio.</p>
        <div className="included"><h2>Che cosa concordare</h2><p>Date degli incontri, disponibilità e argomenti da riprendere. Il prezzo indicato include i materiali del corso.</p><button className="plain-button" onClick={()=>go('courses')}>Voglio scegliere un altro microcorso</button></div>
      </>}
    </main>
    <footer className="cric-footer">Ardesia–CRIC · Andrea Marro<a href="https://cric.studio/" target="_blank" rel="noreferrer">Apri il sito completo ↗</a></footer>
  </div>;
};
