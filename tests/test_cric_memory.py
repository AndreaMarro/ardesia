"""Offline acceptance checks for project-memory integrity and navigation.

Each test uses a temporary repository; no application, corpus, database, network,
or actual project records are changed.
"""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "cric_memory.py"
SPEC = importlib.util.spec_from_file_location("cric_memory", SCRIPT)
memory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(memory)


class CricMemoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.data = self.root / "docs" / "cric-memory"
        (self.data / "records").mkdir(parents=True)
        (self.root / "source.md").write_text(
            "# Intuito e matematica\n\nUna fonte della fixture.\n\n"
            "## Densità\n\nSeconda sezione.\n\n## Densità\n\nTerza sezione.\n",
            encoding="utf-8",
        )
        self.meta = {"schema_version": 1, "project": "CRIC", "as_of": "2026-12-05",
                     "entry_id": "PROJECT-CRIC"}
        self.record = {
            "nodes": [
                self.node("PROJECT-CRIC", "project", "Progetto CRIC"),
                self.node("PRINCIPLE-EXPLANATION", "principle", "Intuito e matematica"),
                self.node("WORK-DENSITY", "work", "Esempio sulla densità"),
                self.node("EVIDENCE-OFFLINE", "evidence", "Ricevuta offline"),
                self.node("QUESTION-ACCEPTANCE", "question", "Valutazione didattica aperta"),
            ],
            "edges": [
                self.edge("E-PROJECT", "PRINCIPLE-EXPLANATION", "PROJECT-CRIC", "part_of"),
                self.edge("E-PRINCIPLE", "WORK-DENSITY", "PRINCIPLE-EXPLANATION", "implements"),
                self.edge("E-EVIDENCE", "WORK-DENSITY", "EVIDENCE-OFFLINE", "verified_by"),
                self.edge("E-QUESTION", "QUESTION-ACCEPTANCE", "WORK-DENSITY", "depends_on"),
            ],
        }
        self.record["nodes"][2]["tags"] = ["densità", "matematica"]
        self.record["nodes"][3].update({"evidence_status": "verified",
                                         "scope": {"environment": "fixture-offline"},
                                         "observed_at": "2026-12-05T11:00:00+01:00"})
        self.template = '<!doctype html><meta charset="utf-8"><script id="cric-graph-data" type="application/json">__CRIC_GRAPH_JSON__</script>'
        (self.data / "viewer.template.html").write_text(self.template, encoding="utf-8")
        self.save()

    @staticmethod
    def node(identifier, kind, title):
        return {"id": identifier, "type": kind, "title": title,
                "summary": "Descrizione verificabile nella fonte della fixture.",
                "work_status": "active", "evidence_status": "claimed",
                "acceptance_status": "pending",
                "sources": [{"path": "source.md#intuito-e-matematica", "label": "Fonte locale"}]}

    @staticmethod
    def edge(identifier, start, end, kind):
        return {"id": identifier, "from": start, "to": end, "type": kind}

    def save(self):
        (self.data / "meta.json").write_text(json.dumps(self.meta), encoding="utf-8")
        (self.data / "records" / "00-fixture.json").write_text(
            json.dumps(self.record, ensure_ascii=False), encoding="utf-8")

    def reject(self, text):
        self.save()
        with self.assertRaises(memory.MemoryValidationError) as caught:
            memory.load_graph(self.root)
        self.assertIn(text, str(caught.exception))

    def test_build_is_reproducible_and_check_is_read_only(self):
        graph = memory.load_graph(self.root)
        self.assertEqual(graph["manifest"]["counts"],
                         {"nodes": 5, "edges": 4, "sources": 5, "record_files": 1})
        self.assertEqual(len(graph["manifest"]["source_hash"]), 64)
        names = memory.build(self.root, graph)
        before = {name: (self.data / name).read_bytes() for name in names}
        memory.build(self.root)
        memory.build(self.root, check=True)
        self.assertEqual(before, {name: (self.data / name).read_bytes() for name in names})
        index = (self.data / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("← `implements`", index)
        self.assertIn("../../source.md#intuito-e-matematica", index)

    def test_changed_record_invalidates_generated_files(self):
        names = memory.build(self.root)
        before = {name: (self.data / name).read_bytes() for name in names}
        self.record["nodes"][2]["summary"] = "Una nuova osservazione ancora da accettare."
        self.save()
        with self.assertRaisesRegex(memory.MemoryValidationError, "generato non aggiornato"):
            memory.build(self.root, check=True)
        self.assertEqual(before, {name: (self.data / name).read_bytes() for name in names})

    def test_duplicate_node_id_in_another_record_is_rejected(self):
        (self.data / "records" / "01-conflict.json").write_text(json.dumps({
            "nodes": [copy.deepcopy(self.record["nodes"][0])], "edges": []}), encoding="utf-8")
        self.reject("ID duplicato: PROJECT-CRIC")

    def test_duplicate_edge_and_missing_endpoint_are_rejected(self):
        self.record["edges"].append(copy.deepcopy(self.record["edges"][0]))
        self.reject("ID duplicato: E-PROJECT")
        self.record["edges"].pop()
        self.record["edges"][0]["to"] = "UNKNOWN"
        self.reject("nodo to inesistente: UNKNOWN")

    def test_missing_source_and_nonexistent_local_source_are_rejected(self):
        self.record["nodes"][1]["sources"] = []
        self.reject("richiesta almeno una fonte")
        self.record["nodes"][1]["sources"] = [{"path": "missing.md"}]
        self.reject("fonte locale assente: missing.md")

    def test_verified_claim_needs_scope_and_observation_date(self):
        self.record["nodes"][1]["evidence_status"] = "verified"
        self.reject("verified richiede scope non vuoto")
        self.record["nodes"][1]["scope"] = {"environment": "fixture"}
        self.reject("verified richiede observed_at")
        self.record["nodes"][1]["observed_at"] = "2026-12-05T12:00:00"
        self.reject("timezone")

    def test_sources_cannot_escape_repository_or_execute_a_scheme(self):
        self.record["nodes"][1]["sources"] = [{"path": "../secret.md"}]
        self.reject("senza traversal")
        self.record["nodes"][1]["sources"] = [{"url": "javascript:alert(1)"}]
        self.reject("HTTP/HTTPS")
        self.record["nodes"][1]["sources"] = [{"url": "https://example.test/unavailable"}]
        self.save()
        # URL syntax is checked offline; reachability is explicitly not claimed.
        self.assertEqual(len(memory.load_graph(self.root)["nodes"]), 5)

    def test_local_fragments_and_duplicate_heading_anchors(self):
        self.record["nodes"][1]["sources"] = [{"path": "source.md#densità-1"}]
        self.save()
        memory.load_graph(self.root)
        self.record["nodes"][1]["sources"] = [{"path": "source.md#does-not-exist"}]
        self.reject("frammento Markdown assente")
        self.record["nodes"][1]["sources"] = [{"path": "source.md#L1-L999"}]
        self.reject("intervallo di righe inesistente")

    def test_unreachable_node_and_supersession_cycle_are_rejected(self):
        self.record["edges"].pop()
        self.reject("nodi non raggiungibili")
        self.record["edges"].append(self.edge("E-QUESTION", "QUESTION-ACCEPTANCE", "WORK-DENSITY", "depends_on"))
        self.record["edges"] += [
            self.edge("E-SUPER-1", "PRINCIPLE-EXPLANATION", "WORK-DENSITY", "supersedes"),
            self.edge("E-SUPER-2", "WORK-DENSITY", "PRINCIPLE-EXPLANATION", "supersedes"),
        ]
        self.reject("ciclo vietato")

    def test_search_context_and_bfs_keep_sources_and_real_edge_direction(self):
        graph = memory.load_graph(self.root)
        result = memory.search(graph, "densita", limit=10)
        self.assertEqual([node["id"] for node in result["nodes"]], ["WORK-DENSITY"])
        self.assertIn("sources", result["nodes"][0])
        nearby = memory.neighbors(graph, "PROJECT-CRIC", depth=2)
        self.assertEqual(nearby["distance"], {"PROJECT-CRIC": 0, "PRINCIPLE-EXPLANATION": 1,
                                              "WORK-DENSITY": 2})
        route = memory.shortest_path(graph, "PROJECT-CRIC", "EVIDENCE-OFFLINE")
        self.assertEqual([node["id"] for node in route["nodes"]],
                         ["PROJECT-CRIC", "PRINCIPLE-EXPLANATION", "WORK-DENSITY", "EVIDENCE-OFFLINE"])
        self.assertEqual(route["edges"][0]["from"], "PRINCIPLE-EXPLANATION")
        brief = memory.context(graph, "densita", limit=3)
        self.assertEqual(len(brief["nodes"]), 3)
        self.assertEqual(brief["seed_ids"], ["WORK-DENSITY"])
        self.assertTrue(all(node["sources"] for node in brief["nodes"]))

    def test_inline_data_cannot_close_script_or_change_original_text(self):
        payload = '</script><script>alert("unsafe")</script>&\u2028\u2029'
        self.record["nodes"][2]["summary"] = payload
        self.save()
        graph = memory.load_graph(self.root)
        memory.build(self.root, graph)
        document = (self.data / "index.html").read_text(encoding="utf-8")
        self.assertEqual(document.count("<script"), 1)
        self.assertEqual(document.count("</script>"), 1)
        self.assertNotIn(payload, document)
        self.assertIn("\\u003c/script\\u003e", document)
        raw_data = document.split('type="application/json">', 1)[1].split("</script>", 1)[0]
        decoded = json.loads(raw_data)
        self.assertEqual(memory.get_node(decoded, "WORK-DENSITY")["summary"], payload)

    def test_template_token_is_required_exactly_once(self):
        (self.data / "viewer.template.html").write_text("no data token", encoding="utf-8")
        with self.assertRaisesRegex(memory.MemoryValidationError, "esattamente un token"):
            memory.build(self.root)
        (self.data / "viewer.template.html").write_text(self.template * 2, encoding="utf-8")
        with self.assertRaisesRegex(memory.MemoryValidationError, "esattamente un token"):
            memory.build(self.root)

    def test_removed_template_does_not_leave_an_apparently_current_viewer(self):
        memory.build(self.root)
        (self.data / "viewer.template.html").unlink()
        with self.assertRaisesRegex(memory.MemoryValidationError, "esiste senza viewer.template"):
            memory.build(self.root, check=True)
        with self.assertRaisesRegex(memory.MemoryValidationError, "esiste senza viewer.template"):
            memory.build(self.root)

    def test_cli_json_check_and_context_limit_contract(self):
        base = [sys.executable, "-B", str(SCRIPT), "--root", str(self.root)]
        result = subprocess.run(base + ["query", "densita", "--json"],
                                check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout)["nodes"][0]["id"], "WORK-DENSITY")
        result = subprocess.run(base + ["check", "--generated", "--json"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["ok"])
        subprocess.run(base + ["build", "--json"], check=True, capture_output=True, text=True)
        result = subprocess.run(base + ["check", "--generated", "--json"],
                                check=True, capture_output=True, text=True)
        self.assertFalse(json.loads(result.stdout)["remote_sources_checked"])
        result = subprocess.run(base + ["context", "densita", "--limit", "101"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
