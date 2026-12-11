"""Prepare isolated candidates from pinned copies. Never touches installed packages."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
base = ROOT / 'baseline'
# Baselines are acquired once and pinned in file-pins.json. Rebuilding the
# candidate requires no network, installed package, or historical scratch path.
for name in ['bounded_runner.py', 'model_entrypoint.py', 'pilot_profile.py',
             'delivery_contract.py', 'native_delivery_probe.py', 'input_broker.py',
             'transport_argv.py', 'inputs.zip', 'input-manifest.json',
             'source-release-receipt.json', 'root-review-targets.json', 'test_model_report.py']:
    assert (base / 'harness' / name).is_file(), 'Missing pinned baseline: ' + name
assert (base / 'handoff-v4-20261211/offline-probe-fixture.json').is_file()
shutil.copytree(base, ROOT / 'candidate', dirs_exist_ok=True)
shutil.copytree(ROOT / 'upstream', ROOT / 'candidate-upstream', dirs_exist_ok=True)

def edit(path, old, new, count=1):
    text = path.read_text()
    assert text.count(old) == count, (path, old[:80], text.count(old))
    path.write_text(text.replace(old, new))

runner = ROOT / 'candidate/harness/bounded_runner.py'
edit(runner, 'VERSION = "cric-bounded-report 4.1.0"',
     'VERSION = "cric-bounded-report 4.2.0-cache-write-candidate.1"')
edit(runner, 'def extract_usage(response):', '''MAX_SAFE_TOKEN_COUNT = (1 << 53) - 1
BASE_USAGE_KEYS = ("input_tokens", "cached_input_tokens", "output_tokens")


def aggregate_usage(rows):
    """Sum one validated receipt per response; omitted writes remain unknown."""
    total = dict.fromkeys(BASE_USAGE_KEYS, 0)
    complete_writes = bool(rows) and all("cache_write_tokens" in row for row in rows)
    if complete_writes:
        total["cache_write_tokens"] = 0
    for row in rows:
        require(all(type(row.get(key)) is int and 0 <= row[key] <= MAX_SAFE_TOKEN_COUNT
                    for key in BASE_USAGE_KEYS), "invalid aggregate token counts")
        require(row["cached_input_tokens"] <= row["input_tokens"], "cached tokens exceed input")
        if "cache_write_tokens" in row:
            value = row["cache_write_tokens"]
            require(type(value) is int and 0 <= value <= row["input_tokens"] - row["cached_input_tokens"],
                    "invalid aggregate cache-write count")
        for key in total:
            total[key] += row[key]
            require(total[key] <= MAX_SAFE_TOKEN_COUNT, "aggregate token count exceeds safe integer")
    return total


def reconcile_provider_usage(run_dir, expected_requests):
    """Re-read immutable receipts before emitting the one terminal usage event."""
    require(type(expected_requests) is int and 0 < expected_requests <= MAX_TURNS,
            "invalid dispatched request count")
    run_dir = Path(run_dir)
    expected = {f"{n:02d}-dispatch.json" for n in range(1, expected_requests + 1)}
    require({p.name for p in run_dir.glob("*-dispatch.json")} == expected,
            "dispatch census differs from usage")
    rows, response_ids = [], set()
    for n in range(1, expected_requests + 1):
        provider = parse_json((run_dir / f"{n:02d}-provider.json").read_bytes())["response"]
        saved = parse_json((run_dir / f"{n:02d}-usage.json").read_bytes())
        require(isinstance(provider, dict) and isinstance(provider.get("id"), str)
                and provider["id"].startswith("resp_") and provider["id"] not in response_ids,
                "invalid or duplicate durable provider response")
        require(provider.get("model") == MODEL and provider.get("service_tier") == "default",
                "durable provider model/tier differs")
        observed = extract_usage(provider)
        require(saved.get("billingState") == "usage_received"
                and saved.get("providerResponseId") == provider["id"]
                and saved.get("usage") == observed, "durable usage differs from provider")
        response_ids.add(provider["id"])
        rows.append(observed)
    return aggregate_usage(rows)


def extract_usage(response):''')
edit(runner, '    values = {"input_tokens": usage.get("input_tokens"), "cached_input_tokens": (usage.get("input_tokens_details") or {}).get("cached_tokens", 0), "output_tokens": usage.get("output_tokens")}\n    require(all(type(v) is int and v >= 0 for v in values.values()), "invalid provider token counts")',
'''    details = usage.get("input_tokens_details")
    if details is None:
        details = {}
    require(isinstance(details, dict), "invalid provider input token details")
    values = {"input_tokens": usage.get("input_tokens"), "cached_input_tokens": details.get("cached_tokens", 0), "output_tokens": usage.get("output_tokens")}
    require(all(type(v) is int and 0 <= v <= MAX_SAFE_TOKEN_COUNT for v in values.values()), "invalid provider token counts")''')
edit(runner, '    return values\n\n\nclass Runner:', '''    if "cache_write_tokens" in details:
        writes = details["cache_write_tokens"]
        require(type(writes) is int and 0 <= writes <= values["input_tokens"] - values["cached_input_tokens"],
                "invalid provider cache-write count")
        values["cache_write_tokens"] = writes
    return values


class Runner:''')
edit(runner, '        self.calls = 0', '        self.usage_rows = []\n        self.response_ids = set()\n        self.calls = 0')
edit(runner, '                usage = extract_usage(response)\n                require(usage["output_tokens"] <= OUTPUT_LIMITS[turn - 1], "response exceeds this request output reserve")',
'''                require(response["id"] not in self.response_ids, "duplicate provider response id")
                usage = extract_usage(response)
                require(usage["output_tokens"] <= OUTPUT_LIMITS[turn - 1], "response exceeds this request output reserve")
                total = aggregate_usage(self.usage_rows + [usage])
                immutable(self.run_dir / (f"{turn:02d}-usage.json"), {"at": stamp(), "providerResponseId": response["id"], "usage": usage, "billingState": "usage_received", "priceStatus": "native_pricing_required", "observedCostUpperUsd": str((usage["input_tokens"] * INPUT_RESERVE_RATE + usage["output_tokens"] * OUTPUT_RATE) / 1000000)})''')
edit(runner, '''            for key in self.usage:
                self.usage[key] += usage[key]
            immutable(self.run_dir / (f"{turn:02d}-usage.json"), {"at": stamp(), "providerResponseId": response["id"], "usage": usage, "billingState": "usage_received", "priceStatus": "native_pricing_required", "observedCostUpperUsd": str((usage["input_tokens"] * INPUT_RESERVE_RATE + usage["output_tokens"] * OUTPUT_RATE) / 1000000)})''',
'''            self.response_ids.add(response["id"])
            self.usage_rows.append(usage)
            self.usage = total''')
edit(runner, '''                    self.emit({"type": "turn.completed", "usage": self.usage})''',
'''                    try:
                        require(reconcile_provider_usage(self.run_dir, self.calls) == self.usage,
                                "terminal usage differs from durable provider receipts")
                    except Exception as error:
                        self.mark_unknown(self.calls, error)
                        self.emit({"type": "turn.failed", "error": {"message": "UNKNOWN_BILLING: durable usage reconciliation failed; no retry"}})
                        raise UnknownBilling("terminal usage requires reconciliation") from error
                    self.emit({"type": "turn.completed", "usage": self.usage})''')
entry = ROOT / 'candidate/harness/model_entrypoint.py'
edit(entry, 'print("cric-model-report-v4/20261211")', 'print("cric-model-report-v4.2-cache-write-candidate.1/20261211")', count=2)
edit(entry, '    total = dict(input_tokens=0, cached_input_tokens=0, output_tokens=0)', '    usage_rows = []')
edit(entry, '''        for key in total:
            total[key] += usage[key]
        cache_write = (response["usage"].get("input_tokens_details") or {}).get("cache_write_tokens")
        dc.require(cache_write is None or (type(cache_write) is int and 0 <= cache_write <= usage["input_tokens"]),
                   "invalid observed cache-write count")
        cache_writes.append(cache_write)''',
'''        usage_rows.append(usage)
        cache_writes.append(usage.get("cache_write_tokens"))''')
edit(entry, '    dc.require(len(set(ids)) == len(ids) and total == result.get("usage")',
     '    total = br.aggregate_usage(usage_rows)\n    dc.require(len(set(ids)) == len(ids) and total == result.get("usage")')

for path in [ROOT / 'candidate/adapter-utils/dist/usage-checkpoint.js',
             ROOT / 'candidate-upstream/packages/adapter-utils/src/usage-checkpoint.ts']:
    edit(path, '"cache_read_input_tokens", "cache_creation_input_tokens",',
         '"cache_write_tokens", "cache_read_input_tokens", "cache_creation_input_tokens",')

for path in [ROOT / 'candidate/adapter-codex-local/dist/server/parse.js',
             ROOT / 'candidate-upstream/packages/adapters/codex-local/src/server/parse.ts']:
    ts = path.suffix == '.ts'
    indent = '        ' if ts else '                '
    edit(path, indent + 'const cached = reported.cached_input_tokens ?? 0;',
         indent + 'const cached = reported.cached_input_tokens ?? 0;\n' +
         indent + 'const hasWrites = Object.hasOwn(reported, "cache_write_tokens");\n' +
         indent + 'delete usage.cacheWriteTokens;')
    edit(path, '&& validCount(cached) && cached <= reported.input_tokens;',
         '&& validCount(cached) && cached <= reported.input_tokens\n' + indent +
         '  && (!hasWrites || (validCount(reported.cache_write_tokens)\n' + indent +
         '    && reported.cache_write_tokens <= reported.input_tokens - cached));')
    offset = '          ' if ts else '                    '
    edit(path, offset + 'usageReported = true;',
         offset + 'if (hasWrites) usage.cacheWriteTokens = reported.cache_write_tokens' + (' as number;' if ts else ';') + '\n' + offset + 'usageReported = true;')
    if ts:
        edit(path, '  const usage = {', '''  const usage: {
    inputTokens: number;
    cachedInputTokens: number;
    outputTokens: number;
    cacheWriteTokens?: number;
  } = {''')

edit(ROOT / 'candidate/adapter-codex-local/dist/server/parse.d.ts',
     '        outputTokens: number;', '        outputTokens: number;\n        cacheWriteTokens?: number;', count=2)
test = ROOT / 'candidate/harness/test_model_report.py'
edit(test, 'dict(input_tokens=300, cached_input_tokens=30, output_tokens=120))',
     'dict(input_tokens=300, cached_input_tokens=30, output_tokens=120, cache_write_tokens=60))')
edit(test, '"cric-model-report-v4/20261211"', '"cric-model-report-v4.2-cache-write-candidate.1/20261211"')
print('Isolated candidates prepared; no installation, binding authorization, network, or ledger action.')
