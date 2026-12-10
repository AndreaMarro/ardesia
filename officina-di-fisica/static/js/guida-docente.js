import { api, esc, main } from './ui.js';
import { primiPassi } from './primopasso.js';
import { courseProfiles } from './studente-model.js';

// The notes come from the author-only endpoint. Exercises and retries use the
// same public edition as the student, so the two views cannot drift apart.
export async function teachingGuide(id, heading, nav) {
  const noteByCourse = await api('/author/teaching-notes');
  const exercise = primiPassi[id];
  const note = noteByCourse[id];
  if (!Object.hasOwn(primiPassi, id) || !Object.hasOwn(noteByCourse, id)) {
    throw Error('Scegli un microcorso da C1 a C6.');
  }
  const selectCourse = Object.entries(courseProfiles).map(([code, course]) =>
    `<a href="#autore/lezione/${code}"${code === id ? ' aria-current="page"' : ''}><strong>${code}</strong> ${esc(course.title)}</a>`
  ).join('');
  main.innerHTML = heading + nav + `<div class="teacher-layout">
    <nav class="teacher-courses" aria-label="Scegli il microcorso">${selectCourse}</nav>
    <article class="teacher-sheet" aria-labelledby="teacher-activity">
      <p class="teacher-caption">${esc(id)} · Guida docente in revisione</p>
      <h2 id="teacher-activity">${esc(exercise.title)}</h2>
      <p class="teacher-prompt">${esc(exercise.prompt)}</p>
      <section><h3>Chiedi allo studente</h3><p>${esc(note.domanda)}</p></section>
      <details><summary>Come interpretare la risposta</summary><p>${esc(note.distinzione)}</p></details>
      <section><h3>Proponi un aiuto</h3><p>${esc(note.intervento)}</p></section>
      <section><h3>Riprova in autonomia</h3><p>${esc(exercise.retry.prompt)}</p>
      <details><summary>Verifica il risultato</summary><p>${esc(exercise.retry.solution)}</p></details></section>
      <div class="actions"><a class="button" href="/studente.html#microcorsi/${id}/prova">Apri l’esercizio dello studente</a>
      <a class="button" href="/manuale.html#${id}">Apri il capitolo del manuale</a></div>

      <details class="teacher-followup"><summary>Un altro problema da discutere</summary>
        <p><strong>${esc(note.quesito.orale)}</strong></p>
        <p>${esc(note.quesito.ragionamento)}</p>
        <h3>Cambia i dati</h3><p>${esc(note.quesito.variante)}</p>
        <p>${esc(note.quesito.risposta)}</p>
        <a href="/studente.html#materiale/${esc(note.quesito.id)}/${id}">Apri il quesito ${esc(note.quesito.id)}</a>
      </details>
    </article></div>`;
}
