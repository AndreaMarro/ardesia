"""R1.1 only: reproduce the compiled lesson and run the real preview in CI.
No production access. The ordinary distributed ZIP has no proposal assets.
"""
import json
import os
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
PREVIEW=ROOT/"preview/revisione"
EVIDENCE=ROOT/"docs/evidence/revisione-didattica-20261204"

@unittest.skipUnless(PREVIEW.is_dir(), "No unpublished review preview in this installation")
class ReviewR11(unittest.TestCase):
    def test_build_and_source_alignment(self):
        source=json.loads((EVIDENCE/"lesson-content.json").read_text(encoding="utf-8"))
        manuscript=(EVIDENCE/"lesson-content.md").read_text(encoding="utf-8")
        self.assertEqual([x["id"] for x in source["sections"]],
                         ["problema","densita","equilibrio","calcolo","variazione","errori","prova","quaderno"])
        self.assertTrue(all(x["markdown"] in manuscript for x in source["sections"]))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"lesson.json"
            subprocess.run([sys.executable,str(ROOT/"tools/build_review_lesson.py"),"--output",str(out)],check=True,cwd=ROOT)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),
                             json.loads((PREVIEW/"lesson.json").read_text(encoding="utf-8")))
        self.assertEqual(source["transfer"]["expected"],50)
        self.assertEqual(source["volumeTransfer"]["expected"],"volume-doubles")
        self.assertEqual(set(source["volumeTransfer"]["feedbackByChoice"]),
                         {x["value"] for x in source["volumeTransfer"]["options"]})

    def test_recovered_reasoning(self):
        # Q032: equal pressure increments on both faces cancel.
        rho,g,A=F(1000),F(10),F(1,100)
        forces=[rho*g*(F(3,10)+delta-(F(1,10)+delta))*A for delta in [F(0),F(1,5),F(1)]]
        self.assertEqual(forces,[F(20)]*3)
        # Q033: extra downward force, not the weight or buoyancy alone.
        S=rho*g*F(200,10**6)
        P=F(12,100)*g
        self.assertEqual((S,P,S-P),(F(2),F(6,5),F(4,5)))
        # Q034: same 800 kg/m3 block and 450 cm3 volume in two liquids.
        self.assertEqual(F(800,1000)*450,F(360))
        self.assertEqual(F(800,900)*450,F(400))
        self.assertEqual(450-F(800,900)*450,F(50))

    @unittest.skipUnless(os.environ.get("ASTRA_CHROME") and (ROOT/"node_modules/playwright/package.json").exists(),
                         "Run node tests/browser-review-r11.mjs with Playwright/Chromium installed for real browser evidence")
    def test_actual_browser(self):
        env={**os.environ,"CRIC_R11_EVIDENCE":str(ROOT/"var/arch/browser/revision-r11")}
        subprocess.run(["node","tests/browser-review-r11.mjs"],cwd=ROOT,env=env,check=True,timeout=240)
