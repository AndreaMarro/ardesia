import { mountBook, sample } from './giornale.js';
import { api, typeset, esc, main, state, refresh, link, date, runAction, startRun } from './ui.js';
import { login } from './account.js';
import { courseProfiles, diaryCourses, evidenceLabel, todaySuggestion } from './studente-model.js';
import { mountC2Help } from './c2-aiuti.js';
import { notebookPilots } from './notebook-pilots.js';
import { firstExample, isFirstExample } from './primo-passo.js';

const page = (body, cover = false) => '<div class="student-page ' + (cover ? 'student-cover' : 'student-working-page') + '">' + body + '</div>';
const stateTag = entry => { const s = evidenceLabel(entry); return `<span class="student-state" data-state="${s.key}">${s.label}</span>`; };
const diaryRoute = (course,n=1) => 'studio/diario/' + encodeURIComponent(course) + '/' + n + '/5';
const shortDate = seconds => new Intl.DateTimeFormat('it-IT', { day:'numeric', month:'long' }).format(seconds * 1000);

function fluidFigure() {
  return `<figure class="student-plate"><svg viewBox="0 0 450 250" role="img" aria-labelledby="flow-title flow-desc">
    <title id="flow-title">Una portata in ingresso e due in uscita</title>
    <desc id="flow-desc">Entrano 36 millilitri al secondo. Dal primo ramo escono 840 millilitri al minuto. La portata nel secondo ramo è da trovare. Frecce e larghezze sono schematiche.</desc>
    <defs><marker id="flow-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="none" stroke="#2448a1" stroke-width="1.5"/></marker></defs>
    <path d="M42 130H210L326 60M210 130L326 200" fill="none" stroke="#d8e2dd" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M62 130H170" fill="none" stroke="#2448a1" stroke-width="2.5" marker-end="url(#flow-arrow)"/>
    <path d="M247 108L299 76" fill="none" stroke="#2448a1" stroke-width="2.5" marker-end="url(#flow-arrow)"/>
    <path d="M247 153L299 185" fill="none" stroke="#2448a1" stroke-width="2.5" marker-end="url(#flow-arrow)"/>
    <g fill="#172b30" font-family="system-ui,sans-serif" font-size="17"><text x="45" y="91">36 mL/s</text><text x="259" y="34">840 mL/min</text><text x="305" y="237">Q₂ = ?</text></g>
    <circle cx="210" cy="130" r="5" fill="#2448a1"/>
  </svg><figcaption>Liquido incomprimibile, regime stazionario, senza perdite né accumulo. Schema qualitativo: lo spessore dei rami non rappresenta la portata.</figcaption></figure>`;
}

function methodSteps() {
  return `<ol class="student-method-steps"><li><h3>Capire da dove partire</h3><p>Riconosci il fenomeno, individua le grandezze e scegli una relazione.</p></li>
    <li><h3>Rifare con meno aiuti</h3><p>Segui una spiegazione completa, poi prova un problema diverso.</p></li>
    <li><h3>Ritornarci a distanza</h3><p>Il quaderno conserva tentativi e aiuti e propone quando riprendere.</p></li></ol>`;
}

