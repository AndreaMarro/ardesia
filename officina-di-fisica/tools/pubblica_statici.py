"""Publish the public frontend only. Figures and downloads pass through server.web."""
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
    target.write_bytes(public_asset(name))

# The historical shell keeps its reader and uses the same checkout as the composed host.
for name in PHYSICS_HOST_ASSETS:
    (root / "public" / name).write_bytes(physics_host_asset(name))

# The 7 December mandate authorizes a separate, protected review candidate.
# Normal study routes and existing access checks remain the consumer of record.
from tools.review_assets import publish_review_assets
publish_review_assets(root / "public")
