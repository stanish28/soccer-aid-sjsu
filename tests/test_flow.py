"""End-to-end: the whole chat, every agent, in one process. Run: python -m pytest tests/test_flow.py"""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("scenario", ["paid", "free", "page"])
def test_full_conversation(scenario):
    run = subprocess.run([sys.executable, "-m", "tests.sim", scenario], cwd=ROOT,
                         capture_output=True, text=True, timeout=90)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-3000:]
    assert f"SIM OK ({scenario})" in run.stdout
