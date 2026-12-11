"""Recognize installed codex_local transport syntax; never interpret it as a prompt.

Read from adapter 2026.1207.0 on 2026-12-11. Model, files and tool capabilities
still come only from the reviewed package. No shell, profile or environment is set.
"""
from __future__ import annotations

import json
import re


def transport_mode(argv, run_id=None):
    if argv == ["--version"]:
        return "version"
    if argv == ["--deliver-existing"]:
        return "delivery"
    if argv == []:
        return "model"
    if (len(argv) > 64 or any(not isinstance(x, str) for x in argv)
            or sum(len(x) for x in argv) > 32768):
        raise ValueError("unsupported adapter argument bounds")
    args = list(argv)
    # execute.js prepends these four non-secret shell-policy entries. The
    # bounded API worker ignores them, never changing its own environment.
    prefix = ["-c", "features.shell_snapshot=false", "-c", 'shell_environment_policy.inherit="all"',
              "-c", "shell_environment_policy.ignore_default_excludes=true", "-c"]
    if args[:len(prefix)] == prefix:
        if len(args) <= len(prefix) or not args[len(prefix)].startswith("shell_environment_policy.include_only="):
            raise ValueError("unsupported shell policy transport")
        try:
            names = json.loads(args[len(prefix)].split("=", 1)[1])
        except (ValueError, IndexError) as error:
            raise ValueError("invalid environment-name transport") from error
        if (not isinstance(names, list) or len(names) > 256 or
                any(not isinstance(n, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,127}", n) for n in names)):
            raise ValueError("invalid environment-name transport")
        args = args[len(prefix) + 1:]
    # Optional installed observability branch. Only this run's generated profile
    # is recognized; it is not loaded or passed to another executable.
    if args[:1] == ["--profile"]:
        if (not isinstance(run_id, str) or len(args) < 2 or
                args[1] != "paperclip-observability-" + run_id):
            raise ValueError("foreign observability profile")
        args = args[2:]
    disabled_otel = ["-c", 'otel.exporter="none"', "-c", 'otel.trace_exporter="none"',
                     "-c", 'otel.metrics_exporter="none"']
    if args[:len(disabled_otel)] == disabled_otel:
        args = args[len(disabled_otel):]
    expected = ["exec", "--json", "-c", 'sandbox_mode="workspace-write"',
                "-c", "sandbox_workspace_write.network_access=true"]
    if args[:len(expected)] != expected:
        raise ValueError("unsupported codex_local execution transport")
    args = args[len(expected):]
    if args[:1] == ["--skip-git-repo-check"]:
        args = args[1:]
    if args != ["--model", "gpt-6-luna", "-c", 'model_reasoning_effort="medium"', "-"]:
        raise ValueError("unsupported model, resume, prompt or extra-argument transport")
    return "model"
