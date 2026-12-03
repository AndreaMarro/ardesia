// Only an explicit return should move the reader. Keep the named control with
// the drawing when both fit, including the flat track when WebGL is unavailable.
export function revealDrawing(control, drawing) {
  control.focus({preventScroll: true});
  const {top, bottom} = drawing.getBoundingClientRect();
  if (top >= 0 && bottom <= innerHeight) return;
  const start = control.getBoundingClientRect().top;
  const target = start <= top && bottom - start <= innerHeight ? control : drawing;
  target.scrollIntoView({block: 'start', behavior: 'instant'});
}

export function installFigureReturn(reading) {
  const copy = reading.querySelector('.copy');
  const image = copy?.querySelector('.figure img');
  const ending = copy?.lastElementChild;
  if (!image || !ending) return;

  image.id = 'figura-dello-svolgimento';
  image.tabIndex = -1;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'textbtn lettura-rivedi-figura';
  button.textContent = 'Rivedi la figura';
  button.setAttribute('aria-controls', image.id);
  button.hidden = true;
  reading.append(button);
  button.onclick = () => revealDrawing(image, image);

  function update() {
    if (!reading.isConnected) { suspend(); return; }
    const box = image.getBoundingClientRect();
    const continuous = !reading.querySelector('.lettura-barra:not([hidden])');
    button.hidden = !continuous || !box.height ||
      ending.getBoundingClientRect().bottom - box.top <= innerHeight;
  }
  const size = new ResizeObserver(update);
  function observe() {
    size.observe(copy);
    window.addEventListener('resize', update);
    update();
  }
  function suspend() {
    size.disconnect();
    window.removeEventListener('resize', update);
  }
  reading.addEventListener('lettura:passaggio', update);
  reading.addEventListener('lettura:sospendi', suspend);
  reading.addEventListener('lettura:riprendi', observe);
  observe();
}
