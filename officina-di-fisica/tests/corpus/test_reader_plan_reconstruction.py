"""Verify the reconstructed reader-only dependency; not the historical full plan.

No authority is granted by this reconstruction: the existing reader verifier
must still recompute the full exact mathematical report and verify all evidence.
"""
import json
import unittest
from pathlib import Path
from tools.corpus_engineering.pipeline import git_bytes, sha

APP=Path(__file__).resolve().parents[2]
BASE=APP/'editorial/reviews/renewal-readers-179-cb9-20261127'
PLAN=APP/'editorial/reviews/renewal-240-927-inventory-20261126/plan.json'
REF='cf3d8774ea4eb2f5287b7d7b890d9be0bf8bc8bc'

class ReaderPlanReconstruction(unittest.TestCase):
    def test_exact_reader_group_dependency(self):
        plan=json.loads(PLAN.read_bytes())
        self.assertEqual(plan['sourceRegistryCommit'],REF)
        raw=git_bytes(APP.parent,REF,'officina-di-fisica/editorial/batches/registry.json')
        from hashlib import sha1
        self.assertEqual(sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),
                         plan['sourceRegistryGitBlob'])
        registry={row['id']:row for row in json.loads(raw)['activityBatches']}
        blueprint=(BASE/'reader-blueprint.json').read_bytes()
        self.assertEqual(sha1(b'blob '+str(len(blueprint)).encode()+b'\0'+blueprint).hexdigest(),
                         plan['sourceBlueprintGitBlob'])
        wanted={row['id'] for row in json.loads(blueprint)['records']}
        self.assertEqual(len(wanted),179)
        groups=plan['groups']; files={f.name.removesuffix('-math-only.json'):f for f in BASE.glob('*-math-only.json')}
        self.assertEqual(len(groups),33)
        self.assertEqual(set(files),{g['batchId'] for g in groups})
        all_ids=[];selected=[]
        for group in groups:
            key=group['batchId'];spec=registry[key];frozen=json.loads(files[key].read_bytes())
            self.assertEqual(group['class'],'IMMUTABLE_MATH_SOURCE_PLUS_ACTUAL_READER_RENEWAL_PLAN')
            self.assertEqual(group['activityIds'],spec['activityIds'])
            self.assertEqual(group['verifier'],spec['verifier'])
            self.assertEqual(group.get('revisionPackage'),spec.get('revisionPackage'))
            self.assertEqual(frozen['batch'],key)
            self.assertEqual(set(group['activityIds']),{r['id'] for r in frozen['mathematicalSourceReport']['records']})
            self.assertEqual(set(group['activityIds']) & wanted,{r['id'] for r in frozen['selectedReaderRecords']})
            module='tools/corpus_engineering/'+group['verifier']+'.py'
            self.assertEqual(sha((APP/module).read_bytes()),frozen['dependencies'][module])
            if spec.get('revisionPackage'):
                for suffix in ('.json','-bindings.json'):
                    name=spec['revisionPackage']+suffix
                    self.assertEqual((BASE/'canonical-package-inputs'/name).read_bytes(),
                                     git_bytes(APP.parent,REF,'officina-di-fisica/editorial/batches/'+name))
            all_ids.extend(group['activityIds'])
            selected.extend(r['id'] for r in frozen['selectedReaderRecords'])
        self.assertEqual((len(all_ids),len(set(all_ids))), (189,189))
        self.assertEqual((len(selected),len(set(selected))), (179,179))
        self.assertEqual(set(selected),wanted)
