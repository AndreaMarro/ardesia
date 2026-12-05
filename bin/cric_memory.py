#!/usr/bin/env python3
"""Portable, deterministic CRIC project memory. Python standard library only.

Records remain authoritative. Validation checks structure and local references,
not the truth of claims, remote availability, or educational acceptance.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
from datetime import date, datetime, timezone
import hashlib
import html
import json
from pathlib import Path, PurePosixPath
import re
import sys
import unicodedata
from urllib.parse import quote, unquote, urlsplit


NODE_TYPES = frozenset({
    "project", "principle", "decision", "work", "claim", "artifact", "evidence",
    "question", "session", "milestone", "branch",
})
WORK_STATUSES = frozenset({
    "active", "proposed", "in_progress", "blocked", "implemented", "integrated",
    "completed", "superseded", "historical", "unknown", "not_applicable",
})
EVIDENCE_STATUSES = frozenset({
    "unverified", "claimed", "observed", "verified", "disputed", "not_applicable",
})
ACCEPTANCE_STATUSES = frozenset({
    "not_applicable", "not_requested", "pending", "accepted", "rejected", "unknown",
})
EDGE_TYPES = frozenset({
    "implements", "motivated_by", "documents", "supported_by", "verified_by",
    "depends_on", "blocked_by", "part_of", "supersedes", "contradicts", "located_at",
    "related_to",
})
IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")
DATA_PATH = Path("docs/cric-memory")
SCRIPT_PATH = Path(__file__).resolve()
TEMPLATE_TOKEN = "__CRIC_GRAPH_JSON__"
MAX_RESULTS = 100


class MemoryValidationError(Exception):
    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("\n".join(self.errors))


def canonical_json(value, *, pretty=True):
    options = {"ensure_ascii": False, "sort_keys": True, "allow_nan": False}
    if pretty:
        options["indent"] = 2
    else:
        options["separators"] = (",", ":")
    return json.dumps(value, **options) + ("\n" if pretty else "")


def _unique_json_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"chiave JSON duplicata: {key}")
        result[key] = value
    return result


def _read_json(path, errors, label):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json_keys,
                          parse_constant=lambda value: (_ for _ in ()).throw(
                              ValueError(f"costante JSON non valida: {value}")))
    except (OSError, UnicodeError, ValueError) as error:
        errors.append(f"{label}: {error}")
        return None


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _instant(value):
    if not isinstance(value, str):
        raise ValueError("richiesta data ISO 8601")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value)
    if not re.match(r"^\d{4}-\d{2}-\d{2}T", value):
        raise ValueError("usare YYYY-MM-DD oppure un istante ISO 8601 con timezone")
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("l'istante deve specificare la timezone")
    return moment.astimezone(timezone.utc)


def _check_times(item, label, errors):
    parsed = {}
    for field in ("observed_at", "recorded_at", "valid_from", "valid_to"):
        if item.get(field) is not None:
            try:
                parsed[field] = _instant(item[field])
            except ValueError as error:
                errors.append(f"{label}.{field}: {error}")
    start, end = parsed.get("valid_from"), parsed.get("valid_to")
    if start is not None and end is not None:
        # A day-only endpoint does not claim a precise time on that day.
        if not (isinstance(start, datetime) and isinstance(end, datetime)):
            start = start.date() if isinstance(start, datetime) else start
            end = end.date() if isinstance(end, datetime) else end
        if start > end:
            errors.append(f"{label}: valid_from successivo a valid_to")


def _markdown_anchors(content):
    anchors = set(re.findall(r"\b(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", content,
                             flags=re.IGNORECASE))
    used = set()
    previous = ""
    fence = None
    for line in content.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            previous = ""
            continue
        if fence:
            continue
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        heading = match.group(1) if match else None
        if heading is None and previous.strip() and re.fullmatch(r" {0,3}(?:=+|-+)\s*", line):
            heading = previous.strip()
        if heading is not None:
            heading = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", heading)
            heading = re.sub(r"<[^>]*>", "", heading)
            heading = html.unescape(heading).lower()
            heading = re.sub(r"[^\w\- ]", "", heading, flags=re.UNICODE).replace(" ", "-")
            candidate, suffix = heading, 0
            while candidate in used:
                suffix += 1
                candidate = f"{heading}-{suffix}"
            used.add(candidate)
            anchors.add(candidate)
        previous = line
    return anchors


def _check_source(source, root, label, errors):
    if not isinstance(source, dict):
        errors.append(f"{label}: fonte non oggetto")
        return
    choices = [key for key in ("path", "url") if key in source]
    if len(choices) != 1 or not _text(source.get(choices[0]) if choices else None):
        errors.append(f"{label}: specificare esattamente uno fra path e url, non vuoto")
        return
    for field in ("label", "revision", "method"):
        if field in source and not _text(source[field]):
            errors.append(f"{label}.{field}: richiesta stringa non vuota")
    _check_times(source, label, errors)
    value = source[choices[0]]
    if choices[0] == "url":
        try:
            url = urlsplit(value)
            if (url.scheme not in {"http", "https"} or not url.hostname
                    or url.username or url.password or re.search(r"[\s<>\x00-\x1f]", value)):
                raise ValueError("richiesto URL HTTP/HTTPS senza credenziali")
        except ValueError as error:
            errors.append(f"{label}.url: {error}")
        return
    raw_path, _, fragment = value.partition("#")
    path = PurePosixPath(raw_path)
    if (path.is_absolute() or ".." in path.parts or "\\" in raw_path
            or not raw_path or re.search(r"[\x00-\x1f]", raw_path)):
        errors.append(f"{label}.path: percorso relativo alla root richiesto, senza traversal")
        return
    local = root.joinpath(*path.parts)
    try:
        local.resolve().relative_to(root.resolve())
    except ValueError:
        errors.append(f"{label}.path: il collegamento esce dal repository")
        return
    if not local.exists():
        errors.append(f"{label}.path: fonte locale assente: {raw_path}")
        return
    if not fragment:
        return
    if not local.is_file():
        errors.append(f"{label}.path: frammento su una directory")
        return
    try:
        content = local.read_text(encoding="utf-8")
    except (UnicodeError, OSError) as error:
        errors.append(f"{label}.path: impossibile verificare il frammento: {error}")
        return
    fragment = unquote(fragment)
    line_range = re.fullmatch(r"L([1-9]\d*)(?:-L?([1-9]\d*))?", fragment)
    if line_range:
        first = int(line_range.group(1))
        last = int(line_range.group(2) or first)
        if first > last or last > len(content.splitlines()):
            errors.append(f"{label}.path: intervallo di righe inesistente: {fragment}")
    elif local.suffix.lower() in {".md", ".markdown"}:
        if fragment not in _markdown_anchors(content):
            errors.append(f"{label}.path: frammento Markdown assente: {fragment}")
    elif local.suffix.lower() in {".html", ".htm"}:
        if fragment not in set(re.findall(r"\bid\s*=\s*[\"']([^\"']+)[\"']", content,
                                           flags=re.IGNORECASE)):
            errors.append(f"{label}.path: id HTML assente: {fragment}")
    else:
        errors.append(f"{label}.path: frammento non verificabile per questo formato: {fragment}")


def adjacency(graph):
    result = defaultdict(list)
    for edge in graph["edges"]:
        result[edge["from"]].append((edge["to"], edge))
        if edge["to"] != edge["from"]:
            result[edge["to"]].append((edge["from"], edge))
    for neighbors in result.values():
        neighbors.sort(key=lambda pair: (pair[0], pair[1]["id"]))
    return result


def _graph_errors(meta, nodes, edges, errors):
    ids = {node["id"] for node in nodes if isinstance(node.get("id"), str)}
    valid_edges = [edge for edge in edges
                   if edge.get("from") in ids and edge.get("to") in ids]
    for edge in edges:
        for endpoint in ("from", "to"):
            if edge.get(endpoint) not in ids:
                errors.append(f"arco {edge.get('id', '?')}: nodo {endpoint} inesistente: {edge.get(endpoint)}")
    entry = meta.get("entry_id")
    if entry not in ids:
        errors.append(f"meta.entry_id: nodo di ingresso inesistente: {entry}")
    else:
        nearby = adjacency({"edges": valid_edges})
        reached, pending = {entry}, deque([entry])
        while pending:
            for other, _ in nearby[pending.popleft()]:
                if other not in reached:
                    reached.add(other)
                    pending.append(other)
        if ids - reached:
            errors.append("nodi non raggiungibili dall'ingresso: " + ", ".join(sorted(ids - reached)))
    # Kahn's algorithm avoids recursion depth limits on long histories.
    successors, degrees = defaultdict(set), {identifier: 0 for identifier in ids}
    for edge in valid_edges:
        if edge.get("type") == "supersedes" and edge["to"] not in successors[edge["from"]]:
            successors[edge["from"]].add(edge["to"])
            degrees[edge["to"]] += 1
    pending = deque(sorted(identifier for identifier, degree in degrees.items() if not degree))
    visited = 0
    while pending:
        identifier = pending.popleft()
        visited += 1
        for other in sorted(successors[identifier]):
            degrees[other] -= 1
            if degrees[other] == 0:
                pending.append(other)
    if visited != len(ids):
        errors.append("ciclo vietato nelle relazioni supersedes")


def load_graph(root):
    root = Path(root).resolve()
    data = root / DATA_PATH
    errors = []
    meta = _read_json(data / "meta.json", errors, "meta.json")
    if not isinstance(meta, dict):
        if meta is not None:
            errors.append("meta.json: richiesto oggetto")
        raise MemoryValidationError(errors)
    if meta.get("schema_version") != 1 or isinstance(meta.get("schema_version"), bool):
        errors.append("meta.schema_version: supportata soltanto la versione 1")
    for field in ("project", "entry_id"):
        if not _text(meta.get(field)):
            errors.append(f"meta.{field}: richiesta stringa non vuota")
    try:
        _instant(meta.get("as_of"))
    except ValueError as error:
        errors.append(f"meta.as_of: {error}")
    files = sorted((data / "records").glob("*.json"))
    if not files:
        errors.append("records: nessun file JSON")
    nodes, edges, node_ids, edge_ids = [], [], set(), set()
    for path in files:
        label = path.relative_to(root).as_posix()
        record = _read_json(path, errors, label)
        if not isinstance(record, dict):
            if record is not None:
                errors.append(f"{label}: richiesto oggetto")
            continue
        for collection in ("nodes", "edges"):
            if not isinstance(record.get(collection), list):
                errors.append(f"{label}.{collection}: richiesto array")
                continue
            for index, item in enumerate(record[collection]):
                at = f"{label}.{collection}[{index}]"
                if not isinstance(item, dict):
                    errors.append(f"{at}: richiesto oggetto")
                    continue
                identifier = item.get("id")
                seen = node_ids if collection == "nodes" else edge_ids
                if not isinstance(identifier, str) or not IDENTIFIER.fullmatch(identifier):
                    errors.append(f"{at}.id: identificatore non valido")
                elif identifier in seen:
                    errors.append(f"{at}.id: ID duplicato: {identifier}")
                else:
                    seen.add(identifier)
                if collection == "nodes":
                    nodes.append(item)
                    for field in ("title", "summary"):
                        if not _text(item.get(field)):
                            errors.append(f"{at}.{field}: richiesta stringa non vuota")
                    for field, allowed in (("type", NODE_TYPES), ("work_status", WORK_STATUSES),
                                           ("evidence_status", EVIDENCE_STATUSES),
                                           ("acceptance_status", ACCEPTANCE_STATUSES)):
                        if not isinstance(item.get(field), str) or item[field] not in allowed:
                            errors.append(f"{at}.{field}: valore non consentito: {item.get(field)!r}")
                    if "scope" in item and not isinstance(item["scope"], dict):
                        errors.append(f"{at}.scope: richiesto oggetto")
                    if item.get("evidence_status") == "verified":
                        if not isinstance(item.get("scope"), dict) or not item["scope"]:
                            errors.append(f"{at}: verified richiede scope non vuoto")
                        if not item.get("observed_at"):
                            errors.append(f"{at}: verified richiede observed_at")
                    if "tags" in item and (not isinstance(item["tags"], list)
                                           or any(not _text(tag) for tag in item["tags"])):
                        errors.append(f"{at}.tags: richiesto array di stringhe non vuote")
                    _check_times(item, at, errors)
                    sources = item.get("sources")
                    if not isinstance(sources, list) or not sources:
                        errors.append(f"{at}.sources: richiesta almeno una fonte")
                    else:
                        for source_index, source in enumerate(sources):
                            _check_source(source, root, f"{at}.sources[{source_index}]", errors)
                else:
                    edges.append(item)
                    for field in ("from", "to"):
                        if not isinstance(item.get(field), str) or not IDENTIFIER.fullmatch(item[field]):
                            errors.append(f"{at}.{field}: identificatore non valido")
                    if not isinstance(item.get("type"), str) or item["type"] not in EDGE_TYPES:
                        errors.append(f"{at}.type: relazione non consentita: {item.get('type')!r}")
                    if "reason" in item and not _text(item["reason"]):
                        errors.append(f"{at}.reason: richiesta stringa non vuota")
    # Malformed identifiers/endpoints can be unhashable; schema errors precede graph operations.
    if not errors:
        _graph_errors(meta, nodes, edges, errors)
    if errors:
        raise MemoryValidationError(errors)
    graph = {key: meta[key] for key in ("schema_version", "project", "as_of", "entry_id")}
    graph["nodes"] = sorted(nodes, key=lambda node: node["id"])
    graph["edges"] = sorted(edges, key=lambda edge: edge["id"])
    inputs = [(data / "meta.json", (DATA_PATH / "meta.json").as_posix())]
    inputs += [(path, path.relative_to(root).as_posix()) for path in files]
    inputs.append((SCRIPT_PATH, "bin/cric_memory.py"))
    template = data / "viewer.template.html"
    if template.is_file():
        inputs.append((template, (DATA_PATH / "viewer.template.html").as_posix()))
    hashes = [{"path": label, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
              for path, label in sorted(inputs, key=lambda pair: pair[1])]
    graph["manifest"] = {
        "generator": "bin/cric_memory.py",
        "source_hash": hashlib.sha256(canonical_json(hashes, pretty=False).encode("utf-8")).hexdigest(),
        "counts": {"nodes": len(nodes), "edges": len(edges), "record_files": len(files),
                   "sources": sum(len(node["sources"]) for node in nodes)},
        "inputs": hashes,
    }
    return graph


def inline_json(value):
    result = canonical_json(value, pretty=False)
    for character, escaped in (("&", "\\u0026"), ("<", "\\u003c"), (">", "\\u003e"),
                                ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        result = result.replace(character, escaped)
    return result


def _md(value):
    value = html.escape(str(value), quote=False).replace("\n", " ")
    return re.sub(r"([\\\[\]*_`|])", r"\\\1", value)


def _source_link(source):
    target = source.get("url") or "../../" + source["path"]
    target = quote(target, safe="/:#?=&%@+~.-_")
    return f"[{_md(source.get('label') or source.get('path') or source['url'])}]({target})"


def markdown_index(graph):
    lines = ["# Indice e collegamenti della memoria CRIC", "",
             "Generato da `python3 bin/cric_memory.py build`; modificare i record, non questo file.", "",
             f"Situazione dichiarata: **{_md(graph['as_of'])}**. La validazione tecnica non attesta la verità delle affermazioni.", "",
             f"Impronta degli input: `{graph['manifest']['source_hash']}`.", "",
             "| Nodo | Tipo | Lavoro | Prove | Accettazione |", "| --- | --- | --- | --- | --- |"]
    for node in graph["nodes"]:
        lines.append(f"| [{_md(node['id'])} — {_md(node['title'])}](#node-{node['id']}) | "
                     f"{node['type']} | {node['work_status']} | {node['evidence_status']} | {node['acceptance_status']} |")
    for node in graph["nodes"]:
        lines += ["", f'<a id="node-{node["id"]}"></a>', "", f"## {_md(node['id'])} — {_md(node['title'])}", "", _md(node["summary"]), "", "Fonti:", ""]
        lines += ["- " + _source_link(source) for source in node["sources"]]
        outgoing = [edge for edge in graph["edges"] if edge["from"] == node["id"]]
        incoming = [edge for edge in graph["edges"] if edge["to"] == node["id"]]
        lines += ["", "Collegamenti e rimandi inversi:", ""]
        for edge in outgoing:
            lines.append(f"- → `{edge['type']}` [{edge['to']}](#node-{edge['to']})" +
                         (f" — {_md(edge['reason'])}" if edge.get("reason") else ""))
        for edge in incoming:
            lines.append(f"- ← `{edge['type']}` [{edge['from']}](#node-{edge['from']})" +
                         (f" — {_md(edge['reason'])}" if edge.get("reason") else ""))
        if not outgoing and not incoming:
            lines.append("- Nessuna relazione.")
    return "\n".join(lines) + "\n"


def artifacts(root, graph):
    data = Path(root) / DATA_PATH
    result = {"graph.json": canonical_json(graph), "INDEX.md": markdown_index(graph)}
    template = data / "viewer.template.html"
    if template.is_file():
        contents = template.read_text(encoding="utf-8")
        if contents.count(TEMPLATE_TOKEN) != 1:
            raise MemoryValidationError(["viewer.template.html: richiesto esattamente un token __CRIC_GRAPH_JSON__"])
        result["index.html"] = contents.replace(TEMPLATE_TOKEN, inline_json(graph))
    elif (data / "index.html").exists():
        raise MemoryValidationError([
            "index.html esiste senza viewer.template.html: ripristinare il template; "
            "la vista precedente non può essere attestata come aggiornata"
        ])
    return result


def build(root, graph=None, *, check=False):
    graph = graph or load_graph(root)
    generated = artifacts(root, graph)
    errors = []
    for name, contents in generated.items():
        path = Path(root) / DATA_PATH / name
        encoded = contents.encode("utf-8")
        if check:
            if not path.is_file():
                errors.append(f"generato assente: {DATA_PATH / name}; eseguire build")
            elif path.read_bytes() != encoded:
                errors.append(f"generato non aggiornato: {DATA_PATH / name}; eseguire build")
        else:
            path.write_bytes(encoded)
    if errors:
        raise MemoryValidationError(errors)
    return sorted(generated)


def _normalize(value):
    value = unicodedata.normalize("NFKD", str(value)).casefold()
    return "".join(character for character in value if not unicodedata.combining(character))


def search(graph, text, limit=10):
    tokens = re.findall(r"\w+", _normalize(text))
    ranked = []
    for node in graph["nodes"]:
        fields = [(node["id"], 12), (node["title"], 8), (node["summary"], 2),
                  (" ".join(node.get("tags", [])), 6), (node["type"], 3),
                  (" ".join(node[field] for field in ("work_status", "evidence_status", "acceptance_status")), 1),
                  (" ".join(source.get("label", "") for source in node["sources"]), 1)]
        fields = [(_normalize(value), weight) for value, weight in fields]
        combined = " ".join(value for value, _ in fields)
        if all(token in combined for token in tokens):
            score = sum(weight for token in tokens for value, weight in fields if token in value)
            if _normalize(text) == _normalize(node["id"]):
                score += 100
            ranked.append((-score, node["id"], node))
    ranked.sort(key=lambda value: (value[0], value[1]))
    return {"query": text, "limit": limit, "total_matches": len(ranked),
            "nodes": [node for _, _, node in ranked[:limit]]}


def get_node(graph, identifier):
    for node in graph["nodes"]:
        if node["id"] == identifier:
            return node
    raise MemoryValidationError([f"nodo inesistente: {identifier}"])


def neighbors(graph, identifier, depth=1):
    get_node(graph, identifier)
    nearby = adjacency(graph)
    distance, pending = {identifier: 0}, deque([identifier])
    while pending:
        current = pending.popleft()
        if distance[current] >= depth:
            continue
        for other, _ in nearby[current]:
            if other not in distance:
                distance[other] = distance[current] + 1
                pending.append(other)
    return {"id": identifier, "depth": depth, "distance": distance,
            "nodes": [node for node in graph["nodes"] if node["id"] in distance],
            "edges": [edge for edge in graph["edges"]
                      if edge["from"] in distance and edge["to"] in distance]}


def shortest_path(graph, start, end):
    get_node(graph, start)
    get_node(graph, end)
    nearby = adjacency(graph)
    previous, pending = {start: (None, None)}, deque([start])
    while pending and end not in previous:
        current = pending.popleft()
        for other, edge in nearby[current]:
            if other not in previous:
                previous[other] = (current, edge)
                pending.append(other)
    if end not in previous:
        return {"from": start, "to": end, "found": False, "nodes": [], "edges": []}
    path_ids, path_edges, current = [], [], end
    while current is not None:
        path_ids.append(current)
        current, edge = previous[current]
        if edge is not None:
            path_edges.append(edge)
    by_id = {node["id"]: node for node in graph["nodes"]}
    return {"from": start, "to": end, "found": True,
            "nodes": [by_id[identifier] for identifier in reversed(path_ids)],
            "edges": list(reversed(path_edges))}


def context(graph, text, limit=10):
    seeds = search(graph, text, max(1, limit // 2))["nodes"]
    nearby = adjacency(graph)
    chosen = [node["id"] for node in seeds]
    seen, pending = set(chosen), deque(chosen)
    while pending and len(chosen) < limit:
        current = pending.popleft()
        for other, _ in nearby[current]:
            if other not in seen:
                seen.add(other)
                chosen.append(other)
                pending.append(other)
                if len(chosen) == limit:
                    break
    by_id = {node["id"]: node for node in graph["nodes"]}
    return {"query": text, "limit": limit, "seed_ids": [node["id"] for node in seeds],
            "nodes": [by_id[identifier] for identifier in chosen],
            "edges": [edge for edge in graph["edges"] if edge["from"] in seen and edge["to"] in seen]}


def _print_nodes(nodes):
    for node in nodes:
        print(f"{node['id']} | {node['title']}")
        print(f"  lavoro={node['work_status']} prove={node['evidence_status']} accettazione={node['acceptance_status']}")
        print(f"  {node['summary']}")
        for source in node["sources"]:
            print(f"  fonte: {source.get('url') or source['path']}")


def _limit(value):
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("il limite deve essere un intero") from error
    if not 1 <= number <= MAX_RESULTS:
        raise argparse.ArgumentTypeError(f"limite consentito: 1–{MAX_RESULTS}")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=SCRIPT_PATH.parent.parent,
                        help="root del repository (default: dedotta dallo script)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "build", "check"):
        command = commands.add_parser(name)
        command.add_argument("--json", action="store_true", help="output JSON")
        if name == "check":
            command.add_argument("--generated", action="store_true", help="controlla anche i generati")
    for name in ("query", "context"):
        command = commands.add_parser(name)
        command.add_argument("text")
        command.add_argument("--limit", type=_limit, default=10)
        command.add_argument("--json", action="store_true")
    for name in ("show", "neighbors", "path"):
        command = commands.add_parser(name)
        command.add_argument("id")
        if name == "neighbors":
            command.add_argument("--depth", type=int, choices=(1, 2), default=1)
        if name == "path":
            command.add_argument("target")
        command.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        graph = load_graph(args.root)
        if args.command in {"validate", "build", "check"}:
            generated = []
            if args.command == "build":
                generated = build(args.root, graph)
            elif args.command == "check" and args.generated:
                generated = build(args.root, graph, check=True)
            result = {"ok": True, "command": args.command, "counts": graph["manifest"]["counts"],
                      "source_hash": graph["manifest"]["source_hash"], "generated": generated,
                      "remote_sources_checked": False}
            if args.json:
                print(canonical_json(result), end="")
            else:
                print(f"OK {args.command}: {result['counts']['nodes']} nodi, {result['counts']['edges']} relazioni.")
                if generated:
                    print("Generati: " + ", ".join(generated))
                print("Controlli locali; fonti remote e verità delle affermazioni non certificate.")
            return 0
        if args.command == "query":
            result = search(graph, args.text, args.limit)
        elif args.command == "context":
            result = context(graph, args.text, args.limit)
        elif args.command == "show":
            result = {"node": get_node(graph, args.id),
                      "incoming": [edge for edge in graph["edges"] if edge["to"] == args.id],
                      "outgoing": [edge for edge in graph["edges"] if edge["from"] == args.id]}
        elif args.command == "neighbors":
            result = neighbors(graph, args.id, args.depth)
        else:
            result = shortest_path(graph, args.id, args.target)
        if args.json:
            print(canonical_json(result), end="")
        else:
            _print_nodes([result["node"]] if "node" in result else result["nodes"])
            edges = result.get("edges", result.get("incoming", []) + result.get("outgoing", []))
            for edge in edges:
                print(f"  {edge['from']} --{edge['type']}--> {edge['to']}")
            if not result.get("nodes", [result.get("node")]):
                print("Nessun risultato.")
        return 1 if result.get("found") is False else 0
    except (MemoryValidationError, OSError, UnicodeError) as error:
        messages = error.errors if isinstance(error, MemoryValidationError) else [str(error)]
        if args.json:
            print(canonical_json({"ok": False, "errors": messages}), end="")
        else:
            for message in messages:
                print(f"ERRORE: {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
