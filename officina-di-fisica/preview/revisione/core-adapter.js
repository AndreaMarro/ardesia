/**
 * Preview consumer of the existing CRIC Core. No new persistence authority.
 * Content of this preview is an unpublished editorial proposal. Saving a case
 * is a notebook document, never a reading receipt or evidence of mastery.
 */
import { experiments } from '/js/banchi/voci/modelli/C2.js';
import { withBlockVolume } from '/multidiscipline/js/galleggiamento.js';

export const RESOURCE_ID = 'SIM-C2-L004-03';
export const STEP_IDS = Object.freeze(['problema', 'densita', 'equilibrio', 'calcolo', 'variazione', 'errori', 'prova', 'quaderno']);
const endpoint = '/api/v1/resource-cases';
const native = experiments[RESOURCE_ID];
const volumes = withBlockVolume({params: [], readings: () => []});
const prefix = 'Galleggiamento · ';
export const REVIEW_TAG = 'Galleggiamento — revisione didattica del 4 dicembre 2026.';
const NOTE_HEADER = 'Percorso di revisione didattica: appunto personale, non valutazione.';
const finalChoices = Object.freeze({
  '': '',
  'fraction-doubles': 'Raddoppiano sia percentuale sia volume emerso',
  'volume-doubles': 'La percentuale resta 10%; il volume emerso diventa 100 cm³',
  'nothing': 'Restano uguali sia percentuale sia volume emerso'
});
let boundSession;
const pending = new Map();

export class CoreError extends Error {
  constructor(message, status = 0) { super(message); this.name = 'CoreError'; this.status = status; }
}

// Values and fractions come from the already installed deterministic model.
// This adapter only selects the native readings and names them for the view.
export function measureBuoyancy(density = 800, volume = 450) {
  if (!Number.isFinite(density) || density < 200 || density > 1000 || density % 50 ||
      !Number.isFinite(volume) || volume < 50 || volume > 1000 || volume % 50)
    throw new CoreError('Usa densità da 200 a 1000 kg/m³ e volumi da 50 a 1000 cm³, a passi di 50.', 400);
  const percentage = native.measure(density);
  const rows = volumes.readings({x: density, volume}, {x: density, y: percentage}, 0);
  return Object.freeze({density, volume, waterDensity: rows[2][1], percentage,
    immersedPercent: percentage, emergedPercent: 100 - percentage,
    immersed: rows[0][1], emerged: rows[1][1],
    immersedVolume: rows[0][1], emergedVolume: rows[1][1]});
}

async function request(path, data, scope) {
  let response;
  try {
    response = await fetch(path, {method: data === undefined ? 'GET' : 'POST',
      credentials: 'same-origin', cache: 'no-store',
      ...(data === undefined ? {} : {headers: {'Content-Type': 'application/json',
        'X-Astra-Request': '1', ...(scope ? {'X-Officina-Session': scope} : {})},
        body: JSON.stringify(data)})});
  } catch { throw new CoreError('Il quaderno non è raggiungibile. Il testo nella pagina è ancora qui: riprova il salvataggio.'); }
  let body;
  try { body = await response.json(); }
  catch { throw new CoreError('Il quaderno ha restituito una risposta illeggibile. Nessun salvataggio confermato.', response.status); }
  if (!response.ok) throw new CoreError(body.error || 'Operazione non riuscita.', response.status);
  return body;
}

export async function connectCore() {
  const state = await request('/api/state');
  boundSession = state.draftSession;
  return state;
}

async function sameSession(requireUser = true) {
  const state = await request('/api/state');
  if (requireUser && !state.user) throw new CoreError('Apri il quaderno per salvare e ritrovare questo lavoro.', 401);
  if (boundSession !== undefined && state.draftSession !== boundSession)
    throw new CoreError('L’account è cambiato in un’altra pagina. Riapri il percorso prima di salvare.', 409);
  boundSession = state.draftSession;
  return state;
}

export async function openDemoNotebook() {
  const state = await request('/api/state');
  if (state.user) { boundSession = state.draftSession; return state; }
  if (state.mode !== 'verifica') throw new CoreError('Il quaderno di prova è disponibile soltanto nella modalità di verifica.', 403);
  await request('/api/demo', {});
  return connectCore();
}

export async function signIn(email, password) {
  await request('/api/login', {email, password});
  pending.clear();
  return connectCore();
}

export async function signOut() {
  await request('/api/logout', {});
  pending.clear();
  return connectCore();
}

export async function originalMaterial(id = 'C2-E007') {
  if (!['C2-E007', 'C2-L004'].includes(id)) throw new CoreError('Materiale non previsto da questo confronto.', 400);
  await sameSession(false);
  const material = await request('/api/item/' + id);
  await sameSession(false);
  return material;
}

export async function caseSpecification() {
  await sameSession(false);
  const spec = await request(endpoint + '/spec/' + RESOURCE_ID);
  await sameSession(false);
  return spec;
}

