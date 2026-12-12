"""Publish presentation files; protected figures and book assets use server.web."""
import os
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from server.manual_assets import PUBLIC_MANUAL_FILES

public = root / "public"
if public.is_symlink():
    raise ValueError("The generated public directory must not be a symlink")
public.mkdir(exist_ok=True)
private_names = {"figures", "manuale"}
# Ignoring a source directory does not remove a copy left by an older build.
# Remove only the two protected trees from this generated output, including
# spelling aliases on case-sensitive build hosts. Never delete their sources.
for entry in public.iterdir():
    if entry.name.rstrip(" .").casefold() in private_names:
        if entry.is_symlink() or not entry.is_dir():
            entry.unlink()
        else:
            shutil.rmtree(entry)
shutil.copytree(root / "static", public, dirs_exist_ok=True,
                ignore=lambda directory, names: {name for name in names if name.rstrip(" .").casefold() in private_names}
                if Path(directory) == root / "static" else set())
manual_public = public / "manuale"
manual_public.mkdir(exist_ok=True)
for name in PUBLIC_MANUAL_FILES:
    shutil.copyfile(root / "static" / "manuale" / name, manual_public / name)


# Preserve the signed Physics entry at /index.html and mount the Cric shell separately.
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
