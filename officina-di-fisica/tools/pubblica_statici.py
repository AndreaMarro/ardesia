"""Publish the public frontend only. Figures and downloads pass through server.web."""
import os
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
shutil.copytree(root / "static", root / "public", dirs_exist_ok=True,
                ignore=lambda directory, names: {"figures"} if Path(directory) == root / "static" else set())


# Preserve the signed Physics entry at /index.html and mount the Cric shell separately.
sys.path.insert(0, str(root))
from multidiscipline.frontend import PUBLIC_ASSETS, PHYSICS_HOST_ASSETS, physics_host_asset, public_asset

for name in PUBLIC_ASSETS:
    target = root / "public" / "multidiscipline" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    body = public_asset(name)
    if name == "index.html" and os.environ.get("OFFICINA_LEGACY_CONTINUITY") == "1":
        anchor = b'    <main id="main"'
        if body.count(anchor) != 1:
            raise ValueError("The Officina entrance needs exactly one main landmark")
        notice = (
            '    <aside class="notice" aria-label="Quaderni di CRIC Medicina">'
            '<a href="https://quaderni-ardesia-cric.vercel.app/studente.html#oggi">Apri Quaderni di CRIC Medicina</a>'
            '<p>Gli account di Quaderni e di questa Officina sono separati.</p></aside>\n'
        ).encode("utf-8")
        body = body.replace(anchor, notice + anchor, 1)
    target.write_bytes(body)

# The historical shell keeps its reader and uses the same checkout as the composed host.
for name in PHYSICS_HOST_ASSETS:
    (root / "public" / name).write_bytes(physics_host_asset(name))
