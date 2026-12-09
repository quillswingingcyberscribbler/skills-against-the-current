# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
"""Paths and isolated fixtures shared by the acceptance tests."""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents" / "skills" / "gegenakte" / "scripts"
EXAMPLE = ROOT / "examples" / "saturday-cover"


def sample():
    return json.loads((EXAMPLE / "review.json").read_text(encoding="utf-8"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def command(cwd, args, succeeds=True):
    environment = {**os.environ, "PYTHONUTF8": "1", "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_CONFIG_GLOBAL": os.devnull}
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                            env=environment)
    if (result.returncode == 0) != succeeds:
        raise AssertionError(f"{args} returned {result.returncode}\n{result.stdout}\n{result.stderr}")
    return (result.stdout if succeeds else result.stderr).strip()
