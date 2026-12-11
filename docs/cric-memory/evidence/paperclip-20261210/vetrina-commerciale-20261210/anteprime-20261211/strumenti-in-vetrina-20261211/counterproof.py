"""Verify the exposure checks reject changed deliveries even when their hashes are recalculated."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
from build import hashes
from verify import verify


def check(site):
    cases=[
        ('unexpected_pdf','extra.pdf',None,b'invented fixture','Unexpected public file'),
        ('unapproved_crop','assets/onde-pianta.webp',None,b'invented fixture','scene crops'),
        ('private_route','index.html','href="#strumenti"','href="https://quaderni-ardesia-cric.vercel.app/studente.html"','External origin'),
        ('second_script','index.html','</body>','<script src="/other.js"></script></body>','Script inventory'),
        ('remote_voice','assets/vetrina.js','voice.localService === true','true','local-only voice'),
        ('private_resource','index.html','id="onde-3d"','id="onde-3d" src="/corsi/manuale.pdf"','Missing or out-of-scope target'),
    ]
    results=[]
    for name,file,old,new,reason in cases:
        with tempfile.TemporaryDirectory() as t:
            s=Path(t)/'site';shutil.copytree(site,s);p=s/file
            if old:
                src=p.read_text();assert old in src;p.write_text(src.replace(old,new,1))
            else:
                p.write_bytes(new)
            try:
                verify(s,hashes(s))
            except ValueError as exc:
                assert reason in str(exc),(name,str(exc));results.append({'case':name,'rejected':str(exc)})
            else:
                raise AssertionError(name)
    return results

if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1]).resolve()),indent=2))