function welcome(publicOnly = false) {
  main.innerHTML = page(`<section class="student-hero"><div><p class="student-kicker">Fisica per Medicina · con Andrea Marro</p>
    <h1>Fisica per Medicina.</h1><p class="student-lead">Dal libro alla prova. Segui una spiegazione, leggi la figura e risolvi un problema senza calcolatrice.</p>
    <div class="actions"><a href="/manuale.html" class="button solid">Apri il manuale</a>${link('Prova un primo passo', 'metodo')}</div>
    <p class="student-note">L’esempio iniziale si prova senza registrazione.</p><a href="#quaderno/esempio">Sfoglia il diario di esempio →</a></div><a class="student-book-cover" href="/manuale.html" aria-label="Sfoglia Fisica per Medicina"><img src="/manuale/copertina.webp" width="1024" height="1536" alt="Copertina Ardesia–CRIC blu e gialla"></a></section>
    <section class="student-divider"><p class="student-kicker">Il metodo</p><h2>Seguire una soluzione è l’inizio.</h2>${publicOnly ? '<p>Scegli il primo passo, confrontalo con la soluzione e verifica il risultato. Puoi ripetere l’esempio tutte le volte che vuoi.</p>' : methodSteps()}</section>
    <section class="student-divider"><h2>Un docente, anche fra un incontro e l’altro.</h2><p>La proposta unisce microcorsi in piccolo gruppo, esempi spiegati e pratica personale. ${publicOnly ? 'Calendario e condizioni dei nuovi incontri sono da confermare.' : 'Puoi già provare i materiali e il quaderno; calendario e condizioni dei nuovi incontri sono da confermare.'}</p>
    <div class="actions">${link('Vedi i microcorsi', 'microcorsi')}${publicOnly ? '' : link('Accedi al tuo quaderno', 'accedi/entra/oggi')}</div></section>`, true);
}

async function loadDiaries() {
  return Promise.all(diaryCourses(state.courses).map(c => api('/v3/courses/' + encodeURIComponent(c.id) + '/error-diary?page=1&minutes=5')));
}

function entryLink(entry, course, label = 'Riprendi questo passaggio', primary = false) {
  return `<a class="button${primary ? ' solid' : ''}" data-native-diary data-run="${esc(entry.run)}" data-index="${entry.index}" href="#${diaryRoute(course)}">${esc(label)}</a>`;
}

function bindDiaryLinks(root=main) {
  for (const a of root.querySelectorAll('[data-native-diary]')) a.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    // The chosen case belongs to the destination entry, not the page we leave.
    history.pushState({ diary: { session:state.draftSession, run:a.dataset.run, index:Number(a.dataset.index) } }, '', a.getAttribute('href'));
    window.dispatchEvent(new Event('hashchange'));
  });
}

async function today() {
  await refresh();
  if (!state.user) return welcome();
  const [study, pages] = await Promise.all([api('/studio'), loadDiaries()]);
  const deferredRuns = new Set(pages.flatMap(p => p.deferredRuns || []));
  const active = study.lastRuns.find(r => !r.finished && !deferredRuns.has(r.id));
  const suggestion = todaySuggestion(pages);
  let task;
  if (active) {
    task = `<section class="student-suggestion"><p class="student-kicker">Da dove riprendere</p><h2>Un esercizio è già aperto.</h2>
      <p>Ritrovi l’attività di ${esc(active.course)} iniziata il ${esc(date(active.start))}, con le risposte già registrate.</p>
      ${link('Continua l’attività', 'prova/' + encodeURIComponent(active.id), true)}</section>`;
  } else if (suggestion) {
    const { entry, course } = suggestion;
    const retryAfterHelp = entry.retryAvailable && evidenceLabel(entry).key === 'assisted' && entry.next.step === 'explanation';
    task = `<section class="student-suggestion"><p class="student-kicker">Una ripresa dal tuo quaderno</p>${stateTag(entry)}<h2>${esc(entry.title)}</h2>
      <p>${retryAfterHelp ? 'Rileggi il passaggio, poi scegli «Prova un caso diverso». Prima di aprire un aiuto, prova a impostarlo da solo.' : esc(entry.next.reason)}</p>${entryLink(entry, course, retryAfterHelp ? 'Apri il passaggio nel quaderno' : 'Riprendi da qui', true)}
      <p class="student-note">Sessione orientativa: 5 minuti. Puoi cambiare attività o tempo nel diario.</p></section>`;
  } else if (deferredRuns.size) {
    task = `<section class="student-suggestion"><p class="student-kicker">Il tempo lo scegli tu</p><h2>I passaggi rimandati restano nel diario.</h2>
      <p>Per ora puoi scegliere un altro argomento. Quando vuoi tornare su un tentativo, aprilo nel diario e scegli «Riprendi adesso».</p>
      ${link('Ritrova i passaggi nel diario', 'studio/diario', true)}</section>`;
  } else {
    task = `<section class="student-suggestion"><p class="student-kicker">Cominciamo</p><h2>Parti da un esempio.</h2><p>Non ci sono ancora passaggi da riprendere nel diario. Scegli un argomento o prova il metodo: una prima risposta non diventa una diagnosi della tua preparazione.</p>${link('Prova un primo passo', 'metodo', true)}</section>`;
  }
  main.innerHTML = page(`<p class="student-kicker">Il tuo studio</p><h1>Oggi, un passo alla volta.</h1>${task}
    <div class="actions"><a href="/manuale.html" class="button">Apri il manuale</a>${link('Scegli un altro argomento', 'microcorsi')}${link('Apri il mio quaderno', 'quaderno')}</div>
    <section class="student-divider"><h2>Il prossimo incontro</h2><p>Le date dei prossimi incontri sono in preparazione. Puoi già esplorare i materiali dei microcorsi.</p></section>`);
  bindDiaryLinks();
}

