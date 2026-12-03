"""Tavole sperimentali F2. Legge il modello integrato, genera coppie in scala e la loro ricevuta."""
import argparse
from io import BytesIO
import json
import re
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

p = argparse.ArgumentParser()
p.add_argument('app', type=Path)
p.add_argument('destinazione', type=Path)
p.add_argument('--archivio', type=Path, help='Prepara una copia ZIP riproducibile del confronto offline')
a = p.parse_args()
model = a.app.resolve() / 'static/js/banchi/voci/modelli/C2.js'
probe = '''
import {pathToFileURL} from 'node:url';
const {experiments} = await import(pathToFileURL(process.argv[1]));
const model = experiments['SIM-C2-L004-03'];
const rows = [800, 900].map(density => {
  const percent = model.measure(density);
  return {density, percent, fraction:model.apparatus(density, percent).immerso};
});
console.log(JSON.stringify(rows));
'''
rows = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', probe, str(model)]))
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'E007-fase2','axes.unicode_minus': False})
ink, violet, paper = '#221c30', '#5936ae', '#f8f5ea'
a.destinazione.mkdir(exist_ok=True, parents=True)
assets = []

def salva_asset(name, data, normalizza=False):
    if normalizza:
        data = re.sub(rb'[ \t]+(?=\r?$)', b'', data, flags=re.MULTILINE)
    target = a.destinazione / name
    target.write_bytes(data)
    assets.append(target)

def salva_tavola(fig, name):
    rendered = BytesIO()
    fig.savefig(rendered, metadata={'Date':None, 'Creator':'CRIC · prova isolata F2, Matplotlib'}, format='svg')
    salva_asset(name, rendered.getvalue(), normalizza=True)
    plt.close(fig)

for row in rows:
    rho, f = row['density'], row['fraction']
    row.update(total_cm3=450, immersed_cm3=round(450*f), emerged_cm3=450-round(450*f))
    assert row['percent'] == 100*f and (row['immersed_cm3'],row['emerged_cm3']) == {800:(360,90),900:(405,45)}[rho]
    # Il pelo libero è fisso a y=0. L'altezza del solido è sempre 1, con sezione uniforme.
    for numbers in [False, True]:
        fig, ax = plt.subplots(figsize=(5.4,2.7)); fig.patch.set_facecolor(paper)
        fig.subplots_adjust(left=.035, right=.985, top=.94, bottom=.08)
        ax.set_xlim(0,6); ax.set_ylim(-1.04,.50); ax.axis('off')
        ax.add_patch(Rectangle((.2,-1.0),2.88,1.0,color='#e4dcfa',zorder=1))
        ax.add_patch(Rectangle((.79,-f),1.2,1.0,facecolor=paper,edgecolor=ink,linewidth=1.6,zorder=3))
        ax.add_patch(Rectangle((.79,-f),1.2,f,facecolor='#d7c9f3',hatch='///',edgecolor=ink,linewidth=1.2,zorder=4))
        ax.plot([.14,3.10],[0,0],color=violet,linewidth=1.8,ls=(0,(4,2)),zorder=5)
        for y, destination, label in [((1-f)/2,.32,'Emerso'),(-f/2,-.55,'Immerso')]:
            ax.plot([1.66,2.27,3.06],[y,y,destination],color=ink,linewidth=1.05,zorder=7)
            ax.plot(1.66,y,'o',color=ink,ms=3,zorder=8)
            value = row['emerged_cm3'] if label=='Emerso' else row['immersed_cm3']
            ax.text(3.2,destination,label+(f'  {value} cm³' if numbers else ''),va='center',color=ink,fontsize=18)
        ax.text(3.2,-.12,'Livello dell’acqua',fontsize=18,style='italic',color=violet,va='center')
        ax.plot([2.6,3.03],[0,-.12],color=violet,ls=(0,(4,2)),lw=1)
        name=f'figura-{rho}-'+('misura' if numbers else 'previsione')+'.svg'
        salva_tavola(fig, name)
        # Passo suddivide il volume in dieci parti uguali. Margine espone la somma sulla stessa scala.
        for mode in ('passo','margine'):
            fig, ax = plt.subplots(figsize=(5.4,2.7));fig.patch.set_facecolor(paper)
            fig.subplots_adjust(left=.075,right=.965,top=.95,bottom=.12);ax.set_xlim(0,10);ax.set_ylim(-.48,2.1);ax.axis('off')
            if mode=='passo':
                k=round(10*f)
                for j in range(10):
                    ax.add_patch(Rectangle((j+.018,.46),.964,.7,edgecolor=ink,facecolor='#d7c9f3' if j<k else paper,hatch='///' if j<k else None,linewidth=1.15))
                ax.text(0,1.58,'10 parti uguali',fontsize=20,color=ink)
                ax.text(0,.1,'Ogni parte vale 45 cm³',fontsize=17,color=ink)
                ax.text(0,-.32,(f'{k} immerse · {10-k} emerse' if numbers else 'Tratteggio = parte immersa'),fontsize=18,color=violet)
            else:
                ax.add_patch(Rectangle((0,.48),10*f,.72,edgecolor=ink,facecolor='#d7c9f3',hatch='///',linewidth=1.25));ax.add_patch(Rectangle((10*f,.48),10*(1-f),.72,edgecolor=ink,facecolor=paper,linewidth=1.25))
                for x,label in [(0,'0'),(5,'225'),(10,'450')]:
                    ax.plot([x,x],[.39,.48],color=ink,lw=1,clip_on=False);ax.text(x,.16,label,fontsize=15,ha='center',color=ink,clip_on=False)
                ax.text(0,1.53,'Totale 450 cm³',fontsize=20,color=ink)
                note=(f"{row['immersed_cm3']} + {row['emerged_cm3']} = 450 cm³" if numbers else 'Tratteggio = parte immersa')
                ax.text(0,-.32,note,fontsize=18,color=violet)
            name=f'{mode}-{rho}-'+('misura' if numbers else 'previsione')+'.svg'
            salva_tavola(fig, name)
(a.destinazione/'misure.json').write_text(json.dumps({'banco':'SIM-C2-L004-03','riferimento':'C2-E007 v1','assunzioni':'blocco omogeneo a sezione costante, statico in acqua a 1000 kg/m³; stessa altezza a ogni densità','risultati':rows},ensure_ascii=False,indent=2)+'\n')

# La pagina usa lo stesso insieme finito di misure esportate, anche aperta da file locale.
(a.destinazione/'misure.js').write_text('const misureC2 = '+json.dumps(rows)+';\n')

if a.archivio:
    static = a.app.resolve() / 'static'
    for name in ('baskervville-OFL.txt', 'worksans-OFL.txt', 'baskervville1.woff2', 'worksans2.woff2'):
        salva_asset(name, (static/'type'/name).read_bytes(), normalizza=name.endswith('.txt'))
    salva_asset('segno.svg', (static/'identita/segno.svg').read_bytes())
    assets.extend([a.destinazione/'misure.json', a.destinazione/'misure.js'])
    root = Path(__file__).parent
    files = {f'tavole/{file.name}':file for file in assets}
    for name in ('confronto.html', 'confronto.css', 'confronto.js'):
        files[name] = root/name
    with ZipFile(a.archivio, 'w', compression=ZIP_DEFLATED) as archive:
        for name, file in sorted(files.items()):
            info = ZipInfo(name, (2026,12,3,12,0,0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, file.read_bytes())
