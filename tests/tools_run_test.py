"""Run each Python tool with --help in its own uv environment (slow, needs network).

Run with: uv run pytest -m slow
"""

import csv
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
# Tools without --help: they treat it as an input file and wait for Cytoscape.
NO_HELP = {"graph/open-xgmml.py", "graph/xgmml2pdf.py"}
BROKEN = {
    "classify/precrecall.py": "Imports read from rocauc.py, which no longer defines it."
}

with open(ROOT / "catalogue.tsv") as f:
    PYTHON_TOOLS = [
        pytest.param(
            row["path"],
            marks=pytest.mark.xfail(strict=True, reason=BROKEN[row["path"]]),
        )
        if row["path"] in BROKEN
        else row["path"]
        for row in csv.DictReader(f, delimiter="\t")
        if row["language"] == "Python" and row["path"] not in NO_HELP
    ]


@pytest.mark.slow
@pytest.mark.parametrize("path", PYTHON_TOOLS)
def test_help(path, tmp_path: Path) -> None:
    result = subprocess.run(
        [ROOT / path, "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=600,
        check=False,
    )
    assert result.returncode == 0, result.stderr[-2000:]
