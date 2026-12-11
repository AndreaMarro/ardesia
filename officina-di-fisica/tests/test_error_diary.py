import json
import unittest
from pathlib import Path

from server.domain.assessment import trace
from server.domain.error_diary import CATEGORIES, choose_retest, follow_up, recommendation

ROOT = Path(__file__).resolve().parents[1]


class DiaryEvidence(unittest.TestCase):
    def test_aided_review_does_not_replace_first_independent_transfer(self):
        source = dict(seq=1, stamp=0, family="A", correct=False, aided=False)
        due = 24 * 60 * 60
        for stamp in (due - 1, due, due + 1):
            for family in ("A", "B"):
                with self.subTest(stamp=stamp, family=family):
                    assisted = dict(seq=2, stamp=stamp, family=family, correct=True, aided=True)
                    observed = follow_up(source, [source, assisted])
                    self.assertEqual(observed["reviewedAt"], stamp if stamp >= due else None)
                    self.assertEqual(observed["assistedCorrectAt"], stamp)
                    self.assertIsNone(observed["transferAt"])
                    self.assertIsNone(observed["delayedAt"])
                    self.assertEqual(recommendation(observed, 1, False, 15, due + 1)["step"], "retry")
                    self.assertEqual(recommendation(observed, 1, False, 5, due + 1)["step"], "explanation")

    def test_revisiting_the_same_family_keeps_the_new_case_available(self):
        source = dict(seq=1, stamp=0, family="A", correct=False, aided=False)
        same = dict(seq=2, stamp=86400, family="A", correct=True, aided=False)
        observed = follow_up(source, [source, same])
        self.assertEqual(observed["reviewedAt"], same["stamp"])
        self.assertIsNone(observed["transferAt"])
        self.assertEqual(recommendation(observed, 1, False, 15, 86400)["step"], "retry")
        self.assertEqual(recommendation(observed, 1, True, 15, 86400)["step"], "prerequisite")
        self.assertEqual(recommendation(observed, 2, False, 15, 86400)["step"], "representation")
        other = dict(seq=3, stamp=86401, family="B", correct=True, aided=False)
        transferred = follow_up(source, [source, same, other])
        self.assertEqual(transferred["transferAt"], other["stamp"])
        self.assertEqual(recommendation(transferred, 1, False, 15, 86401)["step"], "review")

    # La distinzione fra famiglie richiede anche il confronto didattico dei problemi.
    # https://github.com/AndreaMarro/ardesia/blob/docs/cric-launch-radar-20261202/officina-di-fisica/docs/RESEARCH-RADAR-20261202.md
    def test_transfer_and_due_need_independent_observations(self):
        def event(seq, stamp, family, correct=True, aided=False):
            return dict(seq=seq, stamp=stamp, family=family, correct=correct, aided=aided)
        day = 24 * 60 * 60
        source = event(1, 30, "A", False)
        rows = [source, event(2, 30, "A"), event(3, 32, "B", aided=True)]
        first = follow_up(source, rows)
        self.assertEqual((first["transferAt"],first["delayedAt"],first["assistedAfter"],first["due"]), (None,None,1,30+day))
        rows += [event(4,34,"B"), event(5,34+3*day-1,"C")]
        before = follow_up(source, rows)
        self.assertEqual((before["transferAt"],before["delayedAt"],before["due"]),(34,None,34+3*day))
        self.assertEqual(recommendation(before,1,False,5,before["due"]-1)["step"],"review")
        self.assertEqual(recommendation(before,1,False,15,before["due"]-1)["step"],"review")
        self.assertEqual(recommendation(before,1,False,15,before["due"])["step"],"retry")
        rows.append(event(6,34+3*day,"B",aided=True))
        familiar = follow_up(source,rows)
        self.assertEqual((familiar["reviewedAt"],familiar["delayedAt"]),(34+3*day,None))
        for minutes in (5, 15):
            for stamp in (familiar["due"], familiar["due"] + 1):
                self.assertEqual(recommendation(familiar, 1, False, minutes, stamp)["step"], "retry")
        legacy = {key: value for key, value in familiar.items() if key != "assistedCorrectAt"}
        self.assertEqual(recommendation(legacy, 1, False, 5, familiar["due"])["step"], "retry")
        # A numerical variant of B has a different item ID but the same family.
        variant = dict(event(7, familiar["due"] + 1, "B"), id="B-con-altri-dati")
        repeated = follow_up(source, [*rows, variant])
        self.assertIsNone(repeated["delayedAt"])
        self.assertEqual(recommendation(repeated, 1, False, 5, variant["stamp"])["step"], "retry")
        self.assertEqual(recommendation(familiar,1,False,5,34+4*day)["step"],"retry")
        rows += [event(7,34+3*day,"D"),event(8,35+3*day,"E",aided=True)]
        after = follow_up(source, rows)
        self.assertEqual((after["delayedAt"],after["assistedAfter"]),(34+3*day,3))
        self.assertEqual(recommendation(after, 1, False, 5, after["due"])["step"], "representation")
        self.assertIsNone(follow_up(source,[event(9,12,"Z")])["transferAt"])
        self.assertEqual(recommendation(first,1,True,5,40)["step"],"prerequisite")
        self.assertEqual(recommendation(first,2,False,15,40)["step"],"representation")
        self.assertNotEqual(recommendation(first,1,False,5,40),recommendation(first,1,False,15,40))
        fresh = follow_up(source,[source])
        self.assertEqual(recommendation(fresh,1,False,5,30+day)["step"],"retry")
        self.assertNotEqual(recommendation(fresh,1,False,15,40),recommendation(fresh,1,False,15,40,assisted=True))

    def test_transfer_reason_describes_recorded_help_without_claiming_autonomy(self):
        # The same retained rows are compatible with external help that the
        # application cannot observe. A false aided flag does not prove solitude.
        source = dict(seq=1, stamp=1000, family="A", correct=False, aided=False)
        other = dict(seq=2, stamp=1100, family="B", correct=True, aided=False)
        observed = follow_up(source, [source, other])
        self.assertEqual(observed["transferAt"], 1100)
        self.assertEqual(observed["due"], 1100 + 3 * 86400)
        for minutes in (5, 15):
            decision = recommendation(observed, 1, False, minutes, 1101)
            self.assertEqual(decision["step"], "review")
            self.assertIn("senza aiuti registrati", decision["reason"])
            self.assertNotRegex(decision["reason"], r"da solo|autonom")
        assisted = follow_up(source, [source, dict(other, aided=True)])
        self.assertIsNone(assisted["transferAt"])
        self.assertEqual(recommendation(observed, 1, False, 15, observed["due"])["step"], "retry")

    def test_prerequisite_reason_qualifies_repeated_errors_by_recorded_help(self):
        # trace counts latest answers in distinct families with aided == 0.
        # It cannot establish whether the learner received unrecorded help.
        attempts = [dict(skill="P", family=family, stamp=1000 + seq,
                         correct=False, aided=0) for seq, family in enumerate(("A", "B"))]
        mastery = trace(attempts)["P"]
        self.assertEqual((mastery["state"], mastery["wrong"]), ("da consolidare", 2))
        source = dict(seq=1, stamp=1100, family="C", correct=False, aided=False)
        observed = follow_up(source, [source])
        for minutes in (5, 15):
            decision = recommendation(observed, 1, mastery["state"] == "da consolidare", minutes, 1101)
            self.assertEqual(decision["step"], "prerequisite")
            self.assertIn("tentativi senza aiuti registrati", decision["reason"])
            self.assertNotRegex(decision["reason"], r"da solo|autonom")
        assisted_mastery = trace([dict(attempt, aided=1) for attempt in attempts])["P"]
        self.assertNotEqual(assisted_mastery["state"], "da consolidare")

    def test_every_distributed_study_question_has_a_distinct_family_and_actual_resources(self):
        rows = [r for file in (ROOT/"content").glob("*.json") if file.name!="catalog.json" for r in json.loads(file.read_text())]
        lessons = {r["id"] for r in rows if r["kind"]=="lesson"}
        drawings = {r["skill"] for r in rows if r["kind"]=="experiment"}
        questions = [r for r in rows if r["kind"]=="question" and not r.get("exam")]
        self.assertEqual((len(questions),len(lessons)),(513,56))
        categories = set()
        for q in questions:
            skill = q["skill"]
            choices = [r for r in rows if r["kind"]=="question" and r["skill"]==skill]
            selected = choose_retest(q, choices, {q["id"]}, {q["family"]})
            alternatives = {r["id"] for r in choices if not r.get("exam") and r["id"]!=q["id"] and r["family"]!=q["family"]}
            self.assertIn(selected["id"],alternatives,q["id"])
            self.assertIn(skill,drawings & lessons,q["id"])
            self.assertTrue(q["error"]["message"])
            categories.add(q["error"]["category"])
        self.assertEqual(categories,set(CATEGORIES))
        source = dict(id="A",family="A",difficulty=2)
        near = dict(id="B",family="B",difficulty=2)
        far = dict(id="C",family="C",difficulty=3)
        self.assertEqual(choose_retest(source,[far,near],set(),set()),near)
        self.assertEqual(choose_retest(source,[far,near],{"B"},{"B"}),far)
        q=questions[0]
        self.assertIsNone(choose_retest(q,[q,dict(q,id="XYZ"),dict(q,id="Q",family="nuova",exam=1)],set(),set()))
