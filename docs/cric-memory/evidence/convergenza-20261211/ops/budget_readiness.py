"""Read native budget exposure; raw accounting health is diagnostic, not admission.

Recorded 2026-12-11 Europe/Rome. This check is not an atomic reservation.
Paperclip must still admit every run through its existing wakeup endpoint.
"""
from decimal import Decimal, InvalidOperation

def budget_readiness(policies, company_id, project_id, agent_id=None,
                     pilot_cents="5", uncertainty_cents="113.3"):
    scopes = {("company", company_id), ("project", project_id)}
    if agent_id:
        scopes.add(("agent", agent_id))
    selected = [p for p in policies if (p.get("scopeType"), p.get("scopeId")) in scopes]
    reasons = []
    if {(p.get("scopeType"), p.get("scopeId")) for p in selected} != scopes:
        reasons.append("required native budget scope unavailable")
    for p in selected:
        name = p.get("scopeType", "unknown")
        if p.get("status") != "ok" or p.get("paused") is not False:
            reasons.append(name + ": native policy not ready")
        if p.get("hardStopEnabled") is not True or p.get("isActive") is not True:
            reasons.append(name + ": active hard stop required")
        if p.get("unpricedUsagePolicy") != "block" or p.get("unpricedEventCount") != 0:
            reasons.append(name + ": effective unpriced policy blocks")
        try:
            remaining = Decimal(str(p["remainingAmount"]))
            held = Decimal(str(p.get("reservationCents", "0")))
            required = Decimal(pilot_cents)
            if name in ("company", "project"):
                required += Decimal(uncertainty_cents)
            if not all(x.is_finite() and x >= 0 for x in (remaining, held, required)):
                raise InvalidOperation
            if remaining - held < required:
                reasons.append(name + ": headroom insufficient after uncertainty allowance")
        except (KeyError, ValueError, TypeError, InvalidOperation):
            reasons.append(name + ": monetary exposure unavailable")
    return {"ready": not reasons, "reasons": reasons,
            "nativeAdmissionStillRequired": True,
            "historicalUncertaintyAllowanceCents": uncertainty_cents,
            "pilotMaximumCents": pilot_cents}
