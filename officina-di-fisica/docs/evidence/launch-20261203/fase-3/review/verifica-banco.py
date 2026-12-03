#!/usr/bin/env python3
"""Ricostruisce il sito statico in privato ed esercita le letture dei modelli."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
MODULO = "js/banchi/voci/esperimento.js"
SONDA = r"""
import {readFileSync, readdirSync} from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [root, copia] = process.argv.slice(1);
const url = p => pathToFileURL(path.resolve(p)).href;
const {esperienza: nativa} = await import(url(path.join(root, 'static/js/banchi/voci/esperimento.js')));
const {esperienza: preparata} = await import(url(path.join(copia, 'public/js/banchi/voci/esperimento.js')));
const courses = readdirSync(path.join(root,'content')).filter(n => /^esperienze-C[1-6]\.json$/.test(n)).sort();
let n = 0, coppie = 0, percentuali = [];
for (const course of courses) {
  const records = JSON.parse(readFileSync(path.join(root,'content', course)));
  for (const r of records) {
    const [prima, dopo] = await Promise.all([nativa(r), preparata(r)]);
    for (const [x, atteso] of r.references) {
      const state = {x};
      const a = prima.model.solve(state), b = dopo.model.solve(state);
      if (JSON.stringify(a) !== JSON.stringify(b)) throw Error('Modello cambiato: ' + r.id);
      const p = prima.model.readings(state, a), q = dopo.model.readings(state, b);
      const etichetta = p[2][0] === 'Variazione dal riferimento' && r.measure.unit === '%';
      if (etichetta) {
        if (Math.abs(b.y - atteso) > 1e-10) throw Error('Riferimento percentuale: ' + r.id);
        if (p[1][2] !== '%' || p[2][2] !== '%' || Math.abs(q[2][1] - (atteso - r.references[0][1])) > 1e-10)
          throw Error('Differenza percentuale: ' + r.id);
        p[2][2] = 'punti percentuali';
        percentuali.push({id:r.id, x, misura_percento:q[1][1], differenza_punti:q[2][1]});
      }
      if (JSON.stringify(p) !== JSON.stringify(q)) throw Error('Letture: ' + r.id);
      coppie++;
    }
    n++;
  }
}
console.log(JSON.stringify({esperimenti:n, letture_ai_riferimenti:coppie, differenze_con_nuova_unita:percentuali}));
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    root = parser.parse_args().runtime.resolve()
    sys.path.insert(0, str(root))
    from multidiscipline.frontend import physics_host_asset
    from multidiscipline.web import PHYSICS_HOST_ROUTES
    assert PHYSICS_HOST_ROUTES["/" + MODULO] == MODULO
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    rev = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    with tempfile.TemporaryDirectory() as temp:
        copia = Path(temp)
        (copia / "tools").mkdir()
        for folder in ("static", "multidiscipline"):
            (copia / folder).symlink_to(root / folder, target_is_directory=True)
        shutil.copy2(root / "package.json", copia / "package.json")
        script = copia / "tools" / "pubblica_statici.py"
        shutil.copy2(root / "tools" / script.name, script)
        subprocess.run([sys.executable, "-B", str(script)], cwd=copia, check=True, env=env)
        statici = (copia / "public" / MODULO).read_bytes()
        assert statici == physics_host_asset(MODULO)
        assert b"from './engines.js'" in statici and (copia / "public/js/banchi/voci/engines.js").is_file()
        out = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", SONDA, str(root), str(copia)], env=env, text=True))
    out["sha_prodotto"] = rev
    out["url_modulo"] = "/" + MODULO
    out["sha256_identico_statico_e_host"] = hashlib.sha256(statici).hexdigest()
    assert len(out["differenze_con_nuova_unita"]) >= 2
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