function courses(selected, publicOnly = false) {
  if (!Object.hasOwn(courseProfiles, selected)) selected = undefined;
  const list = Object.entries(courseProfiles).map(([id, profile]) => {
    const course = !publicOnly && state.courses.find(c => c.id === id);
    const pilot = !publicOnly && notebookPilots[id];
    return `<article class="student-course" id="microcorso-${id}"><span class="student-course-code">${id}</span><div><h2>${profile.title}</h2><p>${profile.focus}</p>
      <details${selected === id ? ' open' : ''}><summary>Obiettivo e prerequisiti</summary><dl><dt>Da dove partiamo</dt><dd>${profile.prerequisite}</dd><dt>Su cosa lavoriamo</dt><dd>${profile.goal}</dd></dl>
      <p class="student-note">Programma dettagliato, lezioni, esempi e fascicoli sono nel percorso. Lo stato di revisione dei materiali resta quello dell’edizione.</p></details></div>
      <div class="student-course-aside">${link('Prova un esercizio di ' + id, 'microcorsi/' + id + '/prova', true)}<a class="button" href="/manuale.html#${id}">Capitolo del manuale · ${id}</a>
      <span>Incontri in preparazione</span><p>${profile.hours} ore proposte<br>Calendario da confermare</p>${course ? link(course.owned ? 'Apri i materiali' : 'Esplora il programma', 'corso/' + id) : '<span>Catalogo temporaneamente indisponibile</span>'}
      ${pilot ? `<p class="student-note">Esempio pilota in NotebookLM · bozza</p><a class="button" data-notebook-pilot="${id}" href="${esc(pilot.url)}" target="_blank" rel="noopener noreferrer">Apri l’esempio nel notebook</a>` : ''}</div></article>`;
  }).join('');
  main.innerHTML = page(`<p class="student-kicker">Sei microcorsi · un metodo comune</p><h1>Scegli il passaggio da chiarire.</h1><p class="student-lead">Per ogni corso puoi provare un esercizio e rifarlo con dati diversi, senza registrarti. ${publicOnly ? 'Qui puoi consultare gli obiettivi e i prerequisiti.' : 'I percorsi digitali si aprono con gli accessi già previsti dal tuo quaderno.'}</p>
    <div class="student-course-list">${list}</div><section class="student-divider"><h2>Come saranno gli incontri</h2><p>La proposta prevede gruppi di 6–10 studenti, lezioni online con Andrea e materiali di lavoro. Prezzi, date, attivazione dei gruppi e ruolo del ripasso C6 devono essere confermati prima dell’iscrizione.</p>
    <p class="student-note">Questa pagina non accetta prenotazioni o pagamenti. ${publicOnly ? '' : 'Ogni notebook collegato contiene un esempio pilota con fonti proprie; puoi riportare volontariamente un dubbio nel tuo quaderno. Le risposte date in NotebookLM non vengono sincronizzate.'}</p>${link('Prima, prova il metodo', 'metodo', true)}</section>`);
  if (selected) main.querySelector('#microcorso-' + selected)?.scrollIntoView({ block:'start' });
}

