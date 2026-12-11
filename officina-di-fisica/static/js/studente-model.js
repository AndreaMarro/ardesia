/** Presentation of observed learning evidence. No score, diagnosis or new persistence. */
export const courseProfiles = Object.freeze({
  C1: { title: 'Strumenti e meccanica', focus: 'Dal testo al modello: misure, grafici, forze ed energia.', prerequisite: 'Operazioni, proporzioni e lettura di un grafico.', goal: 'Scegliere le grandezze e impostare un problema di meccanica.', hours: 6 },
  C2: { title: 'Fluidi', focus: 'Pressione, portata e resistenza: capire che cosa resta costante.', prerequisite: 'Proporzioni, unità di misura e forze.', goal: 'Distinguere equilibrio, continuità e flusso viscoso.', hours: 6 },
  C3: { title: 'Termodinamica', focus: 'Temperatura, calore e lavoro dentro un bilancio di energia.', prerequisite: 'Energia, proporzioni e grafici.', goal: 'Impostare un bilancio e interpretare una trasformazione.', hours: 6 },
  C4: { title: 'Elettricità e magnetismo', focus: 'Campi, potenziali e circuiti, un passaggio alla volta.', prerequisite: 'Forze, energia e semplici equazioni.', goal: 'Collegare le grandezze elettriche al fenomeno e al circuito.', hours: 6 },
  C5: { title: 'Onde, ottica e radiazioni', focus: 'Propagazione, immagini ed energia delle radiazioni.', prerequisite: 'Proporzioni, geometria e unità di misura.', goal: 'Scegliere il modello per onde, lenti e radiazioni.', hours: 6 },
  C6: { title: 'Ripasso complessivo', focus: 'Problemi misti: riconoscere il principio senza il titolo del capitolo.', prerequisite: 'Una prima familiarità con gli argomenti C1–C5.', goal: 'Collegare i temi e provare situazioni trasversali.', hours: 9 },
});

export function evidenceLabel(entry) {
  const o = entry.observed || {};
  if (Number.isFinite(o.delayedAt)) return { key: 'delayed', label: 'Riuscito di nuovo a distanza' };
  if (Number.isFinite(o.transferAt)) return { key: 'independent', label: 'Riuscito su un caso diverso, senza aiuti registrati' };
  if (Number.isFinite(o.assistedCorrectAt)) return { key: 'assisted', label: 'Riuscito con un aiuto' };
  return { key: 'clarify', label: 'Da chiarire' };
}

/** Prefer a composite course to reading the same attempt from all included courses. */
export function diaryCourses(courses) {
  const owned = courses.filter(c => c.owned && courseProfiles[c.id]);
  return owned.filter(c => !owned.some(other => other !== c && other.includes?.includes(c.id)));
}

/** Rank only the observed first pages. This is a transparent suggestion, not a mastery model. */
export function todaySuggestion(pages) {
  // A learner's explicit postponement changes today's suggestion, not the evidence or its score.
  const candidates = pages.flatMap(page => page.items
    .filter(entry => entry.recoveryChoice?.status !== 'deferred')
    .map(entry => ({ entry, course: page.course, now: page.now })));
  const rank = ({ entry, now }) => {
    if (Number.isFinite(entry.observed?.delayedAt)) return 6;
    const transferred = Number.isFinite(entry.observed?.transferAt);
    if (transferred && Number.isFinite(entry.observed.due)) {
      return entry.observed.due <= now ? 0 : 5;
    }
    // A review can include help. Without independent transfer it still needs a follow-up.
    if (Number.isFinite(entry.observed?.reviewedAt)) {
      return transferred && entry.next?.step !== 'retry' ? 4 : 1;
    }
    if (entry.observed?.due <= now) return 0;
    if (entry.next?.step === 'prerequisite') return 2;
    return 3;
  };
  return candidates.sort((a, b) => rank(a) - rank(b) || (a.entry.observed?.due ?? Infinity) - (b.entry.observed?.due ?? Infinity) || b.entry.at - a.entry.at)[0] || null;
}

export const c2Help = Object.freeze({
  units: { title: 'Metti le portate sulla stessa unità', text: 'Una portata esprime un volume per ogni intervallo di tempo. Per esempio, 300 mL/min sono 300 ÷ 60 = 5 mL/s. Prima di sottrarre due portate, esprimile entrambe per secondo.' },
  split: { title: 'Usa le uscite misurate', text: 'In un raccordo, senza perdite né accumulo di liquido incomprimibile, la portata in ingresso è la somma delle uscite. Questo non dice che i rami abbiano portate uguali. Per esempio, se entrano 24 mL/s e due rami portano 4 e 6 mL/s, il terzo porta 24 − 4 − 6 = 14 mL/s.' },
  unknown: { title: 'Ricostruiamo il primo passaggio', text: 'Dal solo numero non si può stabilire perché la risposta non torna. Controlla prima le unità dei dati e poi scrivi che cosa entra e che cosa esce. Puoi scegliere uno dei due aiuti oppure tornare alla spiegazione.' },
});