function traceValue(value, label, maximum = 64) {
  if (typeof value !== 'string' || value.length > maximum || /[\r\n\0]/.test(value))
    throw new CoreError(label + ' non valida per questo appunto.', 400);
  return value;
}

function cleanTrace(trace) {
  if (trace == null) return null;
  if (typeof trace !== 'object' || Array.isArray(trace)) throw new CoreError('Autoverifica non valida.', 400);
  const {answer = '', attempts = [], hintsOpened = 0, solutionOpened = false,
    densityPrediction = '', volumeAnswer = '', variant = 'racconto', forceFraction = null} = trace;
  if (!Array.isArray(attempts) || attempts.length > 12 || !Number.isInteger(hintsOpened) ||
      hintsOpened < 0 || hintsOpened > 2 || typeof solutionOpened !== 'boolean' ||
      !['racconto', 'affiancata'].includes(variant) || ![null,.5,.8,1].includes(forceFraction) ||
      typeof volumeAnswer !== 'string' || !Object.hasOwn(finalChoices, volumeAnswer)) throw new CoreError('Autoverifica non valida o troppo lunga.', 400);
  return {answer: traceValue(answer, 'Risposta'), attempts: attempts.map(attempt => {
    if (!attempt || typeof attempt.assisted !== 'boolean' ||
        ![true, false, null].includes(attempt.correct)) throw new CoreError('Tentativo non valido.', 400);
    return {value: traceValue(attempt.value, 'Risposta del tentativo'),
      assisted: attempt.assisted, correct: attempt.correct};
  }), hintsOpened, solutionOpened,
    densityPrediction: traceValue(densityPrediction, 'Previsione della variazione', 120), volumeAnswer, variant, forceFraction};
}

export function encodeNotebookNote({prediction = '', reflection = '', personalNote, trace = null} = {}) {
  if (personalNote !== undefined) reflection = personalNote;
  if (typeof prediction !== 'string' || typeof reflection !== 'string')
    throw new CoreError('Scrivi la previsione e il ragionamento come testo.', 400);
  const checked = cleanTrace(trace);
  const traceText = checked ? '\n\nAutoverifica della proposta (non valutazione Core):\n' +
    'Risposta attuale: ' + checked.answer + '\nAiuti aperti: ' + checked.hintsOpened +
    '\nSoluzione aperta: ' + (checked.solutionOpened ? 'sì' : 'no') +
    '\nPrevisione a 900 kg/m³: ' + checked.densityPrediction +
    '\nRisposta al confronto finale: ' + finalChoices[checked.volumeAnswer] +
    '\nPresentazione: ' + (checked.variant === 'racconto' ? 'racconto' : 'affiancata') +
    (checked.forceFraction == null ? '' : '\nFrazione nel confronto delle forze: ' + checked.forceFraction) +
    '\nTentativi:' + checked.attempts.map((attempt, index) => '\n' + (index + 1) + '. «' + attempt.value + '»; ' +
      (attempt.correct === true ? 'corretta' : attempt.correct === false ? 'da rivedere' : 'non verificata') +
      '; ' + (attempt.assisted ? 'con aiuti' : 'senza aiuti')).join('') : '';
  const note = REVIEW_TAG + '\n' + NOTE_HEADER + '\n\n' +
    'Edizione del percorso: R1.2-20261207\n\n' +
    'La mia previsione:\n' + prediction.trim() + traceText +
    '\n\nQuello che ho capito:\n' + reflection.trim();
  if (note.length > 2000) throw new CoreError('L’appunto supera la dimensione del quaderno. Riducilo prima di salvare; il testo è ancora nella pagina.', 400);
  return note;
}

export function decodeNotebookNote(note = '') {
  const extract = (start, end) => {
    const begin = note.indexOf(start);
    if (begin < 0) return '';
    const text = note.slice(begin + start.length);
    const stop = end ? text.indexOf(end) : -1;
    return (stop < 0 ? text : text.slice(0, stop)).trim();
  };
  const header = '\n\nAutoverifica della proposta (non valutazione Core):\n';
  const reflectionHeader = '\n\nQuello che ho capito:\n';
  const rawTrace = extract(header, reflectionHeader);
  let trace = null;
  if (rawTrace) {
    const line = label => rawTrace.split('\n').find(row => row.startsWith(label))?.slice(label.length) || '';
    try {
      trace = cleanTrace({answer: line('Risposta attuale: '), hintsOpened: Number(line('Aiuti aperti: ')),
        solutionOpened: line('Soluzione aperta: ') === 'sì', densityPrediction: line('Previsione a 900 kg/m³: '),
        volumeAnswer: Object.entries(finalChoices).find(([, label]) => label === line('Risposta al confronto finale: '))?.[0] || '',
        variant: line('Presentazione: '),
        forceFraction: line('Frazione nel confronto delle forze: ') ? Number(line('Frazione nel confronto delle forze: ')) : null,
        attempts: rawTrace.split('\n').flatMap(row => {
          const m = row.match(/^\d+\. «(.*)»; (corretta|da rivedere|non verificata); (con aiuti|senza aiuti)$/);
          return m ? [{value: m[1], correct: m[2] === 'corretta' ? true : m[2] === 'da rivedere' ? false : null,
            assisted: m[3] === 'con aiuti'}] : [];
        })});
    } catch { trace = null; } // A historical/free-text note is never interpreted as an instruction.
  }
  const reflection = extract('Quello che ho capito:\n');
  return {prediction: extract('La mia previsione:\n', rawTrace ? header : reflectionHeader),
    reflection, personalNote: reflection, trace};
}

