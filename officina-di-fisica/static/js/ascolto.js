/* Build Italian speech from the rendered editorial blocks. No remote voice is selected. */
const vendor = '/vendor/sre-4.1.5/';
let engine;

// Bind editorial narration only to exact TeX annotations. Edited expressions
// use their own MathML, as do all other pages and activities.
const editorialReadings = new Map([
  [String.raw`s=v\Delta t,\qquad d_{\rm eco}=\frac{s}{2}`,
    'Il cammino totale, esse, è la velocità di propagazione per il tempo di andata e ritorno. La distanza del riflettore è il cammino totale diviso per due.'],
  [String.raw`27\,\mathrm{cm}`, 'ventisette centimetri'],
  [String.raw`10\,\mathrm{cm}`, 'dieci centimetri'],
  [String.raw`\frac1f=\frac1p+\frac1q,\qquad q=\frac{fp}{p-f}.`,
    'Uno su effe è uguale a uno su pi più uno su cu. Cu è uguale a effe per pi, diviso la differenza tra pi ed effe.'],
  [String.raw`1/q=(1/10-1/27)\,\mathrm{cm}^{-1}=(17/270)\,\mathrm{cm}^{-1}`,
    'Uno su cu è uguale alla differenza tra un decimo e un ventisettesimo, in centimetri alla meno uno. Il risultato è diciassette diviso duecentosettanta centimetri alla meno uno'],
  [String.raw`q=\frac{270}{17}\,\mathrm{cm}\simeq15{,}9\,\mathrm{cm}.`,
    'Cu è uguale a duecentosettanta diviso diciassette centimetri, circa quindici virgola nove centimetri.'],
  [String.raw`17\cdot16=272`, 'diciassette per sedici è uguale a duecentosettantadue'],
]);

async function mathReader() {
  if (!engine) {
    engine = (async () => {
      const packs = new Map(await Promise.all(['base','it'].map(async locale => {
        const response = await fetch(vendor + 'mathmaps/' + locale + '.json');
        if (!response.ok) throw Error('Regole di lettura non disponibili.');
        const source = await response.text();
        if (!Object.keys(JSON.parse(source)).length) throw Error('Regole di lettura vuote.');
        return [locale, source];
      })));
      const options = {
        locale: 'it', defaultLocale: 'it', domain: 'mathspeak', style: 'default',
        custom: async locale => {
          if (!packs.has(locale)) throw Error('Lingua non installata.');
          return packs.get(locale);
        },
      };
      if (!window.SRE) {
        window.SREfeature = { ...options, json: location.origin + vendor + 'mathmaps' };
        await new Promise((resolve, reject) => {
          const script = document.createElement('script');
          script.src = vendor + 'sre.js';
          script.onload = resolve;
          script.onerror = () => { script.remove(); reject(Error('Motore di lettura non disponibile.')); };
          document.head.append(script);
        });
      }
      await window.SRE.setupEngine(options);
      await window.SRE.engineReady();
      return window.SRE;
    })().catch(error => { engine = undefined; throw error; });
  }
  return engine;
}

export function italianVoice(voices) {
  return Array.from(voices).find(voice => voice.localService === true && /^it(?:[-_]|$)/i.test(voice.lang));
}

async function readMath(math) {
  const tex = math.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
  const spoken = editorialReadings.get(tex) ?? (await mathReader()).toSpeech(math.outerHTML);
  if (!spoken.trim()) throw Error('La formula richiede il MathML disponibile nel testo.');
  return spoken;
}

export async function transcript(scope) {
  const paragraphs = [];
  for (const node of scope.children) {
    if (node.hidden) continue;
    const math = node.querySelector('math');
    let words;
    if (math && node.matches('p') && !node.querySelector('.katex')) {
      // The manual includes native MathML within sentences. Keep the surrounding
      // prose and read each expression in its original position.
      const paragraph = node.cloneNode(true);
      for (const expression of paragraph.querySelectorAll('math')) {
        expression.replaceWith(' ' + await readMath(expression) + ' ');
      }
      words = paragraph.textContent.replace(/\s+/gu, ' ').trim();
    } else if (math) {
      words = await readMath(math);
    } else if (node.matches('.math')) {
      throw Error('La formula non è disponibile per la lettura a voce. Consulta il testo.');
    } else {
      const editorial = node.querySelector('figcaption, p') || node;
      words = editorial.innerText.trim();
    }
    if (words) paragraphs.push(words);
  }
  return paragraphs;
}

export function speechChunks(paragraphs) {
  // Short utterances also work with voices that stop in the middle of long passages.
  const chunks = [];
  for (const paragraph of paragraphs) {
    let part = '';
    for (const word of paragraph.split(/\s+/u)) {
      if (part && part.length + word.length > 200) { chunks.push(part); part = ''; }
      part += (part ? ' ' : '') + word;
      if (/[.!?]$/u.test(word)) { chunks.push(part); part = ''; }
    }
    if (part) chunks.push(part);
  }
  return chunks;
}

export function narrator(synth, utterance, update) {
  let generation = 0;
  let talking = false;
  function stop() {
    generation++;
    if (talking) synth?.cancel();
    talking = false;
  }
  async function play(scope) {
    stop();
    const token = generation;
    const voice = italianVoice(synth?.getVoices() || []);
    if (!voice || !utterance) { update('Voce italiana locale non disponibile.', false); return; }
    update('Preparazione dell’ascolto…', true);
    try {
      const chunks = speechChunks(await transcript(scope));
      let i = 0;
      function next() {
        if (token !== generation) return;
        if (i >= chunks.length) { talking = false; update('Ascolto terminato.', false); return; }
        const sentence = new utterance(chunks[i++]);
        sentence.lang = voice.lang;
        sentence.voice = voice;
        sentence.onend = next;
        sentence.onerror = () => {
          if (token === generation) { stop(); update('Ascolto interrotto. Puoi leggere la trascrizione.', false); }
        };
        talking = true;
        update('Ascolto in corso.', true);
        synth.speak(sentence);
      }
      next();
    } catch {
      if (token === generation) update('Ascolto non disponibile. Puoi riprovare o leggere il testo.', false);
    }
  }
  return { play, stop };
}
