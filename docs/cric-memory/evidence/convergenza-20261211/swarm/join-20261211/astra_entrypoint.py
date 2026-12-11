"""Astra starts only on the exact eight-report candidate reviewed by root.

This separate entrypoint leaves all eight existing worker runners immutable.
It does not create approval; the root coordinator records its own review.
"""
import datetime as dt
from pathlib import Path
import sys

import swarm_runner as sr

BASE=Path(__file__).resolve().parent


def validate_review(approval,config,manifest,selection_raw):
    sr.require(approval.get('schema')=='cric.astra-join-review.v1' and approval.get('decision')=='approved_for_synthesis','root synthesis review not approved')
    sr.require(approval.get('reviewer')=='Astra / root' and approval.get('full_reports_reviewed')==8,'independent root review missing')
    when=dt.datetime.fromisoformat(approval['observed_at'])
    sr.require(when.tzinfo is not None,'root review is undated')
    sr.require(approval.get('manifest_sha256')==config['manifest_sha256'] and approval.get('selection_sha256')==sr.sha(selection_raw),'root reviewed a different candidate')
    records=manifest['provenance']['review/astra-join.txt']['source_records']
    sr.require(len(records)==8 and len({r['run_id'] for r in records})==8,'eight independent report IDs required')
    recovered=[{'run_id':r['run_id'],'report_sha256':r['sha256'],'coordinator_recovery_sha256':r['coordinator_recovery_sha256']} for r in records if r['native_status']=='failed']
    sr.require(sorted(approval.get('recovered_reports',[]),key=lambda r:r['run_id'])==sorted(recovered,key=lambda r:r['run_id']),'recovered report review mismatch')
    sr.require(all(when>=dt.datetime.fromisoformat(r['report_observed_at']) for r in records),'root review predates a report')
    return True


def main():
    if '--version' in sys.argv or '--help' in sys.argv:return sr.main()
    sr.require(len(sys.argv)>1 and sys.argv[1]=='astra-synthesis','fixed Astra role required')
    config=sr.parse_json((BASE/'astra-synthesis/live-config.json').read_bytes())
    manifest_raw=Path(config['manifest']).read_bytes()
    sr.require(sr.sha(manifest_raw)==config['manifest_sha256'],'join manifest changed')
    manifest=sr.parse_json(manifest_raw)
    approval=sr.parse_json((BASE/'root-join-review.json').read_bytes())
    validate_review(approval,config,manifest,(BASE/'join-selection.json').read_bytes())
    return sr.main()


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as error:
        print('CRIC Astra join stopped: '+type(error).__name__+': '+str(error)[:250],file=sys.stderr)
        raise SystemExit(1)
