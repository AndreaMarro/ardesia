"""Audit strutturale e caso avversario: non certifica la correttezza scientifica."""
import argparse
import collections
import hashlib
import importlib.util
import json
import statistics
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-dir', type=Path, required=True, help='C1.json–C6.json e assessment.py estratti dalla SHA del rapporto storico')
parser.add_argument('--output', type=Path, required=True, help='nuovo rapporto; il rapporto storico non viene sovrascritto')
args = parser.parse_args()
SOURCE = args.source_dir
reference = json.loads((ROOT / 'audit-evidence.json').read_text())
if args.output.resolve() == (ROOT / 'audit-evidence.json').resolve():
    parser.error('scegliere un output diverso dalla ricevuta storica')
for name, expected in reference['source_sha256'].items():
    source = SOURCE / name
    if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != expected:
        parser.error('input mancante o diverso dalla revisione osservata: ' + name)
all_items=[]; courses=[]; source_hashes={}
for path in sorted(SOURCE.glob('C[1-6].json')):
 data=json.loads(path.read_text());all_items.extend(data)
 questions=[q for q in data if q['kind']=='question']
 courses.append({'course':path.stem,'kinds':dict(collections.Counter(q['kind'] for q in data)),
  'one_block_solutions':sum(len(q['blocks'])==1 for q in questions),
  'median_solution_whitespace_tokens':statistics.median(len(' '.join(b.get('text','') for b in q['blocks']).split()) for q in questions),
  'unique_families':len(set(q['family'] for q in questions)),
  'note':'Lunghezza e numero di blocchi sono indicatori strutturali, non criteri di correttezza o qualità sufficienti.'})
 source_hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()

question_rows=[q for q in all_items if q['kind']=='question']
ids={q['id'] for q in all_items}
missing_refs=[{'id':q['id'],'reference':r} for q in all_items for r in q.get('prerequisites',[])+([q['skill']] if 'skill' in q else []) if r not in ids]

assessment_path=SOURCE/'assessment.py'
spec=importlib.util.spec_from_file_location('audited_assessment',assessment_path)
assessment=importlib.util.module_from_spec(spec);spec.loader.exec_module(assessment)
source_hashes['assessment.py']=hashlib.sha256(assessment_path.read_bytes()).hexdigest()
by_id={q['id']:q for q in all_items}
case_ids=['C4-Q003','C4-Q007','C4-Q009']
attempts=[{'skill':by_id[key]['skill'],'family':by_id[key]['family'],'correct':True,'aided':0,'stamp':100+i,'seq':i} for i,key in enumerate(case_ids)]
counterexample={'items':[{'id':key,'prompt':by_id[key]['prompt'],'answer':by_id[key]['answer']['value'],'difficulty':by_id[key]['difficulty']} for key in case_ids],
 'history':attempts,'actual_trace':assessment.trace(attempts),
 'coverage_declared_by_lesson':by_id['C4-L01']['coverage'],
 'interpretation':'Lo stato è ottenibile senza una prova di calcolo o proporzionalità nella legge di Coulomb. Non dimostra falsa risposta scientifica: mostra un limite della granularità del criterio di stabilità.'}

report={'observed_at':datetime.now(ZoneInfo('Europe/Rome')).isoformat(),
 'product_sha':'b9e34a00a3c29579478288dffd38ece37608d207',
 'scope':'6 JSON pubblicati e funzione assessment.trace; prova offline, nessuna sessione studente reale',
 'courses':courses,'totals':{'questions':len(question_rows),'items':len(all_items),'unique_families':len(set(q['family'] for q in question_rows)),'one_block_solutions':sum(len(q['blocks'])==1 for q in question_rows)},
 'missing_prerequisite_or_skill_ids':missing_refs,'adaptivity_counterexample':counterexample,'source_sha256':source_hashes,
 'scientific_full_corpus':'NOT_RUN','browser_render':'NOT_RUN','human_learner_effectiveness':'NOT_RUN'}
args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'observed_at':report['observed_at'],'totals':report['totals'],'missing_refs':len(missing_refs),'counterexample':counterexample['actual_trace']},ensure_ascii=False))