function resumeData(document) {
  const step = document.title.match(/^Galleggiamento · Passo (\d+) — (.*)$/);
  const number = step ? Number(step[1]) : null;
  const payload = document.case;
  return {...document, resume: {step: number, stepId: STEP_IDS[number - 1] || null,
    stepTitle: step ? step[2] : document.title.replace(prefix, ''),
    ...decodeNotebookNote(document.note || ''),
    density: payload?.parameters?.x, volume: payload?.parameters?.volume}};
}

function isReviewDocument(document) {
  const note = document.note || '';
  return document.title.startsWith(prefix) &&
    (note.startsWith(REVIEW_TAG + '\n' + NOTE_HEADER + '\n') || note.startsWith(NOTE_HEADER + '\n')) &&
    (!document.available || document.case?.resource?.id === RESOURCE_ID);
}

export async function listNotebook() {
  await sameSession();
  const notebook = await request(endpoint + '/me');
  await sameSession();
  return {...notebook, cases: notebook.cases
    .filter(isReviewDocument)
    .map(resumeData)};
}

export async function openCase(id) {
  await sameSession();
  if (!/^rcase-[a-f0-9]{32}$/.test(id)) throw new CoreError('Caso non disponibile.', 404);
  const document = await request(endpoint + '/cases/' + id);
  await sameSession();
  if (!document.available || !document.case)
    throw new CoreError(document.reason || 'Questo caso non è più disponibile con gli accessi o l’edizione attuali.', 409);
  if (!isReviewDocument(document)) throw new CoreError('Questo appunto appartiene a un altro percorso. Aprilo dal quaderno completo di CRIC.', 409);
  return resumeData(document);
}

async function commandId(command, session, provided) {
  if (provided) return provided;
  const body = JSON.stringify(command);
  const key = session + '/' + body;
  if (pending.has(key)) return pending.get(key);
  let id;
  try {
    const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(key));
    id = 'review-' + Array.from(new Uint8Array(bytes), x => x.toString(16).padStart(2, '0')).join('');
  } catch {
    // There is no browser-owned notebook. Without WebCrypto, the caller retries
    // this command ID in memory and saveNotebook reconciles with the Core first.
    id = 'review-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2);
  }
  pending.set(key, id);
  return id;
}

export async function saveNotebook({density = 800, volume = 450, step = null,
  stepTitle = 'Il mio ragionamento', prediction = '', reflection = '', personalNote, trace = null, requestId} = {}) {
  measureBuoyancy(density, volume); // Same bounds as the native saved case.
  const state = await sameSession();
  if (typeof prediction !== 'string' || typeof reflection !== 'string' || typeof stepTitle !== 'string')
    throw new CoreError('Scrivi la previsione e il ragionamento come testo.', 400);
  if (typeof step === 'string') step = STEP_IDS.indexOf(step) + 1;
  if (step !== null && (!Number.isInteger(step) || step < 1 || step > 8))
    throw new CoreError('Passaggio non valido.', 400);
  const title = prefix + (step === null ? '' : `Passo ${step} — `) + stepTitle.trim();
  const note = encodeNotebookNote({prediction, reflection, personalNote, trace});
  if (title.length > 120) throw new CoreError('Il titolo del passaggio è troppo lungo.', 400);
  const spec = await request(endpoint + '/spec/' + RESOURCE_ID);
  const currentCase = {...spec.initialCase, parameters: {x: density, volume}, view: 'diagram'};
  const command = {title, note, case: currentCase};
  const id = await commandId(command, state.draftSession, requestId);
  // Reconcile identical snapshots, including a retry after a lost response and
  // reload with storage disabled. Actual data always come from the Core.
  const existing = await request(endpoint + '/me');
  const same = existing.cases.find(item => item.available && item.title === title && item.note === note &&
    item.case?.resource?.id === RESOURCE_ID && item.case.resource.version === currentCase.resource.version &&
    item.case.resource.sha256 === currentCase.resource.sha256 && item.case.model.sha256 === currentCase.model.sha256 &&
    item.case.parameters.x === density && item.case.parameters.volume === volume && item.case.view === 'diagram');
  const saved = same || await request(endpoint + '/cases', {...command, requestId: id}, state.draftSession);
  // Do not display a receipt belonging to an account changed while awaiting.
  await sameSession();
  return resumeData(saved);
}

export const originalUrl = (id = 'C2-E007') => '/#materiale/' + encodeURIComponent(id) + '/C2';
export const nativeCaseUrl = id => '/#caso/' + encodeURIComponent(id);
