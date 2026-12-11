#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Single zero-inference Paperclip catalog and cache-patch preflight."""
import datetime as dt
import hashlib
import http.client
import json
import os
from pathlib import Path
import ssl
import sys
import uuid

from transport_argv import transport_mode


HERE = Path(__file__).resolve().parent
MODELS = ("gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-sol", "gpt-6-luna")


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def once(path, data):
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def get_json(connection, path, headers):
    try:
        connection.request("GET", path, headers=headers)
        reply = connection.getresponse()
        raw = reply.read(4_000_001)
        require(len(raw) < 4_000_001, "oversize response")
        return reply.status, json.loads(raw), reply.getheader("x-request-id")
    finally:
        connection.close()


def main():
    if sys.argv[1:] == ["--version"]:
        print("cric-native-catalog-probe/20261211.1")
        return
    run_id = os.environ.get("PAPERCLIP_RUN_ID", "")
    require(str(uuid.UUID(run_id)) == run_id, "missing native run identity")
    require(transport_mode(sys.argv[1:], run_id) == "model" and sys.argv[1:], "unexpected transport")
    bound = json.loads((HERE / "contract.json").read_bytes())
    for name, digest in bound["package"].items():
        require(Path(name).name == name and sha(HERE / name) == digest, "package pin changed")
    now = dt.datetime.now(dt.timezone.utc)
    require(now < dt.datetime.fromisoformat(bound["expiresAt"]), "contract expired")
    require(os.environ.get("PAPERCLIP_AGENT_ID") == bound["agentId"], "unexpected native agent")
    require(not any((folder / "STOP").exists() for folder in (HERE, HERE.parent, HERE.parent.parent)), "STOP present")

    native_key = os.environ.get("PAPERCLIP_API_KEY")
    require(native_key, "managed native credential absent")
    headers = {"Accept": "application/json", "Authorization": "Bearer " + native_key,
               "Origin": "http://127.0.0.1:3100", "X-Paperclip-Run-Id": run_id}
    status, native, _ = get_json(http.client.HTTPConnection("127.0.0.1", 3100, timeout=6),
                                "/api/heartbeat-runs/" + run_id, headers)
    require(status == 200 and native["id"] == run_id and native["status"] == "running"
            and native["agentId"] == bound["agentId"], "native run identity mismatch")
    issue = native.get("issueId") or (native.get("contextSnapshot") or {}).get("issueId")
    require(issue == bound["issueId"], "native issue mismatch")

    once(HERE / "claimed.json", {"runId": run_id, "claimedAt": now.isoformat()})
    files = []
    for row in bound["installedPins"]:
        source = Path(row["path"])
        observed = sha(source) if source.is_file() else None
        files.append({"file": row["file"], "observedSHA256": observed,
                      "matchesBaseline": observed == row["baselineSHA256"]})

    receipt = {"observedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
               "runId": run_id, "issueId": issue, "contractSHA256": sha(HERE / "contract.json"),
               "models": dict.fromkeys(MODELS), "providerMetadataHttpStatus": None,
               "providerMetadataRequests": 0, "providerInferenceRequests": 0,
               "installedFiles": files, "packageSHA256": bound["package"]}
    provider_key = os.environ.get("OPENAI_API_KEY")
    if provider_key:
        import certifi
        tls = ssl.create_default_context(cafile=certifi.where())
        require(tls.check_hostname and tls.verify_mode == ssl.CERT_REQUIRED, "provider TLS disabled")
        receipt["providerMetadataRequests"] = 1
        try:
            handle = http.client.HTTPSConnection("api.openai.com", 443, timeout=12, context=tls)
            code, models, request_id = get_json(handle, "/v1/models",
                                                 {"Accept": "application/json",
                                                  "Authorization": "Bearer " + provider_key})
            receipt["providerMetadataHttpStatus"] = code
            receipt["providerRequestId"] = request_id
            if code == 200:
                returned = {row["id"] for row in models["data"]}
                receipt["models"] = {name: name in returned for name in MODELS}
                receipt["providerModelCatalogCount"] = len(returned)
        except (OSError, ValueError, http.client.HTTPException) as error:
            receipt["providerMetadataErrorType"] = type(error).__name__
    else:
        receipt["providerMetadataErrorType"] = "ManagedProviderBindingAbsent"
    once(HERE / "result.json", receipt)
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message",
                      "text": "Ricevuta nativa del catalogo e dei pin disponibile. SHA256 " + sha(HERE / "result.json")}}),
          flush=True)
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 0,
                      "cached_input_tokens": 0, "output_tokens": 0}}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"type": "turn.failed", "error": {"message":
                          "Catalog probe stopped before completion: " + type(error).__name__}}), flush=True)
        sys.exit(2)
