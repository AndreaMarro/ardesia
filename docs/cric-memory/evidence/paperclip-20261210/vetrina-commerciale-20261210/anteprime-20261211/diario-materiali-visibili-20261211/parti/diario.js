const host = document.querySelector('[data-quaderno]');
if (host) {
  const {rows, now} = sample();
  // Keep the entire original story. The C2 practice retains the already-public
  // volume-accumulation variant, which calls for a different physical balance.
  const examples = rows.map(row => row.course === 'C2' ? {...row, entry: {...row.entry,
    exercise: 'In un recipiente entrano 30 mL/s ed escono 20 mL/s, con portate costanti. Di quanto cresce il volume in 3 secondi?',
    solution: 'Ogni secondo restano 10 mL nel recipiente. In 3 secondi il volume aumenta di 30 mL.'
  }} : row);
  const notebook = document.createElement('div');
  notebook.className = 'jb';
  mountBook(notebook, {rows: examples, now, example: true});
  host.replaceChildren(notebook);
}
