"""Adapt only the explicit runtime target and disposable learner grant fixture."""
from __future__ import annotations


def adapt_protocol(raw: str, spec: dict, old: str, new: str, helper: str) -> str:
    if raw.count(old) != spec["expectedProfileLiteralChanges"]:
        raise ValueError("Unexpected target-profile literal count")
    result = raw.replace(old, new)
    marker = spec["fixture"]["after"]
    if result.count(marker) != 1:
        raise ValueError("Synthetic-identity fixture marker is not unique")
    result = result.replace(marker, marker + "\n" + spec["fixture"]["call"], 1)
    return result + "\n" + helper

