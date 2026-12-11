
// A reader can opt into a device voice for this one public paragraph.
const audioSample = document.querySelector('.ascolto');
if (audioSample) {
  const synth = window.speechSynthesis;
  const read = audioSample.querySelector('[data-voce-leggi]');
  const stop = audioSample.querySelector('[data-voce-stop]');
  const status = audioSample.querySelector('[data-voce-stato]');
  function italianVoice() {
    return synth?.getVoices().find(voice => voice.localService === true && /^it(?:[-_]|$)/i.test(voice.lang));
  }
  function refreshVoice() {
    read.disabled = !italianVoice() || !window.SpeechSynthesisUtterance;
    status.textContent = read.disabled ? 'Su questo dispositivo la lettura con voce italiana locale è indisponibile.' : '';
  }
  function finish() {stop.hidden = true; refreshVoice();}
  read.addEventListener('click', () => {
    const voice = italianVoice();
    if (!voice || !stop.hidden) return;
    const phrase = new SpeechSynthesisUtterance(document.getElementById('brano-manometro').textContent);
    phrase.voice = voice;
    phrase.lang = voice.lang;
    phrase.onend = phrase.onerror = finish;
    stop.hidden = false;
    status.textContent = 'Lettura del primo passaggio in corso.';
    synth.speak(phrase);
  });
  const cancel = () => {if (!stop.hidden) {synth.cancel(); finish();}};
  stop.addEventListener('click', cancel);
  document.getElementById('lettura-guidata').addEventListener('toggle', e => {if (!e.target.open) cancel();});
  window.addEventListener('pagehide', cancel);
  synth?.addEventListener('voiceschanged', refreshVoice);
  audioSample.hidden = false;
  refreshVoice();
}

function openTool() {
  const section = document.getElementById(location.hash.slice(1));
  if (section instanceof HTMLDetailsElement && section.closest('#strumenti')) section.open = true;
}
openTool();
window.addEventListener('hashchange', openTool);
