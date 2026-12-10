"""Pure boundary for voluntary external-study reports.

No provider scraper, network request, persistence, or mastery calculation lives here.
The host must authenticate/authorize the learner and persist accepted signals in its
existing store. A self-report is never inserted as an observed native quiz attempt.
"""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import re


PROVIDERS = {
    "notebook": ("notebook.google.com", "notebooklm.google.com"),
    "alpha_test": ("alphatest.it",),
    "testbusters": ("testbusters.it",),
    "personal_material": (),
}
FIELDS = {
    "schemaVersion", "reportId", "provider", "sourceUrl", "sourceItemId",
    "sourceVersion", "occurredAt", "course", "skill", "outcome", "aided",
    "originalResponse", "note", "confirmed",
}
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{7,127}\Z")
OPTIONAL_TEXT_LIMITS = {"sourceItemId": 160, "sourceVersion": 120,
                        "originalResponse": 600, "note": 600}


class InvalidSignal(ValueError):
    """The report cannot be accepted as supplied."""


class SignalConflict(ValueError):
    """A previously used report ID now carries different content."""


def _text(value, label, maximum):
    if not isinstance(value, str) or len(value) > maximum:
        raise InvalidSignal(f"{label}: testo non valido o troppo lungo.")
    if any(ord(c) < 32 and c not in "\n\t" for c in value):
        raise InvalidSignal(f"{label}: caratteri di controllo non ammessi.")
    return value.strip()


def normalize_report(payload, *, authenticated_user_id, allowed_skills, now, normalize_source_url):
    """Validate and preserve a learner report without granting learning credit.

    allowed_skills is a server-derived {course: set(skill IDs)} projection of the
    learner's current entitlements and published lessons. Never use client claims
    to populate it. now is an aware UTC datetime supplied by the host.
    """
    if not isinstance(payload, dict) or set(payload) - FIELDS:
        raise InvalidSignal("Campi della segnalazione sconosciuti.")
    if not isinstance(authenticated_user_id, str) or not authenticated_user_id:
        raise InvalidSignal("Utente autenticato mancante.")
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise InvalidSignal("Orario del servizio non valido.")
    if type(payload.get("schemaVersion")) is not int or payload["schemaVersion"] != 1:
        raise InvalidSignal("Versione della segnalazione non supportata.")
    if payload.get("confirmed") is not True:
        raise InvalidSignal("Conferma volontariamente la segnalazione prima di salvarla.")
    report_id = payload.get("reportId")
    if not isinstance(report_id, str) or not KEY.fullmatch(report_id):
        raise InvalidSignal("Identificatore della segnalazione non valido.")
    provider = payload.get("provider")
    if not isinstance(provider, str) or provider not in PROVIDERS:
        raise InvalidSignal("Fonte non supportata.")
    course, skill = payload.get("course"), payload.get("skill")
    if not isinstance(course, str) or not isinstance(skill, str) or skill not in allowed_skills.get(course, set()):
        raise InvalidSignal("Competenza o accesso al percorso non disponibile.")
    outcome = payload.get("outcome")
    if not isinstance(outcome, str) or outcome not in {"incorrect", "uncertain", "correct"}:
        raise InvalidSignal("Indica un esito valido.")
    aided = payload.get("aided")
    if aided is not None and type(aided) is not bool:
        raise InvalidSignal("Gli aiuti possono essere presenti, assenti o non noti.")
    raw_time = payload.get("occurredAt")
    if not isinstance(raw_time, str):
        raise InvalidSignal("Data del tentativo mancante.")
    try:
        stamp = datetime.fromisoformat(raw_time.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InvalidSignal("Data del tentativo non valida.") from exc
    if stamp.tzinfo is None or stamp > now or stamp.year < 2000:
        raise InvalidSignal("Usa una data già trascorsa con fuso orario.")
    optional = {}
    for field, limit in OPTIONAL_TEXT_LIMITS.items():
        value = payload.get(field)
        cleaned = None if value is None else _text(value, field, limit)
        optional[field] = value if field == "originalResponse" else cleaned
    normalized = {
        "schemaVersion": 1,
        "reportId": report_id,
        "provider": provider,
        "sourceUrl": normalize_source_url(payload.get("sourceUrl"), provider),
        "occurredAt": stamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "course": course, "skill": skill, "outcome": outcome, "aided": aided,
        **optional,
    }
    body = json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    identity = json.dumps(["external-report-v1", authenticated_user_id, provider, report_id], separators=(",", ":"))
    return {
        **normalized,
        "eventId": "external:" + sha256(identity.encode()).hexdigest(),
        "contentHash": sha256(body.encode()).hexdigest(),
        "evidence": {"origin": "learner_report", "confirmedByLearner": True,
                     "verifiedCorrectness": None, "masteryEligible": False,
                     "transferEligible": False, "delayedTransferEligible": False},
        "next": {"kind": "native_diagnostic", "course": course, "skill": skill,
                 "reason": "La segnalazione orienta il recupero; un nostro quesito originale permetterà di osservare il ragionamento."},
    }


def deduplicate_reports(reports, existing_hashes):
    """Return new reports and duplicate IDs; never silently overwrite an old report.

    existing_hashes comes from the same authorized host store, scoped to the current
    learner. No in-memory result here is a persistent ledger or a revocation system.
    """
    observed = dict(existing_hashes)
    accepted, duplicates = [], []
    for report in reports:
        key, value = report["eventId"], report["contentHash"]
        if key in observed:
            if observed[key] != value:
                raise SignalConflict("Una segnalazione con lo stesso identificatore contiene dati diversi.")
            duplicates.append(key)
        else:
            observed[key] = value
            accepted.append(report)
    return accepted, duplicates