function sampleBook(){
  main.innerHTML = page(`<p class="student-kicker">Esempio interattivo · dati inventati</p><h1>Diario di studio</h1>
    <section class="jb" aria-label="Diario di esempio"></section>
    <div class="actions">${link('Prova un esercizio','microcorsi',true)}${link('Torna a Oggi','oggi')}</div>`);
  mountBook(main.querySelector('.jb'), {...sample(),example:true});
}
async function notebook(parts = []) {
  const pageId = parts[0] === 'manuale' && /^[a-z0-9]{2,12}$/.test(parts[1] || '') ? parts[1] : '';
  await refresh();
  if (!state.user) return login(pageId ? ['entra','quaderno','manuale',pageId] : ['entra','quaderno']);
  const [study, pages] = await Promise.all([api('/studio'), loadDiaries()]);
  const current = state.draftSession;
  const flatten = ps => ps.flatMap(p=>p.items.map(entry=>({entry,course:p.course,page:p.page})));
  const pending = ps => ps.filter(p=>p.page*p.pageSize<p.total);
  let earlier=pending(pages);
  const load=async()=>{
    const older=await Promise.all(earlier.map(p=>api('/v3/courses/'+encodeURIComponent(p.course)+'/error-diary?page='+(p.page+1)+'&minutes=5')));
    if (!state.user || current!==state.draftSession) throw Error('Sessione cambiata');
    earlier=pending(older);
    return {rows:flatten(older),more:earlier.length?load:null};
  };
  const suggestion=todaySuggestion(pages);
  main.innerHTML=page(`<p class="student-kicker">Diario di studio · Fisica</p><h1>Il mio quaderno</h1>
    <section class="jb" aria-label="Diario per giorno e argomento"></section>
    ${suggestion?`<section class="student-divider" data-student-suggestion><h2>Da dove ripartire</h2>${stateTag(suggestion.entry)}<h3>${esc(suggestion.entry.title)}</h3><p>${esc(suggestion.entry.next.reason)}</p>
    <a href="#${diaryRoute(suggestion.course)}" class="button solid" data-suggested-run>Riprendi da qui</a></section>`:''}
    <div class="actions">${link('Apri il diario completo','studio/diario')}${link('Scegli un esercizio','microcorsi')}</div>
    <section class="student-divider"><details><summary>Le ultime attività</summary>${study.lastRuns.slice(0,5).map(r=>`<p>${link((r.finished?'Rivedi':'Riprendi')+' · '+r.course+' · '+date(r.start),'prova/'+encodeURIComponent(r.id))}</p>`).join('')||'<p>Nessuna attività ancora registrata.</p>'}
    <p>${link('Letture, note e account','studio')}</p></section>
    <section class="student-divider" data-external-reports></section>`);
  if(suggestion){
    main.querySelector('[data-suggested-run]').addEventListener('click',event=>{
      if(event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey)return;
      event.preventDefault();
      history.pushState({diary:{session:current,run:suggestion.entry.run,index:suggestion.entry.index}},'',event.currentTarget.href);
      window.dispatchEvent(new Event('hashchange'));
    });
  }
  const errors=flatten(pages);
  const known=new Set(errors.map(x=>x.entry.run));
  const recent=study.lastRuns.filter(r=>!known.has(r.id)).map(r=>({course:r.course,entry:{
    activity:true,at:r.start,run:r.id,index:-1,finished:r.finished,skill:'Attività '+r.course,
    title:(courseProfiles[r.course]?.title || r.course) + ' · '+(r.mode==='exam'?'Simulazione':'Esercitazione')
  }}));
  mountBook(main.querySelector('.jb'),{rows:[...errors,...recent],now:pages[0]?.now??Math.floor(Date.now()/1000),more:earlier.length?load:null,
    open:({entry,course,page:n})=>entry.activity?link(entry.finished?'Rivedi l’attività':'Continua l’attività','prova/'+encodeURIComponent(entry.run)):`<a data-native-diary data-run="${esc(entry.run)}" data-index="${entry.index}" href="#${diaryRoute(course,n)}">Apri il tentativo e il recupero →</a>`,
    ink:root=>{bindDiaryLinks(root);typeset(root);}
  });
  const reports = main.querySelector('[data-external-reports]');
  await (await import('./external-reports.js')).mountExternalReports(reports, pageId);
}

