"""Add two phase settings below the two original spatial views of LAB3D-10."""
import argparse
from math import cos, tau
from pathlib import Path


def chart(opposition):
    # The time origin is the first contribution's maximum at P.
    amplitude = 0 if opposition else 4
    points = " ".join(
        f"{40 + i * 4:.0f},{78 - 11 * amplitude * cos(tau * i / 60):.2f}"
        for i in range(61)
    )
    description = ("La somma è zero per l’intero secondo." if opposition else
                   "La somma parte da +4 mm, passa per zero a 0,25 s, raggiunge −4 mm a 0,5 s e torna a +4 mm a 1 s.")
    return f'''<svg viewBox="0 0 310 158" role="img" aria-label="{description}" xmlns="http://www.w3.org/2000/svg">
  <rect width="310" height="158" fill="#faf7ed"/>
  <g fill="none" stroke="#a1aba9"><path d="M40 34H280 M40 78H280 M40 122H280" stroke-dasharray="3 4"/><path d="M40 29V126H280"/></g>
  <g fill="#203654" font-family="sans-serif" font-size="13"><text x="8" y="18">Spostamento in P (mm)</text><text x="13" y="39">+4</text><text x="22" y="82">0</text><text x="13" y="126">−4</text><text x="37" y="144">0</text><text x="152" y="144">0,5</text><text x="273" y="144">1 s</text></g>
  <polyline fill="none" stroke="#205789" stroke-width="3" points="{points}"/>
</svg>'''


def experiment():
    return f'''
      <div id="onde-previsione"><h4>Quando P è un nodo?</h4>
        <p>Un fotogramma mostra l’altezza in un istante. Ora segui soltanto P per un secondo. Le due onde arrivano lungo cammini uguali, ciascuna con ampiezza 2 mm e frequenza 1 Hz. Nel grafico scegliamo t = 0 quando la prima onda raggiunge +2 mm in P.</p>
        <p>Prevedi che cosa succede se la seconda sorgente parte con mezzo ciclo di scarto. P attraverserà il livello medio o vi resterà per tutto il ciclo?</p>
      </div>
      <div aria-label="Confronto fra due sfasamenti" role="group">
        <details class="risposta-corta" name="fase-sonda"><summary>Prova in fase · 0°</summary>
          <div class="grafico-pressione">{chart(False)}</div>
          <p>Quando la prima onda solleva P di 2 mm, la seconda lo solleva di altri 2 mm. La somma raggiunge +4 mm. Un quarto di periodo dopo, entrambe passano per zero. P oscilla con ampiezza 4 mm.</p>
        </details>
        <details class="risposta-corta" name="fase-sonda"><summary>Prova in opposizione · 180°</summary>
          <div class="grafico-pressione">{chart(True)}</div>
          <p>A +2 mm della prima onda corrispondono −2 mm della seconda. Mezzo ciclo dopo i segni si invertono. I contributi si cancellano in ogni istante e P resta sul livello medio: è un nodo.</p>
        </details>
      </div>'''


def apply(home):
    text = home.read_bytes().decode("utf-8")
    selector = '<article class="study-tool" id="onde-3d"'
    if text.count(selector) != 1:
        raise ValueError("Sezione onde ambigua o assente")
    start = text.index(selector)
    end = text.index("</article>", start)
    article = text[start:end]
    addition = experiment()
    if addition in article:
        return
    if 'id="onde-previsione"' in text or 'id="onde-lato"' not in article:
        raise ValueError("Verificare il campione esistente")
    home.write_bytes((text[:end] + addition + "\n    " + text[end:]).encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("home", type=Path)
    apply(parser.parse_args().home)
