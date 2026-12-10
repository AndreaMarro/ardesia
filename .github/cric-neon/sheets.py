"""Compact deterministic visual samples with complete per-frame pixel comparisons."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

raw=Path('var/neon-observations')
review=Path('var/neon-visual')
review.mkdir(parents=True,exist_ok=True)
families=['c1-grouped-visibility-independent','normal-visibility-independent','bench035']
summaries={}
for family in families:
    current=raw/family
    if not current.is_dir():
        continue
    prior=Path('editorial/reviews')/(family+'-b9fa-20261210')
    if family=='bench035':
        prior=Path('editorial/reviews/current/035/b9fa19b68afb957a16c10ac27bef8a5e2e0498ee6e75b0d646dd741b1e5409ee')
    frames={}
    def pix_hash(im):
        return hashlib.sha256(im.tobytes()).hexdigest()
    for path in sorted(current.glob('*.png')):
        if not (prior/path.name).exists():
            raise ValueError('Missing prior frame: '+path.name)
        with Image.open(path) as a, Image.open(prior/path.name) as b:
            a=a.convert('RGB');b=b.convert('RGB')
            bbox=None; rms=0
            if a.size!=b.size:
                rms=1000
            else:
                diff=ImageChops.difference(a,b)
                bbox=diff.getbbox()
                if bbox:
                    rms=sum(ImageStat.Stat(diff).rms)/3
            frames[path.name]={'bytes':hashlib.sha256(path.read_bytes()).hexdigest(),
                               'observedPixels':pix_hash(a),'priorPixels':pix_hash(b),'size':list(a.size),
                               'priorSize':list(b.size),'box':bbox,'rms':round(rms,3)}
    assert frames
    strata=defaultdict(list)
    for name in frames:
        if family=='bench035':
            group=name
        elif family.startswith('normal'):
            group=('-'.join(name.split('-')[:2]),'320' in name,'fallback' in name,'stage' in name)
        else:
            group=('-'.join(name.split('-')[:4]),'320' in name,'fallback' in name)
        strata[group].append(name)
    chosen=[max(names,key=lambda n:(frames[n]['rms'],n)) for names in strata.values()]
    # Each course ID, width and rendering mode occurs in the independent samples.
    sheets=[]
    for start in range(0,len(chosen),12):
        batch=chosen[start:start+12]
        canvas=Image.new('RGB',(960,((len(batch)+3)//4)*202),'white')
        draw=ImageDraw.Draw(canvas)
        for i,name in enumerate(batch):
            with Image.open(current/name) as img:
                img.thumbnail((230,161))
                x=(i%4)*240;y=(i//4)*202
                canvas.paste(img.convert('RGB'),(x+(240-img.width)//2,y))
                draw.text((x+3,y+163),name.replace('-fallback','\nfallback').replace('-native','\nnative')[:74],fill='black')
        dest=review/(family+'-'+str(start//12)+'.jpg')
        canvas.save(dest,quality=82,optimize=True)
        sheets.append({'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':batch})
    summaries[family]={'total':len(frames),'samePixels':sum(r['observedPixels']==r['priorPixels'] for r in frames.values()),
                       'frames':frames,'sheets':sheets}
assert summaries
(review/'index.json').write_text(json.dumps(summaries,indent=2)+'\n')
print({family:(r['total'],r['samePixels'],len(r['sheets'])) for family,r in summaries.items()})
