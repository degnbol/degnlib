"""Run tools on small inputs and compare with expected outputs (slow, needs network).

Run with: uv run pytest -m slow
"""

import subprocess
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).parents[1]
DATA = ROOT / "tests/test_data/tools"


def run(tool: str, *args: str) -> str:
    """Run a tool with the test data folder as working directory.

    Args:
        tool: path of the tool relative to the repo root.
        *args: command-line arguments.

    Returns:
        The tool's stdout.

    Raises:
        subprocess.CalledProcessError: the tool exits with a non-zero status.
        subprocess.TimeoutExpired: the tool runs for more than 10 min.
    """
    return subprocess.run(
        [ROOT / tool, *args],
        cwd=DATA,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=600,
        check=True,
    ).stdout


@pytest.mark.slow
@pytest.mark.parametrize(
    ("tool", "args", "expected"),
    [
        ("alignment/alignment_squeeze.py", ["squeeze.fa"], "squeeze.out.fa"),
        (
            "alignment/alignment_squeeze.py",
            ["-u", "squeeze.fa"],
            "squeeze_upper.out.fa",
        ),
        (
            "alignment/alignment_consensus_location.py",
            ["-H", "-s", "consloc.fa", "consloc.tsv"],
            "consloc.out.tsv",
        ),
        (
            "alignment/alignment_consensus_location.py",
            ["-H", "-i", "-s", "consloc.fa", "consloc.tsv"],
            "consloc_noins.out.tsv",
        ),
        (
            "alignment/alignment_consensus_location.py",
            ["-s", "consloc.fa", "consloc_noheader.tsv"],
            "consloc_noheader.out.tsv",
        ),
        ("fasta/fasta_split.py", ["-H", "-t", "split.tsv", "split.fa"], "split.out.fa"),
        ("fasta/fasta_trim_lower.py", ["-0", "origin", "trim.fa"], "trim.out.fa"),
        ("selex/selex_delete_insertions.py", ["selex.sto"], "selex.out.fa"),
        (
            "fasta/fasta_replace.py",
            ["-a", "X", "-r", "A", "replace.fa"],
            "replace.out.fa",
        ),
    ],
)
def test_output(tool: str, args: list[str], expected: str) -> None:
    assert run(tool, *args) == (DATA / expected).read_text()


@pytest.mark.slow
def test_table_excel(tmp_path: Path) -> None:
    outfile = tmp_path / "out.xlsx"
    run("table/table_excel.py", "-o", str(outfile), "excel.tsv")
    table = pd.read_excel(outfile)
    assert table.to_dict("list") == {
        "name": ["a", "b"],
        "value": [1, 20],
        "ratio": [0.5, "x"],
    }
