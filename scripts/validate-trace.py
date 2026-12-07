#!/usr/bin/env python3
"""校验 AgentObs Trace 导出文件的结构与语义。

与 validate-samples.py 的区别：本脚本不只校验单条 Span 是否符合 JSON Schema，
还会检查一条 Trace 内部的父子关系、时间包含关系、Span 类型必填属性等语义问题，
用于接入完成后自检「这条 Trace 是不是结构完整」。

用法：
    pip install jsonschema
    python scripts/validate-trace.py examples/traces/full-trace.json
    python scripts/validate-trace.py exported.json --json

支持的输入：
    - Span 数组：[{...}, {...}]
    - 带 spans 字段的对象：{"spans": [{...}]}
    - 单条 Span 对象：{...}
    - NDJSON / JSON Lines：每行一条 Span
    - SearchLog 返回结构：{"Results": [{"LogJson": "{...}"}]}
    - 原始日志记录：attribute / resource 为 JSON 字符串时会自动解码

退出码：0 表示没有错误（允许有警告）；1 表示存在错误或文件无法解析。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "trace-span.schema.json"

try:
    import jsonschema
except ImportError:
    print("缺少依赖 jsonschema，请先执行：pip install jsonschema")
    sys.exit(1)


KIND_REQUIRED_ATTRS = {
    "entry": ["gen_ai.session.id", "gen_ai.turn.id"],
    "agent": ["gen_ai.agent.name"],
    "step": ["gen_ai.step.id", "gen_ai.react.round"],
    "chat": ["gen_ai.request.model"],
    "tool": ["gen_ai.tool.name", "gen_ai.tool.call.id"],
}


def _decode_json_field(span: dict[str, Any], key: str) -> None:
    value = span.get(key)
    if isinstance(value, str):
        try:
            span[key] = json.loads(value) if value else {}
        except json.JSONDecodeError as exc:
            raise ValueError(f"{key} 不是合法 JSON 字符串：{exc}") from exc


def load_spans(path: pathlib.Path) -> list[dict[str, Any]]:
    """读取并归一化输入文件中的 Span 列表。"""
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError("文件为空")

    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        payload = []
        for lineno, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                payload.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"第 {lineno} 行不是合法 JSON：{exc}") from exc

    if isinstance(payload, dict):
        for key in ("spans", "data", "logs", "Results", "results"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
        else:
            payload = [payload]

    if not isinstance(payload, list) or not payload:
        raise ValueError("未解析到任何 Span")

    spans: list[dict[str, Any]] = []
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ValueError(f"第 {index + 1} 条记录不是对象")
        if isinstance(item.get("LogJson"), str):
            try:
                item = json.loads(item["LogJson"])
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"第 {index + 1} 条记录的 LogJson 不是合法 JSON：{exc}"
                ) from exc
        span = dict(item)
        _decode_json_field(span, "attribute")
        _decode_json_field(span, "resource")
        spans.append(span)
    return spans


def _kind(span: dict[str, Any]) -> str:
    return str(span.get("attribute", {}).get("gen_ai.span.kind", "")).lower()


def validate(spans: list[dict[str, Any]], schema: dict[str, Any]) -> dict[str, list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for index, span in enumerate(spans, 1):
        try:
            jsonschema.validate(span, schema)
        except jsonschema.ValidationError as exc:
            path = ".".join(str(p) for p in exc.absolute_path) or "<root>"
            errors.append(f"第 {index} 条 Span 不符合 Schema（{path}）：{exc.message}")

    span_ids: dict[str, int] = {}
    for span in spans:
        span_id = span.get("spanID", "")
        span_ids[span_id] = span_ids.get(span_id, 0) + 1
    for span_id, count in span_ids.items():
        if count > 1:
            errors.append(f"spanID 重复 {span_id!r}，出现 {count} 次")

    trace_ids = {str(span.get("traceID", "")) for span in spans}
    if len(trace_ids) > 1:
        warnings.append(f"文件包含 {len(trace_ids)} 个 traceID，将按多 Trace 校验")

    for trace_id in sorted(trace_ids):
        group = [s for s in spans if str(s.get("traceID", "")) == trace_id]
        errors.extend(_validate_one_trace(trace_id, group, span_ids, warnings))

    return {"errors": errors, "warnings": warnings}


def _validate_one_trace(
    trace_id: str,
    group: list[dict[str, Any]],
    all_span_ids: dict[str, int],
    warnings: list[str],
) -> list[str]:
    errors: list[str] = []
    label = trace_id or "<空 traceID>"

    by_id = {str(s.get("spanID", "")): s for s in group}
    roots = [s for s in group if not str(s.get("parentSpanID", ""))]
    if not roots:
        errors.append(f"[{label}] 没有 Root Span（parentSpanID 为空）")
    elif len(roots) > 1:
        warnings.append(
            f"[{label}] 有 {len(roots)} 个 Root Span；正常一条 Trace 只应有一个根"
        )

    if roots:
        root = roots[0]
        if _kind(root) != "entry":
            warnings.append(
                f"[{label}] Root Span 的类型是 {_kind(root) or '<空>'}，通常是 entry"
            )

    session_ids = {
        str(s.get("attribute", {}).get("gen_ai.session.id", "")) for s in group
    }
    session_ids.discard("")
    if len(session_ids) > 1:
        warnings.append(f"[{label}] 同一 Trace 出现多个 session.id：{sorted(session_ids)}")

    for span in group:
        span_id = str(span.get("spanID", ""))
        parent_id = str(span.get("parentSpanID", ""))
        if parent_id and parent_id not in all_span_ids:
            errors.append(
                f"[{label}] Span {span_id} 的 parentSpanID {parent_id} 不在输入数据中"
            )
        elif parent_id and parent_id not in by_id:
            errors.append(
                f"[{label}] Span {span_id} 的父节点属于其他 traceID，父子关系断裂"
            )

        _check_times(label, span, by_id.get(parent_id), errors, warnings)

        kind = _kind(span)
        attribute = span.get("attribute", {})
        for key in KIND_REQUIRED_ATTRS.get(kind, []):
            if key not in attribute or attribute[key] in ("", None):
                warnings.append(f"[{label}] {kind} Span {span_id} 缺少属性 {key}")

        if (
            str(span.get("statusCode", "")) in {"ERROR", "2"}
            and not attribute.get("error.type")
            and not span.get("statusMessage")
        ):
            warnings.append(
                f"[{label}] Span {span_id} 状态为 ERROR，但没有 error.type 或 statusMessage"
            )

    errors.extend(_find_cycles(label, by_id))
    return errors


def _check_times(
    label: str,
    span: dict[str, Any],
    parent: dict[str, Any] | None,
    errors: list[str],
    warnings: list[str],
) -> None:
    span_id = span.get("spanID", "")
    try:
        start = int(span["start"])
        end = int(span["end"])
    except (KeyError, TypeError, ValueError):
        return

    if start > end:
        errors.append(f"[{label}] Span {span_id} 的 start 晚于 end")
        return

    duration = span.get("duration")
    if duration is not None:
        try:
            if abs(int(duration) - (end - start)) > 1_000_000:
                warnings.append(
                    f"[{label}] Span {span_id} 的 duration 与 end-start 不一致"
                )
        except (TypeError, ValueError):
            pass

    if not parent:
        return
    try:
        p_start = int(parent["start"])
        p_end = int(parent["end"])
    except (KeyError, TypeError, ValueError):
        return

    tolerance = 1_000_000
    if start + tolerance < p_start or end > p_end + tolerance:
        warnings.append(
            f"[{label}] Span {span_id} 的时间区间未被父节点 {parent.get('spanID')} 包含"
        )


def _find_cycles(label: str, by_id: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    reported: set[frozenset[str]] = set()
    for span_id in by_id:
        path: list[str] = []
        seen: set[str] = set()
        current = span_id
        while current and current in by_id:
            if current in seen:
                cycle = path[path.index(current) :]
                key = frozenset(cycle)
                if key not in reported:
                    reported.add(key)
                    errors.append(
                        f"[{label}] 父子关系存在环：{' -> '.join(cycle)} -> {current}"
                    )
                break
            path.append(current)
            seen.add(current)
            current = str(by_id[current].get("parentSpanID", ""))
    return errors


def _describe(spans: list[dict[str, Any]]) -> str:
    kinds: dict[str, int] = {}
    for span in spans:
        kind = _kind(span) or "unknown"
        kinds[kind] = kinds.get(kind, 0) + 1
    detail = "、".join(f"{k}×{v}" for k, v in sorted(kinds.items()))
    trace_ids = {str(s.get("traceID", "")) for s in spans}
    return f"{len(spans)} 个 Span，{len(trace_ids)} 个 Trace，{detail}"


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 AgentObs Trace 导出文件")
    parser.add_argument("path", help="Trace 导出文件路径（JSON / NDJSON）")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    parser.add_argument(
        "--strict", action="store_true", help="把警告也视为失败"
    )
    args = parser.parse_args()

    path = pathlib.Path(args.path)
    if not path.exists():
        print(f"文件不存在：{path}")
        return 1

    try:
        spans = load_spans(path)
    except ValueError as exc:
        print(f"解析失败：{exc}")
        return 1

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    result = validate(spans, schema)
    errors = result["errors"]
    warnings = result["warnings"]
    failed = bool(errors) or (args.strict and bool(warnings))

    if args.json:
        print(
            json.dumps(
                {
                    "file": str(path),
                    "summary": _describe(spans),
                    "ok": not failed,
                    "errors": errors,
                    "warnings": warnings,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1 if failed else 0

    print(f"文件：{path}")
    print(f"概况：{_describe(spans)}")
    print()
    if errors:
        print(f"ERROR  {len(errors)} 项")
        for item in errors:
            print(f"  - {item}")
    else:
        print("PASS   结构与父子关系校验通过")
    if warnings:
        print(f"\nWARN   {len(warnings)} 项（不阻断，但建议核对）")
        for item in warnings:
            print(f"  - {item}")
    print("\n结果：" + ("FAIL" if failed else "PASS"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
