"""Ricostruisce le due proposte astra/1 dai record v1 dell’archivio Fisica."""
import argparse
import base64
import hashlib
import json
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('app', type=Path, help='Root di officina-di-fisica')
parser.add_argument('lotto', type=Path, help='Percorso del lotto in uscita')
args = parser.parse_args()
assets = []


def asset(name, svg):
    raw = svg.encode('utf-8')
    digest = hashlib.sha256(raw).hexdigest()
    assets.append({'id': digest, 'name': name, 'mime': 'image/svg+xml',
                   'data': base64.b64encode(raw).decode()})
    return '/asset/' + digest


def text(value):
    return {'type': 'text', 'text': value}


def formula(value):
    return {'type': 'formula', 'text': value}


def source(key):
    records = json.loads((args.app / 'content' / (key[:2] + '.json')).read_text())
    record = next(row for row in records if row['id'] == key)
    if record.pop('version') != 1:
        raise ValueError(f'La base di {key} richiede una nuova lettura editoriale')
    record.pop('review', None)
    record['baseVersion'] = 1
    return record


# The SVG uses only features accepted by the native astra/1 validator. The two
# objects share the same height, constant cross-section and common water level.
fig_float = asset('E007-prismi-in-scala.svg', '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 184" role="img" aria-labelledby="tit desc">
<title id="tit">Due prismi galleggianti alla stessa scala</title><desc id="desc">La densità è indicata in chilogrammi per metro cubo. Sotto il livello comune dell’acqua cadono 80 o 90 unità grafiche su 100 di altezza.</desc>
<rect width="210" height="184" fill="#fff"/><g fill="#182a38" font-family="sans-serif" font-size="20" text-anchor="middle"><text x="55" y="23">800</text><text x="155" y="23">900</text></g>
<rect x="5" y="76" width="200" height="99" fill="#e2f1f5"/><g fill="#fff2bd" stroke="#223845" stroke-width="2"><rect id="prisma800" x="32" y="56" width="46" height="100"/><rect id="prisma900" x="132" y="66" width="46" height="100"/></g>
<g fill="#5297af"><rect x="33" y="76" width="44" height="79"/><rect x="133" y="76" width="44" height="89"/></g><path id="superficie" d="M5 76H205" fill="none" stroke="#123a50" stroke-width="2" stroke-dasharray="5 2"/>
<g stroke="#223845" stroke-width="1.5"><path d="M32 66h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7"/><path d="M132 76h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7m-7 10h7"/></g></svg>''')

floating = source('C2-E007')
floating['prompt'] = ('Un prisma uniforme di 450 cm³ galleggia in equilibrio, con la base orizzontale, in acqua di densità 1.000 kg/m³. '
                      'La sua densità è 800 kg/m³. Quanto volume è immerso e quanto emerge? Ripeti con un prisma delle stesse dimensioni di densità 900 kg/m³. Trascura aria e tensione superficiale.')
floating['blocks'] = [
    text('Risposta breve. Con 800 kg/m³ sono immersi 360 cm³ ed emergono 90 cm³. Con 900 kg/m³ sono immersi 405 cm³ ed emergono 45 cm³.'),
    text('Via delle forze. Isola il prisma libero. Il suo intero peso punta verso il basso. La spinta verso l’alto è il peso dell’acqua spostata dalla sola parte immersa. Il prisma è fermo senza altri sostegni, perciò le due forze hanno lo stesso modulo.'),
    formula(r'F_A=P,\quad \rho_a g V_i=\rho_p g V'),
    text('ρₐ è la densità dell’acqua, ρₚ quella del prisma. Elimina g dai due membri e dividi per ρₐ. Il rapporto fra densità è adimensionale e moltiplica un volume.'),
    formula(r'V_i=V\,\frac{\rho_p}{\rho_a}'),
    text('Nella prima prova 0,80 × 450 = 360 cm³ sotto la superficie. Nella seconda 0,90 × 450 = 405 cm³ sotto la superficie. Per ottenere la parte emersa sottrai ciascun risultato dai 450 cm³ totali.'),
    text('Via della misura. Leggi nella figura quante delle dieci altezze uguali restano fuori. La sezione orizzontale del prisma è costante, quindi a uguali frazioni di altezza corrispondono uguali frazioni di volume. Ogni decimo vale 45 cm³.'),
    {'type': 'figure', 'src': fig_float, 'text': 'Due prismi uguali, etichettati con le densità in kg/m³. La linea tratteggiata indica il livello dell’acqua. La scala verticale è lineare, dieci intervalli uguali per ogni altezza. A 800 restano fuori due intervalli su dieci; a 900 ne resta uno.'},
    text('Due decimi emersi valgono 90 cm³; un decimo emerso vale 45 cm³. Per il volume immerso usa il complemento a 450. L’affermazione «360 emersi» lascia solo 90 cm³ immersi. Quell’acqua spostata ha massa 0,090 kg, troppo piccola per equilibrare il primo prisma di massa 0,360 kg.'),
    text('Tabella di controllo. Le colonne sono densità del prisma ρₚ in kg/m³, volume immerso Vᵢ e volume emerso Vₑ in cm³.'),
    formula(r'\begin{array}{c|rr}\rho_p&V_i&V_e\\\hline800&360&90\\900&405&45\end{array}'),
    text('Ogni riga totalizza 450 cm³. La frazione immersa passa dall’80% al 90%, un aumento di 10 punti percentuali. Rispetto all’80% iniziale l’aumento relativo è 10/80 = 12,5%. Se ρₚ = ρₐ il prisma interamente immerso è in equilibrio neutro. Se ρₚ supera ρₐ il suo peso supera la spinta massima e il prisma affonda.'),
    text('Controllo in SI. Con g = 9,81 m/s², 450 cm³ = 0,000450 m³. Le masse dei due prismi sono 0,360 kg e 0,405 kg. Peso e spinta sono circa 3,53 N ciascuno nel primo caso e 3,97 N ciascuno nel secondo. Per riprendere il bilancio delle forze torna alla lezione C2-L004.'),
]

fig_gas = asset('E003-volumi-in-scala.svg', '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 158" role="img" aria-labelledby="tit desc"><title id="tit">Confronto dei volumi di gas</title><desc id="desc">Tre barre di lunghezza proporzionale al volume misurato dallo zero comune. A vale 0,49884 litri, B la metà, C il 120% di A.</desc>
<rect width="210" height="158" fill="#fff"/><g fill="#182a38" font-family="sans-serif" font-size="20" text-anchor="middle"><text x="14" y="39">A</text><text x="14" y="79">B</text><text x="14" y="119">C</text><text x="34" y="150">0</text></g>
<g stroke="#183949" stroke-width="1"><rect id="statoA" x="34" y="20" width="130" height="21" fill="#6c9cad"/><rect id="statoB" x="34" y="60" width="65" height="21" fill="#bad2db"/><rect id="statoC" x="34" y="100" width="156" height="21" fill="#6c9cad"/></g><path d="M34 10V130" stroke="#183949" stroke-width="2"/></svg>''')

