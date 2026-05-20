#!/usr/bin/env python3
"""Summarize an OpenAPI spec before turning it into agent tools.

The script is intentionally read-only. It loads a local JSON/YAML OpenAPI file,
classifies operations by side-effect risk, and emits a compact markdown report
that can feed MCP/tool planning without dumping every endpoint into context.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


HTTP_METHODS = ("get", "post", "put", "patch", "delete", "head", "options", "trace")
WRITE_METHODS = {"post", "put", "patch"}
READ_METHODS = {"get", "head", "options"}
DESTRUCTIVE_WORDS = re.compile(
    r"\b(delete|remove|destroy|purge|erase|revoke|cancel|disable|deactivate|terminate|void|refund)\b",
    re.I,
)
ADMIN_WORDS = re.compile(
    r"\b(admin|role|permission|policy|tenant|organization|billing|payment|invoice|webhook|user)\b",
    re.I,
)
SECRET_WORDS = re.compile(
    r"\b(api[-_ ]?key|authorization|bearer|token|secret|password|credential|client[-_ ]?secret)\b",
    re.I,
)


@dataclass(frozen=True)
class Operation:
    method: str
    path: str
    operation_id: str
    tags: tuple[str, ...]
    summary: str
    labels: tuple[str, ...]
    auth: tuple[str, ...]
    notes: tuple[str, ...]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a read-only OpenAPI operation/risk summary for agent-tool planning."
    )
    parser.add_argument("spec", help="Local OpenAPI JSON/YAML spec path.")
    parser.add_argument(
        "--max-ops",
        type=int,
        default=40,
        help="Maximum number of high-attention operations to print (default: 40).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of markdown.",
    )
    return parser.parse_args()


def load_spec(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise SystemExit(f"spec file not found: {path}")

    text = path.read_text(encoding="utf-8", errors="ignore")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore[import-not-found]
        except ImportError as exc:
            raise SystemExit(
                "YAML input requires PyYAML. Convert the spec to JSON or install PyYAML in the local environment."
            ) from exc
        data = yaml.safe_load(text)

    if not isinstance(data, dict):
        raise SystemExit("spec root must be a JSON/YAML object")
    if not isinstance(data.get("paths"), dict):
        raise SystemExit("spec does not contain an object-valued `paths` section")
    return data


def resolve_ref(root: dict[str, Any], value: Any) -> Any:
    if not isinstance(value, dict):
        return value
    ref = value.get("$ref")
    if not isinstance(ref, str) or not ref.startswith("#/"):
        return value

    current: Any = root
    for raw_part in ref[2:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            return value
        current = current[part]
    return current


def security_scheme_names(spec: dict[str, Any]) -> list[str]:
    components = spec.get("components")
    if not isinstance(components, dict):
        return []
    schemes = components.get("securitySchemes")
    if not isinstance(schemes, dict):
        return []
    return sorted(str(name) for name in schemes)


def operation_auth(spec: dict[str, Any], operation: dict[str, Any]) -> tuple[str, ...]:
    marker = object()
    security = operation.get("security", marker)
    if security is marker:
        security = spec.get("security", [])
    if not isinstance(security, list):
        return ()

    names: list[str] = []
    for requirement in security:
        if isinstance(requirement, dict):
            names.extend(str(name) for name in requirement)
    return tuple(sorted(set(names)))


def parameter_names(spec: dict[str, Any], path_item: dict[str, Any], operation: dict[str, Any]) -> list[str]:
    names: list[str] = []
    params: list[Any] = []
    for source in (path_item.get("parameters"), operation.get("parameters")):
        if isinstance(source, list):
            params.extend(source)

    for param in params:
        resolved = resolve_ref(spec, param)
        if isinstance(resolved, dict) and isinstance(resolved.get("name"), str):
            names.append(resolved["name"])
    return names


def schema_property_names(spec: dict[str, Any], schema: Any, *, limit: int = 200) -> list[str]:
    names: list[str] = []

    def visit(node: Any) -> None:
        if len(names) >= limit:
            return
        node = resolve_ref(spec, node)
        if not isinstance(node, dict):
            return
        props = node.get("properties")
        if isinstance(props, dict):
            for name, child in props.items():
                names.append(str(name))
                visit(child)
        for key in ("items", "allOf", "anyOf", "oneOf"):
            child = node.get(key)
            if isinstance(child, list):
                for item in child:
                    visit(item)
            elif isinstance(child, dict):
                visit(child)

    visit(schema)
    return names


def request_body_names(spec: dict[str, Any], operation: dict[str, Any]) -> list[str]:
    body = resolve_ref(spec, operation.get("requestBody"))
    if not isinstance(body, dict):
        return []
    content = body.get("content")
    if not isinstance(content, dict):
        return []

    names: list[str] = []
    for media in content.values():
        if isinstance(media, dict):
            names.extend(schema_property_names(spec, media.get("schema")))
    return names


def classify_operation(
    spec: dict[str, Any],
    method: str,
    path: str,
    path_item: dict[str, Any],
    operation: dict[str, Any],
) -> Operation:
    method_l = method.lower()
    operation_id = str(operation.get("operationId") or f"{method_l}_{path.strip('/').replace('/', '_')}" or method_l)
    tags = tuple(str(tag) for tag in operation.get("tags", []) if isinstance(tag, str))
    summary = str(operation.get("summary") or operation.get("description") or "")
    haystack = " ".join((operation_id, path, summary, " ".join(tags)))
    params = parameter_names(spec, path_item, operation)
    body_names = request_body_names(spec, operation)
    auth = operation_auth(spec, operation)

    labels: list[str] = []
    notes: list[str] = []
    if method_l in READ_METHODS:
        labels.append("read")
    if method_l in WRITE_METHODS:
        labels.append("write")
    if method_l == "delete" or DESTRUCTIVE_WORDS.search(haystack):
        labels.append("destructive")
    if ADMIN_WORDS.search(haystack):
        labels.append("admin")
    if auth or any(SECRET_WORDS.search(name) for name in params + body_names):
        labels.append("credential-sensitive")

    if method_l in WRITE_METHODS | {"delete"} and not auth:
        notes.append("write/destructive operation has no explicit auth requirement")
    if "destructive" in labels:
        notes.append("requires human confirmation before tool execution")
    if len(operation_id) > 64:
        notes.append("operationId exceeds common MCP tool-name length")
    if "operationId" not in operation:
        notes.append("missing operationId; generated name may be unstable")

    if not labels:
        labels.append("review")

    return Operation(
        method=method.upper(),
        path=path,
        operation_id=operation_id,
        tags=tags or ("untagged",),
        summary=summary,
        labels=tuple(dict.fromkeys(labels)),
        auth=auth,
        notes=tuple(notes),
    )


def iter_operations(spec: dict[str, Any]) -> list[Operation]:
    paths = spec.get("paths", {})
    operations: list[Operation] = []
    for path, raw_path_item in sorted(paths.items()):
        if not isinstance(raw_path_item, dict):
            continue
        path_item = resolve_ref(spec, raw_path_item)
        if not isinstance(path_item, dict):
            continue
        for method in HTTP_METHODS:
            raw_operation = path_item.get(method)
            if not isinstance(raw_operation, dict):
                continue
            operation = resolve_ref(spec, raw_operation)
            if not isinstance(operation, dict):
                continue
            operations.append(classify_operation(spec, method, str(path), path_item, operation))
    return operations


def summarize(spec: dict[str, Any], spec_path: Path) -> dict[str, Any]:
    info = spec.get("info") if isinstance(spec.get("info"), dict) else {}
    servers = spec.get("servers") if isinstance(spec.get("servers"), list) else []
    operations = iter_operations(spec)

    method_counts = Counter(op.method for op in operations)
    label_counts = Counter(label for op in operations for label in op.labels)
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    for op in operations:
        group = op.tags[0] if op.tags else "untagged"
        groups[group]["operations"] += 1
        for label in op.labels:
            groups[group][label] += 1

    high_attention = [
        op
        for op in operations
        if any(label in op.labels for label in ("destructive", "write", "admin", "credential-sensitive")) or op.notes
    ]

    return {
        "spec": str(spec_path),
        "title": str(info.get("title", "API")),
        "version": str(info.get("version", "")),
        "servers": [
            str(server.get("url", ""))
            for server in servers
            if isinstance(server, dict) and server.get("url")
        ],
        "security_schemes": security_scheme_names(spec),
        "operation_count": len(operations),
        "method_counts": dict(sorted(method_counts.items())),
        "label_counts": dict(sorted(label_counts.items())),
        "groups": {name: dict(counts) for name, counts in sorted(groups.items())},
        "high_attention": high_attention,
        "missing_operation_ids": sum(1 for op in high_attention if "missing operationId" in " ".join(op.notes)),
    }


def render_markdown(summary: dict[str, Any], *, max_ops: int) -> str:
    lines: list[str] = []
    lines.append("# OpenAPI Surface Audit")
    lines.append("")
    title = summary["title"]
    version = summary["version"]
    lines.append(f"- Spec: `{summary['spec']}`")
    lines.append(f"- API: `{title}{(' v' + version) if version else ''}`")
    lines.append(f"- Operations: `{summary['operation_count']}`")
    if summary["servers"]:
        lines.append("- Servers: " + ", ".join(f"`{server}`" for server in summary["servers"]))
    else:
        lines.append("- Servers: `none declared`")
    if summary["security_schemes"]:
        lines.append("- Security schemes: " + ", ".join(f"`{name}`" for name in summary["security_schemes"]))
    else:
        lines.append("- Security schemes: `none declared`")

    lines.append("")
    lines.append("## Method Counts")
    lines.append("")
    lines.append("| Method | Count |")
    lines.append("|---|---:|")
    for method, count in summary["method_counts"].items():
        lines.append(f"| `{method}` | {count} |")

    lines.append("")
    lines.append("## Risk Labels")
    lines.append("")
    lines.append("| Label | Count |")
    lines.append("|---|---:|")
    for label, count in summary["label_counts"].items():
        lines.append(f"| `{label}` | {count} |")

    lines.append("")
    lines.append("## Workflow Groups")
    lines.append("")
    lines.append("| Group | Operations | Read | Write | Destructive | Admin | Credential-sensitive |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for group, counts in summary["groups"].items():
        lines.append(
            "| "
            + f"`{group}` | {counts.get('operations', 0)} | {counts.get('read', 0)} | "
            + f"{counts.get('write', 0)} | {counts.get('destructive', 0)} | "
            + f"{counts.get('admin', 0)} | {counts.get('credential-sensitive', 0)} |"
        )

    high_attention: list[Operation] = summary["high_attention"]
    lines.append("")
    lines.append("## High-Attention Operations")
    lines.append("")
    if not high_attention:
        lines.append("No write, destructive, admin, credential-sensitive, or naming issues detected.")
    else:
        lines.append("| Operation | Method/Path | Labels | Auth | Notes |")
        lines.append("|---|---|---|---|---|")
        for op in high_attention[:max_ops]:
            labels = ", ".join(f"`{label}`" for label in op.labels)
            auth = ", ".join(f"`{name}`" for name in op.auth) if op.auth else "`none explicit`"
            notes = "<br>".join(op.notes) if op.notes else ""
            lines.append(f"| `{op.operation_id}` | `{op.method} {op.path}` | {labels} | {auth} | {notes} |")
        if len(high_attention) > max_ops:
            lines.append(f"| ... | ... | ... | ... | {len(high_attention) - max_ops} more omitted by --max-ops |")

    lines.append("")
    lines.append("## Next Gates")
    lines.append("")
    lines.append("- Group generated tools by workflow/tag before exposing them to an agent.")
    lines.append("- Route credential-sensitive, write, destructive, admin, or externally hosted APIs through `$mcp-safety-review` before serving them as MCP tools.")
    lines.append("- Add human confirmation for destructive operations and any write action that can affect accounts, billing, users, or production data.")
    lines.append("- Keep endpoint-by-endpoint detail in a reference file; keep generated Codex skills focused on business workflows.")
    return "\n".join(lines) + "\n"


def render_json(summary: dict[str, Any], *, max_ops: int) -> str:
    payload = dict(summary)
    payload["high_attention"] = [
        {
            "operation_id": op.operation_id,
            "method": op.method,
            "path": op.path,
            "tags": list(op.tags),
            "summary": op.summary,
            "labels": list(op.labels),
            "auth": list(op.auth),
            "notes": list(op.notes),
        }
        for op in summary["high_attention"][:max_ops]
    ]
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def main() -> int:
    args = parse_args()
    spec_path = Path(args.spec)
    spec = load_spec(spec_path)
    summary = summarize(spec, spec_path)
    if args.json:
        sys.stdout.write(render_json(summary, max_ops=args.max_ops))
    else:
        sys.stdout.write(render_markdown(summary, max_ops=args.max_ops))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
