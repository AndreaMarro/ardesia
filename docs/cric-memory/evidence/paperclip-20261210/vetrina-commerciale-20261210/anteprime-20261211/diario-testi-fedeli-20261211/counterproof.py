"""Reuse all twelve original rehashed boundary cases and test symlink preservation."""
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
sys.dont_write_bytecode = True
from build import BASE, base_modules, hashes, verify


def check(site):
    with base_modules() as (_, original):
        spec = importlib.util.spec_from_file_location("faithful_base434_counterproof", BASE / "counterproof.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.verify = verify
        results = module.check(site)
    for name, root_link in (("symlink_file_before_copy", False), ("symlink_site_before_resolve", True)):
        with tempfile.TemporaryDirectory() as temp:
            candidate = Path(temp) / "site"
            if root_link:
                candidate.symlink_to(Path(site).resolve(), target_is_directory=True)
            else:
                shutil.copytree(site, candidate)
                leaf = candidate / "assets/segno.svg"
                leaf.unlink()
                leaf.symlink_to(Path(site).resolve() / "assets/segno.svg")
            try:
                verify(candidate, hashes(candidate))
            except ValueError as exc:
                assert "Symlink" in str(exc), (name, str(exc))
                results.append({"case": name, "rejected": str(exc)})
            else:
                raise AssertionError(name)
    return results


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]).absolute()), ensure_ascii=False, indent=2))
