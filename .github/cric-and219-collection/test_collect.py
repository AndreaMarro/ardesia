"""Real frozen fixture contract tests. No Node or collection on low-space host."""
from copy import deepcopy
import importlib.util
import os
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("collector",Path(__file__).with_name("collect.py"))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
repo=Path(os.environ["CRIC_BASE_REPO"]).resolve(strict=True)
class RealFixtures(unittest.TestCase):
    def test_all_20_archived_raw_contracts(self):
        seen={c:set() for c in m.GROUPS}; n=0
        for c,groups in m.GROUPS.items():
            for g in groups:
                old,src,_,proto,_=m.baseline(repo,c,g)
                raw={k:v for k,v in old.items() if k not in m.WRAPPER}
                result=m.validate(m.encode(raw),old,src,c,g,proto)
                self.assertEqual(result["changedRecordFields"],{})
                self.assertGreater(result["states"],0)
                self.assertFalse(seen[c]&set(result["sourceIds"]))
                seen[c].update(result["sourceIds"]); n+=1
        self.assertEqual(n,20)
        self.assertEqual({c:len(v) for c,v in seen.items()},m.COUNTS)
    def test_mutations_fail_closed(self):
        c,g="C3","state"; old,src,_,proto,_=m.baseline(repo,c,g)
        raw={k:v for k,v in old.items() if k not in m.WRAPPER}
        mutations=(
            ("phase",lambda x:x.pop("phase")),
            ("terminal",lambda x:x.update(terminalStatus="COMPLETED_CODE_COLLECTION_ONLY")),
            ("approval",lambda x:x.update(scientificApproval=0)),
            ("publish",lambda x:x.update(publicationAction="PUBLISH")),
            ("digest",lambda x:x.update(protocolSha256="0"*64)),
            ("source",lambda x:x.update(sourceFileSha256="0"*64)),
            ("group",lambda x:x.update(group="entropy")),
            ("probe literal",lambda x:x["numericParserProbes"][0].update(text="changed")),
            ("probe value",lambda x:x["numericParserProbes"][-1].update(value=17)),
            ("record count",lambda x:x["records"].pop()),
            ("grid count",lambda x:x["records"][0]["cases"].pop()),
            ("grid coordinate",lambda x:x["records"][0]["cases"][0].update(x=999)),
            ("version",lambda x:x["records"][0].update(sourceVersion=0)),
        )
        for label,mutate in mutations:
            candidate=deepcopy(raw); mutate(candidate)
            with self.subTest(label=label),self.assertRaises(ValueError):
                m.validate(m.encode(candidate),old,src,c,g,proto)
        with self.assertRaisesRegex(ValueError,"Duplicate JSON key"):
            m.parse(b'{"phase":"a","phase":"b"}')
    def test_negative_observation_preserved_not_promoted(self):
        c,g="C2","flow-continuity"; old,src,_,proto,_=m.baseline(repo,c,g)
        raw={k:deepcopy(v) for k,v in old.items() if k not in m.WRAPPER}
        key=raw["records"][0]["id"]; raw["records"][0]["cases"][0]["solve"]={"y":-999}
        result=m.validate(m.encode(raw),old,src,c,g,proto)
        self.assertIn("cases",result["changedRecordFields"][key])
        self.assertEqual(raw["records"][0]["cases"][0]["solve"],{"y":-999})
        self.assertNotIn("acceptedCount",result)
if __name__=="__main__": unittest.main()
