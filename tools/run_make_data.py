#!/usr/bin/env python3
"""Run a figure's make_data.py for rendering checks without overwriting write-once data."""
from __future__ import annotations

import ast
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def writes_once(script: Path) -> bool:
    tree = ast.parse(script.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Name) and f.id == "open":
            modes = node.args[1:2]
        elif isinstance(f, ast.Attribute) and f.attr == "open":
            modes = node.args[0:1]
        else:
            continue
        modes = list(modes) + [k.value for k in node.keywords if k.arg == "mode"]
        if any(isinstance(m, ast.Constant) and m.value == "x" for m in modes):
            return True
    return False


def main() -> int:
    d = Path.cwd()
    script = d / "make_data.py"
    existing = {p.name: p for p in d.glob("data*.csv") if p.is_file()}
    if not existing or not writes_once(script):
        return subprocess.run([sys.executable, "make_data.py"], cwd=d).returncode

    # Generate in a separate copy and compare; keep the existing data and the
    # generator's refusal to overwrite files when run directly.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "figure"
        shutil.copytree(d, work, ignore=shutil.ignore_patterns("data*.csv"))
        result = subprocess.run([sys.executable, "make_data.py"], cwd=work)
        if result.returncode:
            return result.returncode
        generated = {p.name: p for p in work.glob("data*.csv") if p.is_file()}
        if set(generated) != set(existing):
            print(
                f"{script}: generated data files {sorted(generated)} differ from existing files {sorted(existing)}",
                file=sys.stderr,
            )
            return 1
        for name in sorted(existing):
            if existing[name].read_bytes() != generated[name].read_bytes():
                print(
                    f"{existing[name]}: regenerated data differs from the existing file; existing file was not changed",
                    file=sys.stderr,
                )
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
