"""Recalculate the eight worked activities named in the guide and bind them to their served editions."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

content, evidence, output = map(Path, sys.argv[1:])
rows = {r["id"]: r for r in json.loads(content.read_bytes())}
live = json.loads(evidence.read_bytes())
matches = {r["id"]: r for r in live["lessonsAndExamples"]}

mass_g = F("49.5") - 24
submerged_cm3 = F(800, 1000) * 450
volume_flow = F(120, 40)
velocity = volume_flow * F(1, 10**6) / (15 * F(1, 10**6))
branch_velocity = F("0.45") * 2**2 / (4 * F("1.5")**2)
radius_ratio = F(1, 2)**4
fixed_flow_pressure = F(3, 2)**4
series_flow = F(22 - 4, 2 + 4)
node_pressure = 22 - 2*series_flow
assert node_pressure - 4*series_flow == 4
parallel_flows = (F(12, 3), F(12, 6))
equivalent = 12 / sum(parallel_flows)
assert equivalent == 1 / (F(1,3) + F(1,6))

# Each right-hand value was read from the published edition used in the course.
activities = {
    "C2-E001": [(mass_g, "25.5", "g"), (1000*mass_g/30, 850, "kg/m³")],
    "C2-E007": [(submerged_cm3, 360, "cm³ immersi"), (450-submerged_cm3, 90, "cm³ emersi")],
    "C2-E009": [(volume_flow, 3, "mL/s"), (velocity, "0.20", "m/s")],
    "C2-E010": [(branch_velocity, "0.20", "m/s per ramo")],
    "C2-E015": [(radius_ratio, "1/16", "Q₂/Q₁ a pressione imposta"), (F("4.8")*radius_ratio, "0.30", "mL/s")],
    "C2-Q071": [(fixed_flow_pressure, rows["C2-Q071"]["answer"]["value"], "Δp₂/Δp₁ a portata imposta")],
    "C2-E017": [(series_flow, 3, "mL/s"), (node_pressure, 16, "kPa")],
    "C2-E018": [(parallel_flows[0], 4, "mL/s"), (parallel_flows[1], 2, "mL/s"),
                (sum(parallel_flows), 6, "mL/s totale"), (equivalent, 2, "kPa·s/mL")]
}

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


checks = []
for item, answers in activities.items():
    row = rows[item]
    if item in matches:
        live_item = matches[item]
        fields = {k: row[k] for k in live_item["fields"]}
        assert digest(fields) == live_item["matchedSHA256"]
        tested_hash = live_item["matchedSHA256"]
    else:
        live_item = live["syntheticC6Run"]
        assert live_item["item"] == item and live_item["correct"]
        assert digest(row["blocks"]) == live_item["solutionSHA256"]
        tested_hash = live_item["solutionSHA256"]
    assert int(row.get("version", 1)) == live_item["version"]
    for computed, expected, _ in answers:
        assert computed == F(str(expected)), item
    checks.append({"id":item,"version":live_item["version"],"servedFieldsSHA256":tested_hash,
                   "results":[{"exact":str(quantity),"unitOrMeaning":unit} for quantity, _, unit in answers]})
output.write_text(json.dumps({"status":"PASS","commit":live["commitBeforeAndAfter"],"activities":checks,
                              "scope":"Seven named worked examples and one question used in the four meetings."},
                             indent=2,ensure_ascii=False)+"\n")
print("Attività verificate", len(checks))
