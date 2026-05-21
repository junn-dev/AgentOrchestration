#!/usr/bin/env python3
"""Generate the committed dependency manifest from pyproject.toml."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = ROOT / "pyproject.toml"
MANIFEST = ROOT / "dependency-manifest.json"


def _extract_array(raw: str, key: str) -> list[str]:
    marker = f"{key} = ["
    start = raw.find(marker)
    if start == -1:
        return []
    cursor = start + len(marker) - 1
    depth = 0
    for index in range(cursor, len(raw)):
        char = raw[index]
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return list(ast.literal_eval(raw[cursor : index + 1]))
    raise ValueError(f"Could not parse {key} from {PYPROJECT}")


def _normalize_dependencies(dependencies: Iterable[str]) -> list[str]:
    return sorted({dependency.strip() for dependency in dependencies if dependency.strip()})


def build_manifest(pyproject_path: Path = PYPROJECT) -> dict[str, object]:
    raw = pyproject_path.read_text(encoding="utf-8")
    runtime_dependencies = _normalize_dependencies(_extract_array(raw, "dependencies"))
    dev_dependencies = _normalize_dependencies(_extract_array(raw, "dev-dependencies"))
    return {
        "source": pyproject_path.name,
        "source_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        "runtime_dependencies": runtime_dependencies,
        "dev_dependencies": dev_dependencies,
        "dependency_count": len(runtime_dependencies),
        "dev_dependency_count": len(dev_dependencies),
    }


def render_manifest(manifest: dict[str, object]) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if dependency-manifest.json is not up to date",
    )
    args = parser.parse_args()

    rendered = render_manifest(build_manifest())
    if args.check:
        current = MANIFEST.read_text(encoding="utf-8") if MANIFEST.exists() else ""
        if current != rendered:
            print(
                "dependency-manifest.json is stale; run "
                "`python tools/generate_dependency_manifest.py` and commit the result."
            )
            return 1
        return 0

    MANIFEST.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
