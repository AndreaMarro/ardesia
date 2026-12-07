"""The review map must reach real resources without inventing full coverage."""

from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from tools import review_catalog


ROOT = Path(__file__).resolve().parents[1]


def flatten(catalog):
    for section in catalog["sections"]:
        for item in section["items"]:
            yield item
            yield from item.get("children", {}).get("items", [])


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])


class ReviewCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = review_catalog.build_catalog()
        cls.items = list(flatten(cls.catalog))
        cls.native = [r for r in cls.items if r["id"].startswith("native:")]

    def test_committed_projection_is_current_and_sources_are_fingerprinted(self):
        self.assertEqual(json.loads(review_catalog.OUTPUT.read_text()), self.catalog)
        for item in self.catalog["sources"]:
            path = ROOT.parent / item["path"]
            self.assertTrue(path.is_file(), item["path"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["sha256"])
        encoded = json.dumps(self.catalog["sources"], sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(self.catalog["sourceFingerprint"], hashlib.sha256(encoded).hexdigest())

    def test_inventory_matches_native_published_loader_not_just_files(self):
        from server import store

        with tempfile.TemporaryDirectory(prefix="review-catalog-") as temporary:
            with patch.object(store, "DATA", Path(temporary)), patch.dict(os.environ, {"ASTRA_HOSTED": "0"}):
                store.initialize()
                with store.connect(readonly=True) as db:
                    published = store.published(db)
        live = {r["id"]: r for r in published if r["kind"] != "course"}
        self.assertEqual({r["resourceId"] for r in self.native}, set(live))
        self.assertEqual(len(live), 985)
        for item in self.native:
            record = live[item["resourceId"]]
            self.assertEqual(item["title"], record["title"])
            self.assertEqual(item["resourceVersion"], record["version"])
            self.assertEqual(item["courseId"], record["course"])
        self.assertEqual(self.catalog["counts"]["nativeKinds"], dict(Counter(r["kind"] for r in live.values())))
        for cid in ("C1", "C2", "C3", "C4", "C5", "C6"):
            actual = sum(not r.get("exam") for r in store.in_course(published, cid))
            self.assertEqual(self.catalog["counts"]["nativeCourseVisibleItems"][cid], actual)
        self.assertEqual(self.catalog["counts"]["nativeCourseVisibleItems"]["C6"], 892)

    def test_stable_ids_and_reuse_do_not_duplicate_the_native_denominator(self):
        ids = [r["id"] for r in self.items]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.catalog["counts"]["nativeResourcesUnique"], len(self.native))
        self.assertEqual(len([r for r in self.native if "C6" in r["courseIds"]]), 985)
        own_c6 = [r for r in self.native if r["courseId"] == "C6"]
        self.assertEqual(len(own_c6), 125)
        for card in (r for r in self.items if r["kind"] == "course"):
            children = card["children"]
            self.assertEqual(children["count"], len(children["items"]))
            self.assertTrue(all(r["courseId"] == card["courseId"] for r in children["items"]))
            self.assertNotIn("completed", children)
            self.assertNotIn("seen", children)
        for item in self.items:
            for key in ("id", "title", "description", "goal", "url", "kind", "source"):
                self.assertIsInstance(item[key], str)
                self.assertTrue(item[key].strip(), (item["id"], key))
            self.assertIn(item["availability"], {"available", "draft", "idea"})
            self.assertIs(type(item["quick"]), bool)

    def test_methods_and_sealed_exam_questions_use_reachable_workflows(self):
        exam = [r for r in self.native if "exam" in r]
        self.assertEqual(len(exam), 93)
        self.assertEqual(Counter(r["exam"] for r in exam), {1: 31, 2: 31, 3: 31})
        for number in (1, 2, 3):
            self.assertEqual({r["position"] for r in exam if r["exam"] == number}, set(range(1, 32)))
        for item in exam:
            self.assertEqual(item["url"], "/download/C6/simulazioni")
            self.assertEqual(item["containerId"], "download:C6-simulazioni")
            self.assertEqual(item["navigation"], "contained")
            self.assertEqual(item["practiceUrl"], "/#allenamento/C6")
            self.assertNotIn("#materiale/", item["url"])
        methods = [r for r in self.native if r["kind"] == "method"]
        self.assertEqual(len(methods), 10)
        for item in methods:
            self.assertEqual(item["url"], f"/#corso/{item['courseId']}/metodo/{item['resourceId']}")
        for item in self.native:
            if item["kind"] in ("bench", "experiment"):
                self.assertEqual(item["url"], "/#banco/" + item["resourceId"])
            elif item["kind"] == "lab":
                self.assertEqual(item["url"], f"/#lab/{item['resourceId']}/{item['courseId']}")

    def test_quick_mode_has_concrete_samples_without_claiming_course_completion(self):
        quick = [r for r in self.items if r["quick"]]
        self.assertLessEqual(len(quick), 20)
        samples = [r for r in quick if r["id"].startswith("native:")]
        self.assertEqual(Counter(r["courseId"] for r in samples), {f"C{i}": 1 for i in range(1, 7)})
        self.assertTrue(all("exam" not in r and "children" not in r for r in samples))
        self.assertEqual(len([r for r in quick if r["kind"] == "pdf"]), 1)
        self.assertEqual(len([r for r in quick if r["id"].startswith("draft:r12-")]), 2)
        self.assertEqual(len([r for r in quick if r["id"].startswith("corpus:")]), 1)

    def test_editorial_lazy_dataset_covers_every_actual_draft_record(self):
        dataset = next(r for r in self.items if r["id"] == "corpus:all")
        child = dataset["children"]
        index = json.loads((ROOT / "preview/corpus/catalog.json").read_text())
        self.assertEqual(child["sourceUrl"], "/corpus-revisione/catalog.json")
        self.assertEqual(child["recordsPath"], "records")
        self.assertEqual(child["count"], len(index["records"]))
        ids = {r["id"] for r in index["records"]}
        self.assertEqual(len(ids), 4913)
        self.assertTrue(all(r["status"] == "DRAFT" for r in index["records"]))
        present = set()
        for course in index["courses"]:
            payload = json.loads((ROOT / "preview/corpus" / course["path"]).read_text())
            present.update(r["record"]["id"] for r in payload["records"])
        self.assertEqual(ids, present)
        for record in index["records"]:
            url = child["urlTemplate"].format(**record)
            split = urlsplit(url)
            self.assertEqual(split.path, "/corpus-revisione/")
            self.assertEqual(parse_qs(split.query), {"course": [record["course"]], "id": [record["id"]]})
        self.assertEqual(dataset["availability"], "draft")
        self.assertEqual(child["availability"], "draft")

    def test_downloads_and_review_materials_exist_with_separate_status(self):
        from tools.review_assets import review_asset

        downloads = [r for r in self.items if r["id"].startswith("download:")]
        self.assertEqual(len(downloads), 13)
        for item in downloads:
            self.assertEqual(item["navigation"], "download")
            self.assertEqual(item["access"], "course-entitlement")
            _, _, cid, book = item["url"].split("/")
            self.assertTrue((ROOT / "materials" / f"{cid}-{book}.pdf").is_file(), item["id"])
        candidates = [r for r in self.items if r["id"].startswith(("draft:", "recovered:"))]
        self.assertEqual(len(candidates), 7)
        for item in candidates:
            self.assertEqual(item["availability"], "draft")
            asset = review_asset(urlsplit(item["url"]).path)
            self.assertIsNotNone(asset, item["url"])
            self.assertTrue(asset.is_file())

    def test_reserved_author_capabilities_are_explanations_not_reviewer_actions(self):
        for item in self.items:
            route = urlsplit(item["url"]).fragment
            self.assertFalse(route.startswith(("autore", "amministrazione", "edizioni", "acquisto")), item["id"])
        reserved = next(r for r in self.items if r["id"] == "scope:author")
        self.assertEqual(reserved["access"], "author-only")
        self.assertEqual(reserved["navigation"], "reference")
        self.assertFalse(reserved["countsAsResource"])
        for item in self.items:
            if item["availability"] == "idea":
                self.assertEqual(item["navigation"], "reference")
                self.assertFalse(item["countsAsResource"])

    def test_guide_matches_source_and_all_local_section_links_resolve(self):
        markdown = review_catalog.GUIDE_MD.read_text()
        html = review_catalog.GUIDE_HTML.read_text()
        self.assertEqual(review_catalog.guide_html(markdown), html)
        document = Links()
        document.feed(html)
        anchors = [link[1:] for link in document.hrefs if link.startswith("#")]
        anchors += [urlsplit(item["url"]).fragment for item in self.items
                    if urlsplit(item["url"]).path == "/daiana/guida-rapida.html"]
        self.assertTrue(set(anchors) <= document.ids)
        for phrase in ("salvato online", "da inviare", "Da riprendere", "Ho guardato", "Ho provato",
                       "finestra stretta", "codice personale", "Daiana ha già svolto"):
            self.assertIn(phrase, markdown)
        self.assertNotRegex(html, r"href=[\"'](?:javascript|data):")
        self.assertNotIn("{#", html)


if __name__ == "__main__":
    unittest.main()
