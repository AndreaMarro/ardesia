"""Pure wake admission rules for one deliberately reopened Paperclip ticket."""


TERMINAL_WAKE_STATES = frozenset({"cancelled", "completed", "failed", "skipped"})
LIVE_RUN_STATES = frozenset({"queued", "running", "scheduled_retry"})


def has_pending_wakes(diagnostics):
    """Unknown or truncated diagnostics cannot establish queue quiescence."""
    events = diagnostics.get("events")
    if diagnostics.get("truncated") is not False or not isinstance(events, list):
        return True
    wake_events = [event for event in events if event.get("kind") == "wake_request"]
    if len(wake_events) != diagnostics.get("wakeRequestCount"):
        return True
    return any(event.get("status") not in TERMINAL_WAKE_STATES for event in wake_events)


def has_live_runs(runs):
    return any(run.get("status") in LIVE_RUN_STATES for run in runs)


def is_initial_assignment_run(run, contract):
    context = run.get("contextSnapshot") or {}
    return (
        run.get("status") == "running"
        and run.get("invocationSource") == "automation"
        and run.get("triggerDetail") == "system"
        and run.get("issueId") == contract["issueId"]
        and run.get("agentId") == contract["agentId"]
        and context.get("issueId") == contract["issueId"]
        and context.get("source") == "issue.assigned_work_invariant"
        and context.get("wakeReason") == "issue_continuation_needed"
        and context.get("previousRunId") == contract["previousRunId"]
        and not context.get("retryOfRunId")
        and not context.get("retryReason")
    )
