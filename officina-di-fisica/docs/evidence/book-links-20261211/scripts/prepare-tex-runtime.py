"""Generate an isolated pdfLaTeX format from already installed TeX Live files."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
RUNTIME = HERE / "tex-runtime"
DIST = Path("/usr/share/texlive/texmf-dist")
OTHER = Path("/usr/share/texmf")
for d in ["var", "config", "format", "input", "maps", "logs"]:
    (RUNTIME / d).mkdir(parents=True, exist_ok=True)

# The installation has package files but its generated /var/lib/texmf files and
# filename database are absent. Explicit recursive search paths avoid writing a
# global database. The distribution's own language.us gives the default English
# language-0 format used by this source (which loads no babel language).
shutil.copyfile(DIST / "tex/generic/config/language.us", RUNTIME / "input/language.dat")
env = dict(os.environ)
env.update({
    "TEXMFVAR": str(RUNTIME / "var"),
    "TEXMFCONFIG": str(RUNTIME / "config"),
    "TEXMFCACHE": str(RUNTIME / "var"),
    "TEXINPUTS": ":".join([".", str(RUNTIME / "input"), str(DIST / "tex/latex")+"//", str(DIST / "tex/generic")+"//", str(OTHER / "tex/latex")+"//", str(OTHER / "tex/generic")+"//"]),
    "TEXFORMATS": str(RUNTIME / "format")+"//",
    "TFMFONTS": str(DIST / "fonts/tfm")+"//:"+str(OTHER / "fonts/tfm")+"//",
    "VFFONTS": str(DIST / "fonts/vf")+"//:"+str(OTHER / "fonts/vf")+"//",
    "T1FONTS": str(DIST / "fonts/type1")+"//:"+str(OTHER / "fonts/type1")+"//",
    "ENCFONTS": str(DIST / "fonts/enc")+"//:"+str(OTHER / "fonts/enc")+"//",
    "TEXFONTMAPS": str(RUNTIME / "maps")+":"+str(DIST / "fonts/map")+"//:"+str(OTHER / "fonts/map")+"//",
    "TEXPSHEADERS": str(DIST / "fonts/enc")+"//:"+str(OTHER / "fonts/enc")+"//",
    "SOURCE_DATE_EPOCH": "1796943600",
})
config = {k:env[k] for k in ["TEXMFVAR", "TEXMFCONFIG", "TEXMFCACHE", "TEXINPUTS", "TEXFORMATS", "TFMFONTS", "VFFONTS", "T1FONTS", "ENCFONTS", "TEXFONTMAPS", "TEXPSHEADERS", "SOURCE_DATE_EPOCH"]}
(RUNTIME / "environment.json").write_text(json.dumps(config, indent=2)+"\n")
command = ["/usr/bin/pdftex", "-ini", "-etex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-jobname=pdflatex", str(DIST / "tex/latex/tex-ini-files/pdflatex.ini")]
result = subprocess.run(command, cwd=RUNTIME / "format", env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(RUNTIME / "logs/format-generation.txt").write_text(result.stdout)
receipt = {"observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(), "command": command, "exit_code": result.returncode, "system_files_written": False, "packages_installed": False, "source_files_changed": False,
           "language_dat_source": str(DIST / "tex/generic/config/language.us"),
           "language_dat_sha256": hashlib.sha256((RUNTIME / "input/language.dat").read_bytes()).hexdigest()}
fmt = RUNTIME / "format/pdflatex.fmt"
if fmt.exists(): receipt["format_sha256"] = hashlib.sha256(fmt.read_bytes()).hexdigest()
(RUNTIME / "format-receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
print(json.dumps(receipt, indent=2))
print(result.stdout[-7000:])
raise SystemExit(result.returncode)
