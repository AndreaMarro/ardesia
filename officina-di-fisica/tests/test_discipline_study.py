"""Contract, migration, authorization and durable learning evidence, on isolated databases."""
import json
import shutil
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from server import store
from server.application import orders
from multidiscipline import study
from multidiscipline.web import DisciplineOrders
from multidiscipline import editions as ed
from multidiscipline.pack import load_pack
from server.domain.errors import Problem

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples" / "discipline"


class Disciplines(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.catalog = root / "edition" / "catalog.json"
        shutil.copytree(SOURCE, self.catalog.parent)
        location = patch.object(store, "DATA", root / "notebook")
        location.start()
        self.addCleanup(location.stop)
        store.initialize()
        self.reader = {"id": "p1", "role": "lettore"}
        self.student = {"id": "p2", "role": "studente"}
        with store.connect() as db:
            for u in (self.reader, self.student):
                db.execute("INSERT INTO users VALUES(?,?, '!', ?,1)", (u["id"], u["id"]+"@example.test", u["role"]))

    def install(self, status="preview", activate=False):
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            return ed.install(db, self.catalog, status, activate)

    def call(self, tail=(), data=None, user=None, local=True):
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE" if data is not None else "BEGIN")
            return study.route(db, user, list(tail), data or {}, data is not None, local)

    def event(self, kind, key, activity=None, **more):
        body = dict(kind=kind, requestId=key, unitId="tessere", version="1", **more)
        if activity:
            body["activityId"] = activity
        return self.call(["misure", "events"], body, self.reader)

    def families(self, assignments):
        """Metadata for an isolated fixture, never mutate the shipped edition."""
        path = self.catalog.parent / "courses" / "rettangoli.json"
        course = json.loads(path.read_text())
        for unit in course["units"]:
            for activity in unit["activities"]:
                if activity["id"] in assignments:
                    activity["familyId"] = assignments[activity["id"]]
        path.write_text(json.dumps(course))

    def test_additive_install_legacy_rows_retry_reopen_and_rollback(self):
        def legacy():
            with store.connect() as db:
                return ([tuple(r) for r in db.execute("SELECT * FROM heads ORDER BY id")],
                        [tuple(r) for r in db.execute("SELECT * FROM versions ORDER BY id,v")],
                        [tuple(r) for r in db.execute("SELECT * FROM reads")],
                        [tuple(r) for r in db.execute("SELECT * FROM attempts")],
                        db.execute("PRAGMA user_version").fetchone()[0])
        with store.connect() as db:
            db.execute("INSERT INTO reads VALUES('p1','C1-L01',1,99)")
            db.execute("INSERT INTO attempts VALUES('historic',0,'p1','C1-Q01',1,'C1-L01','old',1,0,9)")
        before = legacy()
        self.assertEqual([x["id"] for x in self.call()["disciplines"]], ["fisica"])
        self.assertTrue(self.install()["changed"])
        self.assertFalse(self.install()["changed"])
        self.event("open", "visit")
        store.initialize()
        self.assertEqual(before, legacy())
        # The additive discipline installation must leave the current schema and legacy rows intact.
        self.assertEqual(before[-1], 5)
        self.assertEqual(self.call(["misure","me"], user=self.reader)["resume"]["unitId"], "tessere")
        course = self.catalog.parent / "courses" / "rettangoli.json"
        old = course.read_text()
        course.write_text(old.replace("Dalle righe alla superficie", "Area e righe"))
        with self.assertRaisesRegex(Problem, "versione"):
            self.install()
        self.assertEqual(self.call(["misure","units","tessere"], user=self.reader)["title"], "Dalle righe alla superficie")
        data = json.loads(self.catalog.read_text()); data["version"] = "2"; self.catalog.write_text(json.dumps(data))
        self.assertTrue(self.install()["changed"])
        self.assertEqual(self.event("open", "visit")["version"], "1")
        with self.assertRaisesRegex(Problem, "cambiata"):
            self.event("open", "new-id")
        self.assertEqual(self.call(["misure","units","tessere"], user=self.reader)["title"], "Area e righe")
        course.write_text(old); data["version"]="1"; self.catalog.write_text(json.dumps(data))
        with self.assertRaises(Problem):
            self.install()
        self.install(activate=True)
        self.assertEqual(self.call(["misure","me"], user=self.reader)["skills"]["area"]["exposures"],1)

    def test_guest_projection_draft_boundaries_and_revoke(self):
        self.install()
        self.assertEqual(len(self.call(local=False)["disciplines"]), 1)
        with self.assertRaises(Problem):
            self.call(["misure"], user=self.reader, local=False)
        with self.assertRaises(Problem):
            self.call(["misure","units","tessere"])
        unit = self.call(["misure","units","tessere"], user=self.reader)
        for a in unit["activities"]:
            self.assertEqual(set(a), {"id","skillId","kind","prompt","options","hintCount"})
        self.assertNotIn("orderKey", self.call(["misure"])["courses"][0])
        self.install("published", activate=True)
        pack=self.call(["misure"],user=self.student)
        key=pack["courses"][0]["orderKey"]
        self.assertFalse(pack["courses"][0]["accessible"])
        with store.connect() as db:
            rows=ed.sale_courses(db)
            order=orders.create(DisciplineOrders(db),self.student,rows,{"course":key,"accepted":True})
            orders.operation(DisciplineOrders(db),{"id":"owner","role":"autore"},order["id"],{"action":"confirm","verified":True,"amount":"1.00"})
            self.assertEqual(order["snapshot"]["courseTitle"], "Area del rettangolo")
        self.assertTrue(self.call(["misure"],user=self.student)["courses"][0]["accessible"])
        with store.connect() as db:
            db.execute("DELETE FROM access WHERE user=?", (self.student["id"],))
        with self.assertRaises(Problem):
            self.call(["misure","units","tessere"], user=self.student)
        self.assertIsNone(self.call(["misure","me"], user=self.student)["next"])

    def test_evidence_concurrent_replays_and_delayed_novel_item(self):
        self.families({"griglia": "count-grid", "lato": "inverse-area", "bordo": "area-difference"})
        self.install()
        self.event("open", "open")
        self.event("complete", "finish")
        self.event("hint","h","griglia",hintIndex=0)
        with ThreadPoolExecutor(3) as workers:
            result = list(workers.map(lambda _: self.event("answer","same","griglia", optionId="a"), range(3)))
        self.assertTrue(all(r == result[0] for r in result))
        self.assertTrue(result[0]["assisted"])
        with self.assertRaises(Problem):
            self.event("answer","same","griglia",optionId="b")
        with patch.object(store,"NOW",lambda:100):
            self.event("answer","original","lato",optionId="a")
        with patch.object(store,"NOW",lambda:100 + study.REVIEW_DELAY):
            self.assertIn("ripasso", self.call(["misure","me"], user=self.reader)["next"]["reason"])
            result = self.event("answer","transfer","bordo",optionId="a")
        self.assertEqual(result["evidence"],{"retention":True,"transfer":True})
        model=self.call(["misure","me"], user=self.reader)
        skill=model["skills"]["area"]
        self.assertEqual([skill[k] for k in ("exposures","completions","assisted","independent","transfer","retention")],[1,1,1,2,1,1])
        self.assertEqual(self.call(["misure","me"], user=self.student)["skills"]["area"]["independent"],0)
        with self.assertRaises(Problem):
            self.event("answer","invented","griglia",optionId="z")

    def test_projection_backfill_matches_online_updates(self):
        self.install()
        self.event("complete", "complete-1")
        self.event("complete", "complete-2")
        self.event("hint", "hint", "griglia", hintIndex=0)
        self.event("answer", "wrong", "griglia", optionId="b")
        self.event("answer", "fixed", "griglia", optionId="a")
        self.event("answer", "novel", "lato", optionId="a")
        before = self.call(["misure", "me"], user=self.reader)
        self.assertEqual(before["skills"]["area"]["completions"], 1)
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            # Recreate a historical events-only notebook in this private test database.
            db.execute("DROP TRIGGER discipline_project_evidence")
            db.execute("DROP TABLE discipline_skill_stats")
        self.assertFalse(self.install()["changed"])
        self.assertEqual(self.call(["misure","me"], user=self.reader), before)

    def test_new_discipline_by_configuration_and_broken_graph(self):
        self.install()
        data=json.loads(self.catalog.read_text());data["id"]="geometria-alt"; self.catalog.write_text(json.dumps(data))
        self.install()
        self.assertEqual(len(self.call()["disciplines"]),3)
        data["skills"][0]["prerequisites"]=["area"]; self.catalog.write_text(json.dumps(data))
        with self.assertRaisesRegex(Problem,"Ciclo"):
            load_pack(self.catalog)
        data["skills"][0]["prerequisites"]=[];data["courses"][0]["file"]="../outside.json"; self.catalog.write_text(json.dumps(data))
        with self.assertRaisesRegex(Problem,"Percorso"):
            load_pack(self.catalog)

    def test_exhausted_errors_offer_recovery_without_fabricating_independence(self):
        self.install()
        for aid in ("griglia", "lato", "bordo"):
            self.event("answer", "wrong-" + aid, aid, optionId="b")
        notebook = self.call(["misure", "me"], user=self.reader)
        self.assertEqual(notebook["policyVersion"], study.POLICY_VERSION)
        self.assertEqual(notebook["next"]["action"], "review-lesson")
        self.assertEqual(notebook["next"]["reasonCode"], "recovery")
        self.assertIsNone(notebook["next"]["activityId"])
        self.assertFalse(notebook["next"]["freshEvidenceAvailable"])
        self.assertIn("non ancora visto", notebook["next"]["limitation"])
        retry = self.event("answer", "recover", "griglia", optionId="a")
        self.assertTrue(retry["assisted"])
        self.assertEqual(self.call(["misure", "me"], user=self.reader)["skills"]["area"]["independent"], 0)

    def test_exhausted_delayed_review_keeps_an_honest_next_step(self):
        self.install()
        with patch.object(store, "NOW", lambda: 100):
            for aid in ("griglia", "lato", "bordo"):
                self.event("answer", "answer-" + aid, aid, optionId="a")
        with patch.object(store, "NOW", lambda: 100 + study.REVIEW_DELAY):
            notebook = self.call(["misure", "me"], user=self.reader)
        self.assertEqual(notebook["next"]["reasonCode"], "delayed-review")
        self.assertEqual(notebook["next"]["action"], "review-lesson")
        self.assertIn("ripasso", notebook["next"]["reason"])
        self.assertIsNone(notebook["next"]["activityId"])
        self.assertEqual(notebook["skills"]["area"]["retention"], 0)
        self.assertEqual(notebook["skills"]["area"]["transfer"], 0)

    def test_transfer_needs_an_unseen_family_and_unknown_metadata_is_not_evidence(self):
        self.families({"griglia": "same-family", "lato": "same-family", "bordo": "same-family"})
        self.install()
        self.event("answer", "first", "griglia", optionId="a")
        receipt = self.event("answer", "flag-only", "bordo", optionId="a")
        self.assertFalse(receipt["evidence"]["transfer"])
        self.assertEqual(self.call(["misure", "me"], user=self.reader)["skills"]["area"]["transfer"], 0)

    def test_historical_transfer_flags_are_preserved_and_separated_from_verified_families(self):
        self.install()
        first = dict(kind="answer", requestId="old-first", unitId="tessere", version="1", activityId="lato", optionId="a")
        second = dict(kind="answer", requestId="old-transfer", unitId="tessere", version="1", activityId="bordo", optionId="a")
        with store.connect() as db:
            for seq, data in enumerate((first, second)):
                db.execute("INSERT INTO discipline_events(user,request_id,discipline,version,unit,activity,skill,kind,request,correct,assisted,transfer,retention,stamp) "
                           "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (self.reader["id"], data["requestId"], "misure", "1", "tessere", data["activityId"],
                             "area", "answer", json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True), 1, 0, seq, 0, 100 + seq))
            before = [tuple(row) for row in db.execute("SELECT * FROM discipline_events ORDER BY seq")]
        model = self.call(["misure", "me"], user=self.reader)["skills"]["area"]
        self.assertEqual((model["transfer"], model["legacyTransfer"]), (0, 1))
        replay = self.call(["misure", "events"], second, self.reader)
        self.assertTrue(replay["evidence"]["transfer"])
        with store.connect() as db:
            self.assertEqual(before, [tuple(row) for row in db.execute("SELECT * FROM discipline_events ORDER BY seq")])

    def test_family_identity_is_immutable_across_editions_and_metadata_is_validated(self):
        self.families({"griglia": "grid"})
        self.install()
        data = json.loads(self.catalog.read_text()); data["version"] = "2"; self.catalog.write_text(json.dumps(data))
        self.families({"griglia": "other"})
        with self.assertRaisesRegex(Problem, "famiglia"):
            self.install()
        self.families({"griglia": "not/a/key"})
        with self.assertRaisesRegex(Problem, "Famiglia"):
            load_pack(self.catalog)

    def test_syllabus_references_are_checked_and_program_controls_next_step(self):
        data = json.loads(self.catalog.read_text())
        data["syllabi"] = [{"id": "scope", "title": "Programma scelto", "skills": ["missing"]}]
        self.catalog.write_text(json.dumps(data))
        with self.assertRaisesRegex(Problem, "Riferimenti"):
            load_pack(self.catalog)
        data["syllabi"][0]["skills"] = ["area", "area"]
        self.catalog.write_text(json.dumps(data))
        with self.assertRaisesRegex(Problem, "Riferimenti"):
            load_pack(self.catalog)
        data["syllabi"][0]["skills"] = ["area"]
        self.catalog.write_text(json.dumps(data))
        self.install()
        scoped = self.call(["misure", "me", "syllabi", "scope"], user=self.reader)
        self.assertEqual(scoped["scope"], {"kind": "syllabi", "id": "scope", "title": "Programma scelto"})
        self.assertEqual(scoped["next"]["unitId"], "tessere")
        with self.assertRaises(Problem):
            self.call(["misure", "me", "syllabi", "invented"], user=self.reader)

    def test_receipt_is_read_only_isolated_and_reopens_without_device_storage(self):
        self.install()
        receipt = self.event("answer", "saved", "griglia", optionId="b")
        path = ["misure", "units", "tessere", "activities", "griglia", "receipt"]
        with store.connect() as db:
            before = db.execute("SELECT COUNT(*) FROM discipline_events").fetchone()[0]
        saved = self.call(path, user=self.reader)["receipt"]
        self.assertEqual(saved["requestId"], "saved")
        self.assertEqual(saved["optionId"], "b")
        self.assertEqual({key: saved[key] for key in receipt}, receipt)
        self.assertIsNone(self.call(path, user=self.student)["receipt"])
        with self.assertRaises(Problem):
            self.call(path)
        with store.connect() as db:
            self.assertEqual(before, db.execute("SELECT COUNT(*) FROM discipline_events").fetchone()[0])
        data = json.loads(self.catalog.read_text()); data["version"] = "2"; self.catalog.write_text(json.dumps(data))
        self.install()
        old = self.call(path, user=self.reader)
        self.assertIsNone(old["receipt"])
        self.assertTrue(old["previousEdition"])
        self.assertEqual(self.event("answer", "saved", "griglia", optionId="b"), receipt)

    def test_selected_program_includes_relevant_prerequisites_and_excludes_other_courses(self):
        data = json.loads(self.catalog.read_text())
        original = json.loads((self.catalog.parent / "courses" / "rettangoli.json").read_text())
        for cid, sid, deps in (("composizioni", "composition", ["area"]), ("estraneo", "unrelated", [])):
            unit = json.loads(json.dumps(original["units"][0]))
            unit["id"] = cid; unit["skillId"] = sid
            for activity in unit["activities"]:
                activity["id"] = cid + "-" + activity["id"]; activity["skillId"] = sid
            path = self.catalog.parent / "courses" / (cid + ".json")
            path.write_text(json.dumps({"id": cid, "units": [unit]}))
            data["skills"].append({"id": sid, "title": sid, "prerequisites": deps})
            data["courses"].append({"id": cid, "title": cid, "prerequisites": [], "skills": [sid], "file": "courses/" + cid + ".json"})
        data["syllabi"] = [{"id": "avanzato", "title": "Programma avanzato", "skills": ["composition"]}]
        self.catalog.write_text(json.dumps(data))
        self.install()
        route = ["misure", "me", "syllabi", "avanzato"]
        start = self.call(route, user=self.reader)
        self.assertEqual(set(start["skills"]), {"area", "composition"})
        self.assertEqual(start["next"]["unitId"], "tessere")
        self.assertTrue(start["next"]["prerequisite"])
        self.call(["misure", "events"], {"requestId": "advanced-error", "version": "1", "kind": "answer",
            "unitId": "composizioni", "activityId": "composizioni-griglia", "optionId": "b"}, self.reader)
        recovery = self.call(route, user=self.reader)["next"]
        self.assertEqual(recovery["unitId"], "tessere")
        self.assertEqual(recovery["reasonCode"], "recover-prerequisite")
        self.event("answer", "foundation", "griglia", optionId="a")
        self.assertEqual(self.call(route, user=self.reader)["next"]["unitId"], "composizioni")

    def test_a_second_new_item_in_an_already_solved_family_is_not_another_transfer(self):
        self.families({"griglia": "base", "lato": "variation", "bordo": "variation"})
        path = self.catalog.parent / "courses" / "rettangoli.json"
        course = json.loads(path.read_text())
        for activity in course["units"][0]["activities"]:
            activity["assessmentRole"] = "transfer"
        path.write_text(json.dumps(course))
        self.install()
        self.event("answer", "base", "griglia", optionId="a")
        self.assertTrue(self.event("answer", "new-family", "lato", optionId="a")["evidence"]["transfer"])
        last = self.event("answer", "new-item-same-family", "bordo", optionId="a")
        self.assertFalse(last["assisted"])
        self.assertFalse(last["evidence"]["transfer"])
        self.assertEqual(self.call(["misure", "me"], user=self.reader)["skills"]["area"]["transfer"], 1)

    def test_recovery_prefers_an_unseen_item_in_another_unit_of_the_same_skill(self):
        path = self.catalog.parent / "courses" / "rettangoli.json"
        course = json.loads(path.read_text())
        unit = course["units"][0]
        extra = dict(unit, id="altra-rappresentazione", activities=unit["activities"][1:])
        unit["activities"] = unit["activities"][:1]
        course["units"].append(extra)
        path.write_text(json.dumps(course))
        self.install()
        self.event("answer", "difficulty", "griglia", optionId="b")
        next_step = self.call(["misure", "me"], user=self.reader)["next"]
        self.assertEqual(next_step["unitId"], "altra-rappresentazione")
        self.assertEqual(next_step["activityId"], "bordo")
        self.assertTrue(next_step["freshEvidenceAvailable"])

    def test_help_on_one_item_prevents_claiming_transfer_on_a_same_family_variant(self):
        self.families({"griglia": "base", "lato": "variation", "bordo": "variation"})
        self.install()
        self.event("answer", "base-success", "griglia", optionId="a")
        self.event("hint", "variation-help", "lato", hintIndex=0)
        variation = self.event("answer", "variant-answer", "bordo", optionId="a")
        self.assertFalse(variation["assisted"])
        self.assertFalse(variation["evidence"]["transfer"])
        model = self.call(["misure", "me"], user=self.reader)["skills"]["area"]
        self.assertEqual(model["independent"], 2)
        self.assertEqual(model["transfer"], 0)
