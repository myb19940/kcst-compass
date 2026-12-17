"""Write (or --check) backend/openapi.json, the API contract the web and mobile clients are generated from."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from compass_api.main import create_app

TARGET = Path(__file__).resolve().parents[2] / "openapi.json"


def render() -> str:
    return json.dumps(create_app().openapi(), indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def main() -> int:
    spec = render()
    if "--check" in sys.argv:
        if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != spec:
            print("backend/openapi.json is out of date: run `uv run python -m compass_api.export_openapi`")
            return 1
        return 0
    TARGET.write_text(spec, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