gas = source('C3-E003')
gas['prompt'] = ('Un campione di gas ideale contiene 0,0200 mol. A 300 K confronta i volumi quando la pressione assoluta passa da 100 a 200 kPa. '
                 'Poi torna allo stato iniziale. Che cosa succede se, a 100 kPa assoluti e con le stesse moli, la temperatura passa da 300 a 360 K? Usa R = 8,314 J/(mol K).')
gas['blocks'] = [
    text('Risposta breve. A 300 K il raddoppio della pressione dimezza il volume, da circa 0,499 a 0,249 L. Nel confronto a pressione costante il riscaldamento aumenta il volume fino a circa 0,599 L.'),
    text('Via dell’equazione di stato. Considera stati di equilibrio di un gas ideale in un recipiente che può cambiare volume. La legge collega pressione assoluta, volume, quantità di sostanza e temperatura assoluta. Isola il volume.'),
    formula(r'pV=nRT,\qquad V=\frac{nRT}{p}'),
    text('A temperatura fissa nRT = 0,0200 × 8,314 × 300 = 49,884 J. Le unità soddisfano 1 J = 1 Pa·m³ = 1 kPa·L. Dividere per la pressione in kPa dà direttamente litri.'),
    formula(r'V_A=49{,}884/100=0{,}49884\ \mathrm{L}'),
    formula(r'V_B=49{,}884/200=0{,}24942\ \mathrm{L}'),
    text('Via del confronto. Disegna A partendo dallo zero. A temperatura e moli costanti il prodotto pV si conserva. Per raddoppiare la pressione serve un volume lungo metà della barra A. Il controllo è numerico: 100 × 0,49884 e 200 × 0,24942 valgono entrambi 49,884 kPa L.'),
    {'type':'figure','src':fig_gas,'text':'Volume su una scala lineare da zero. A è lo stato iniziale a 100 kPa e 300 K. B, a 200 kPa e 300 K, ha metà della lunghezza di A. C riparte dalle condizioni di A e, a 100 kPa e 360 K, misura 1,20 volte A. Le barre rappresentano volumi.'},
    text('Variante indipendente. Riparti da A, mantieni p = 100 kPa assoluti e n = 0,0200 mol. Se T sale da 300 a 360 K, il rapporto 360/300 vale 6/5. A pressione costante V/T si conserva. La temperatura in kelvin cresce del 20% e così fa il volume.'),
    formula(r'V_C=\tfrac65 V_A=0{,}598608\ \mathrm{L}'),
    text('Tabella dei tre stati. L’ordine delle colonne è pressione assoluta p in kPa, temperatura T in K e volume V in L. Le righe A, B, C seguono l’ordine della figura. I decimali mostrano i conti prima dell’arrotondamento.'),
    formula(r'\begin{array}{rr|l}p&T&V\\\hline100&300&0{,}49884\\200&300&0{,}24942\\100&360&0{,}598608\end{array}'),
    text('Se hai raddoppiato il volume nello stato B, prova a moltiplicarlo per la nuova pressione e confronta con il prodotto iniziale. Per la variante C, controlla il rapporto delle temperature assolute. Mantenendo n e p, tornando a 300 K ritroveresti il volume di A. Per le variabili di stato torna alla lezione C3-L02.'),
]

package = {'schema': 'astra/1', 'records': [floating, gas], 'assets': assets}
args.lotto.write_text(json.dumps(package, ensure_ascii=False, indent=2) + '\n')