function nativePractice() {
  const owned = state.courses.find(c => c.id === 'C2')?.owned;
  const action = owned ? '<button type="button" class="solid" data-native-practice>Prova una situazione nuova</button>' :
    link(state.user ? 'Controlla l’accesso a C2' : 'Accedi e continua', state.user ? 'corso/C2' : 'accedi/entra/metodo/continua', true);
  return `<section class="student-divider" id="native-practice"><h2>Ora prova con dati diversi.</h2><p>La tua risposta e gli aiuti consultati restano nel quaderno. Puoi ritrovare l’attività dopo aver chiuso la pagina.</p>
    <div class="actions">${action}${link('Vai al mio quaderno', 'quaderno')}</div><p id="action-status" role="status"></p>
    ${!owned ? '<p class="student-note">L’esempio guidato resta pubblico. Per salvare una nuova esercitazione serve l’accesso a C2.</p>' : ''}</section>`;
}

function bindNativePractice() {
  const button = main.querySelector('[data-native-practice]');
  if (!button) return;
  button.onclick = () => runAction(button, async () => {
    await startRun({ course:'C2', mode:'retest', item:'C2-Q049' });
  });
}

function method(part, publicOnly = false) {
  if (!publicOnly && part === 'continua') {
    main.innerHTML = page(`<div class="student-demo"><p class="student-kicker">Dal caso guidato alla prova personale</p><h1>Un problema nuovo.</h1>${nativePractice()}</div>`);
    bindNativePractice();
    return;
  }
  main.innerHTML = page(`<div class="student-demo"><p class="student-kicker">Prova il metodo · C2, fluidi</p><h1>Prima dei conti, scegli il primo passo.</h1><p class="student-lead">In un raccordo entrano 36 mL/s. Dal primo ramo escono 840 mL/min. Quanto esce dal secondo ramo?</p>
    <div class="student-problem-layout"><div class="student-problem-figure">${fluidFigure()}</div><div class="student-problem-task"><form data-first-step><fieldset><legend>Da dove cominceresti?</legend>
    <label class="choice"><input type="radio" name="step" value="units" required><span>Esprimo le due portate nella stessa unità di misura.</span></label>
    <label class="choice"><input type="radio" name="step" value="split"><span>Divido la portata in ingresso in due parti uguali.</span></label>
    <label class="choice"><input type="radio" name="step" value="subtract"><span>Sottraggo 840 da 36.</span></label>
    <label class="choice"><input type="radio" name="step" value="unknown"><span>Non so ancora da dove partire.</span></label></fieldset>
    <div class="actions"><button class="solid">Confronta il primo passo</button></div></form>
    <p class="student-note">Questo esempio pubblico non viene salvato. ${publicOnly ? '' : 'La prova successiva usa il tuo quaderno.'}</p></div></div><div data-method-feedback></div></div>`);
  main.querySelector('[data-first-step]').onsubmit = event => {
    event.preventDefault();
    const selection = new FormData(event.currentTarget).get('step');
    const feedback = main.querySelector('[data-method-feedback]');
    const opening = { units:'Sì: prima rendi confrontabili i dati.', split:'Due rami non significano due portate uguali.', subtract:'Prima della sottrazione, controlla il tempo nelle unità.', unknown:'Cominciamo dal significato delle due portate.' }[selection];
    feedback.innerHTML = `<section class="student-answer"><h2 tabindex="-1">${opening}</h2><p>840 mL/min significa che in un minuto passano 840 mL. Un minuto contiene 60 secondi: in ogni secondo ne passano 840 ÷ 60.</p>
      <p class="student-equation">Q₁ = 840 ÷ 60 = 14 mL/s</p><p>Nel raccordo il liquido non si accumula e non si perde. Tutto ciò che entra deve uscire: le due portate in uscita, sommate, valgono 36 mL/s.</p>
      <p class="student-equation">36 = 14 + Q₂</p><p>Per isolare la portata sconosciuta, sottrai 14 mL/s da entrambi i membri.</p><p class="student-equation">Q₂ = 36 − 14 = 22 mL/s</p>
      <p><strong>Controllo:</strong> 14 + 22 = 36 mL/s. Le due uscite ricostruiscono esattamente l’ingresso.</p><p>La stessa idea aiuta a leggere modelli semplificati di reti fluidiche. Un vaso biologico reale richiede di verificare le ipotesi del modello.</p></section>
      <section class="c2-help" data-method-help></section>${publicOnly ? link('Esplora i microcorsi', 'microcorsi') : nativePractice()}`;
    mountC2Help(feedback.querySelector('[data-method-help]'));
    if (!publicOnly) bindNativePractice();
    feedback.querySelector('h2').focus();
  };
}

