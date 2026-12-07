#!/usr/bin/env python3
"""校验 examples/traces/*.json 是否满足 schemas/trace-span.schema.json。

用法：
    pip install jsonschema
    python scripts/validate-samples.py

退出码：0 表示全部通过；1 表示存在校验失败或缺少依赖。
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "trace-span.schema.json"
SAMPLES_DIR = ROOT / "examples" / "traces"

try:
    import jsonschema
except ImportError:
    print("缺少依赖 jsonschema，请先执行：pip install jsonschema")
    sys.exit(1)


def main() -> int:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    files = sorted(SAMPLES_DIR.glob("*.json"))
    if not files:
        print(f"未找到样例文件：{SAMPLES_DIR}")
        return 1

    failed = 0
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            spans = data if isinstance(data, list) else [data]
            for index, span in enumerate(spans, 1):
                jsonschema.validate(span, schema)
            suffix = f"（{len(spans)} 个 Span）" if len(spans) > 1 else ""
            print(f"PASS  {path.name}{suffix}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {path.name}: {exc}")

    print(f"\n{len(files) - failed}/{len(files)} 个样例通过校验")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
