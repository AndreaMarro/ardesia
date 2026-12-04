"""Verifica il verbale F5 e gli allegati nel tree Git indicato."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ref', default='HEAD')
args = parser.parse_args()
here = Path(__file__).resolve().parents[1]
repo = Path(subprocess.check_output(['git', '-C', here, 'rev-parse', '--show-toplevel'], text=True).strip())
directory = here.relative_to(repo).as_posix()
def git(*command):
    return subprocess.check_output(['git', '-C', repo, *command])
def raw(name):
    return git('show', f'{args.ref}:{directory}/{name}')
def record(name):
    return json.loads(raw(name))
def check(value, reason):
    if not value:
        raise ValueError(reason)
def engines(rows, key):
    return {entry[key] for entry in rows} == {'chromium','webkit'} and len(rows) == 2

canonical = record('regia/canone-integrato.json')
head, merged, tree = [canonical[k] for k in ('head','product','tree')]
check(all(re.fullmatch('[a-f0-9]{40}', s) for s in (head,merged,tree)), 'SHA F5')
check(canonical['parents'] == [canonical['base'],head] and head != merged, 'genitori merge prodotto')
check(canonical['pullRequest']['state'] == 'MERGED' and canonical['pullRequest']['number'] == 384, 'integrazione ordinaria')
base = record('lezione/prima/lezione-prima.json')
check(base['sha']==canonical['base'] and engines(base['sessions'],'browser'), 'baseline')
check(all(float(entry['recipientBefore']['density'])==250 and len(entry['recopied'])==2 for entry in base['sessions']), 'controesempio baseline')
for stage, sha in [('head',head),('merge',merged)]:
    lesson=record(f'lezione/{stage}/lezione.json')
    check((lesson['sha'],lesson['tree'],lesson['checkoutClean'],lesson['humanParticipants'])==(sha,tree,True,0), 'lezione '+stage)
    check(engines(lesson['sessions'],'browser'), 'motori '+stage)
    for entry in lesson['sessions']:
        check(entry['actionsAfterExampleSearch']<=2 and entry['actionsAfterSavedSearch']<=2, 'gesti dalla ricerca')
        check(entry['newCase']['x']==900 and entry['newCase']['view']=='diagram' and entry['newCase']['volume']==450, 'caso 900')
        check('405 cm³' in entry['newCase']['readings'] and '45 cm³' in entry['newCase']['readings'], 'volumi 900')
        check(entry['oldCaseAfterReload']['x']==800 and '360 cm³' in entry['oldCaseAfterReload']['readings'] and '90 cm³' in entry['oldCaseAfterReload']['readings'], 'caso 800')
        check(entry['retry']['sameDelivery'] and entry['retry']['sameRequestId'] and entry['retry']['visibleSentReceipts']==1, 'reinvio')
        check(entry['access']=={'foreign':404,'courseRevoked':403,'deliveryWithdrawn':404} and not entry['shared']['privateTitlesOrNotesInAPI'] and entry['shared']['nativeValuesCopied']==0, 'diritti e privato')
    sheets=record(f'lezione/{stage}/carte.json')
    check(set(sheets)=={'E007-v1','Caso-800','Caso-900'}, '3 dispense')
    for card in sheets.values():
        check(card['status']=='PASS' and card['beforePoppler']['pages']==card['afterPoppler']['pages']==1, 'apertura della copia')
        check(all(card['afterPoppler']['quantities'].values()) and {mark['type'] for mark in card['afterPoppler']['markup']}=={'Ink','FreeText'}, 'testo e annotazioni')
        for label, digest in [('source','originalSHA256'),('annotated','annotatedSHA256')]:
            check(sha256(raw(f'lezione/{stage}/'+card[label])).hexdigest()==card[digest], 'impronta foglio A4')
    core=record(f'core/{stage}/ricevuta-core.json')
    check(core['sha']==sha and core['modificheLocaliProdotto']==[], 'checkout Core')
    events={e['evento']:e for e in core['eventi']}
    ack=events['conferma HTTP autentica trattenuta e connessione chiusa']
    check(ack['righeCorePrimaDelReinvio']==1 and ack['httpCore']==200, 'ACK autentico')
    retry=events['quattro reinvii concorrenti']
    check(retry['ricevuteDistinte']==1 and retry['stessaConferma'], 'unicità su quattro reinvii')
    invalid=events['revoca corso e sostituzione edizione nel solo archivio sintetico']
    check(invalid['revocaCorso']==403 and invalid['cambioEdizione']==409 and events['nuova login e riapertura archivio']['stessoDocumento'], 'diritti, edizione e persistenza')
    for filename in ['lezione-e-ricevuta','ricevute-core','dopo-ricarica']:
        review=record(f'review/{stage}/{filename}.json')
        check((review['sha'], review['tree'])==(sha,tree) and not review['differenzeLocali'] and engines(review['profili'],'motore'), 'controprova '+filename)
        if filename=='dopo-ricarica':
            check(all(r['unica'] and r['conteggioCore']==1 for r in review['profili']), 'ACK e ricarica indipendenti')
    for condition in ['limite-storage','limite-digest']:
        limits=record(f'review/{stage}/{condition}.json')
        check(limits['sha']==sha and limits['tree']==tree and len(limits['profili'])==4, 'dispositivo '+condition)
        check(all(r['unica'] and r['conteggioCore']==1 for r in limits['profili']), 'unicità su dispositivo limitato')
    mcp=record(f'interop/{stage}/mcp.json')
    check((mcp['sha'],mcp['tree'],mcp['esito'],mcp['providerChiamati'])==(sha,tree,'PASS',0), 'MCP')
    check({(p['motore'],p['modo']) for p in mcp['motori']}=={(engine,mode) for engine in ('chromium','webkit') for mode in ('widget','testo')}, 'matrice MCP')
    check(all(p['alBanco']==p['reloadDopoArrestoHost'] and p['ricopiature']==0 and p['registriCoreInvariati'] for p in mcp['motori']), 'indisponibilità')
    gates=record(f'regia/{stage}/gate-locali.json')
    check(gates['sha']==sha and gates['tree']==tree and len(gates['gates'])==6 and all(not g['exit'] for g in gates['gates']), 'gate locali')
    profile=record(f'regia/{stage}/confine-scientifico.json')
    check(profile['sha']==sha and profile['prima']==profile['dopo']=={'file':421,'sha256':'1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba'}
          and not profile['cambiContenutiEdizioni'] and not profile['cambiNellImpronta'], 'profilo scientifico firmato F4')
    editions=record(f'regia/{stage}/ricevuta-editoriale.json')
    check(editions['prodotto']==sha and len(editions['editor'])==len(editions['lettore'])==len(editions['carta'])==6 and not editions['erroriBrowser'] and editions['ruoli']['lettoreAccedeAEditor']==403, 'gate edizioni')
public=record('regia/pubblico-uscita.json')
check(public['healthBefore']==public['healthAfter'] and public['healthAfter']['commit']==canonical['served'], 'dominio')
check(all(public['guestGET'][f'/api/course/C{i}']['mode']=='verifica' for i in range(1,7)), 'offerte')
pr_ci, push_ci = record('regia/ci-pr.json'), record('regia/ci-push.json')
check(pr_ci['sha']==head and push_ci['sha']==merged, 'CI sulle due SHA')
check(len(pr_ci['jobs'])>=20 and all(j['state']=='SUCCESS' or (j['name']=='CodeRabbit' and j['state']=='SKIPPED') for j in pr_ci['jobs']), 'CI della PR')
workflows = push_ci['workflows']
check({r['name'] for r in workflows} >= {'Cric corpus engineering','Officina di Fisica'}, 'entrambi i workflow di prodotto')
check(all(r['headSha']==merged and r['status']=='completed' and r['conclusion']=='success' and r['jobs']
          and all(j['conclusion']=='success' for j in r['jobs']) for r in workflows), 'CI terminale sul push')

manifest=record('regia/sha256.json')
listed=set(manifest)
paths={p.decode()[len(directory)+1:] for p in git('ls-tree','-r','--name-only','-z',args.ref,'--',directory).split(b'\0') if p}
check(listed==paths-{'regia/sha256.json'},'insieme degli allegati congelati')
for name, digest in manifest.items():
    check(sha256(raw(name)).hexdigest()==digest,'impronta '+name)
print(f'F5: due SHA, due browser, due casi, due lettori PDF, due percorsi MCP, dieci gruppi HTTP e {len(manifest)} file verificati.')
