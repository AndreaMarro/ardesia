"""Rehash each deliberately broken copy so the substantive boundary has to catch it."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

from build import hashes
from verify import verify


def check_counterexamples(site):
    cases = (
        ("full_pdf", "Unexpected public file membership", None, None),
        ("private_app", "External action inventory", 'href="#strumenti"', 'href="https://quaderni-ardesia-cric.vercel.app/studente.html"'),
        ("offsite_frame", "Unexpected active", "</body>", '<iframe src="https://example.invalid"></iframe></body>'),
        ("protected_local", "Missing local asset", 'href="#strumenti"', 'href="/manuale/volume-completo.pdf"'),
        ("missing_explanation", "Missing local experience", 'id="fonti-notebook"', 'id="rimosso"'),
        ("source_script", "Original public diary module/style changed", None, None),
    )
    results = []
    for case, reason, old, new in cases:
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)/"site"
            shutil.copytree(site, copy)
            if case == "full_pdf":
                (copy/"manuale-integrale.pdf").write_bytes(b"synthetic negative fixture")
            elif case == "source_script":
                with (copy/"assets/quaderno-esempio.js").open("a") as out:
                    out.write("\n// altered negative fixture\n")
            else:
                home = copy/"index.html"
                html = home.read_text()
                assert old in html
                home.write_text(html.replace(old,new,1))
            try:
                verify(copy, hashes(copy))
            except ValueError as exc:
                assert reason in str(exc), (case, str(exc))
                results.append({"case":case,"rejected_by":str(exc)})
            else:
                raise AssertionError(f"Gate admitted {case}")
    return results

if __name__ == "__main__":
    print(json.dumps(check_counterexamples(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))