// No user data, notebook links, account actions or writes in this path.
export function publicStudentPage(route, parts = []) {
  if(route==='quaderno' && parts.length===1 && parts[0]==='esempio') {sampleBook();return;}
  if (route === 'oggi' && !parts.length) welcome(true);
  else if (route === 'microcorsi' && isFirstExample(parts)) firstExample(main, parts[0], courseProfiles[parts[0]].title);
  else if (route === 'microcorsi' && parts.length <= 1) courses(parts[0], true);
  else if (route === 'metodo' && !parts.length) method(undefined, true);
  else if (route === 'quaderno' && parts[0] === 'manuale' && /^[a-z0-9]{2,12}$/.test(parts[1] || '')) {
    main.innerHTML = page(`<h1>Il quaderno è temporaneamente indisponibile.</h1><p>Puoi ritornare alla stessa pagina e annotare il dubbio quando la connessione al servizio è ripristinata.</p>
      <a class="button" href="/manuale.html#${parts[1]}">Torna alla pagina del manuale</a>`);
  }
  else main.innerHTML = page(`<h1>Questa pagina richiede una connessione al servizio.</h1>
    <div class="actions">${link('Sfoglia il diario di esempio', 'quaderno/esempio', true)}${link('Esplora i microcorsi', 'microcorsi')}</div>`);
  main.insertAdjacentHTML('afterbegin', `<div class="notice" role="status" data-public-only>
    Il quaderno e i materiali riservati sono temporaneamente indisponibili. Puoi provare un esercizio per ciascuno dei sei microcorsi e l’esempio sui fluidi. Le risposte non vengono salvate.
    <button type="button" data-retry-session>Riprova a connetterti</button></div>`);
  main.querySelector('[data-retry-session]').onclick = () => location.reload();
}

export async function studentPage(route, parts = []) {
  if (route === 'oggi') await today();
  else if (route === 'microcorsi' && isFirstExample(parts)) firstExample(main, parts[0], courseProfiles[parts[0]].title);
  else if (route === 'microcorsi') courses(parts[0]);
  else if (route === 'quaderno' && parts.length===1 && parts[0]==='esempio') sampleBook();
  else if (route === 'quaderno') await notebook(parts);
  else method(parts[0]);
}
