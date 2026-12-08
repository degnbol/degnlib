"""Test that catalogue.tsv lists exactly the tools in git, and that README.md is generated from it."""

import csv
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
NOT_DOMAINS = {"degnlib", "DegnLib.jl", "tests"}


def tracked_tools():
    """Executable, non-symlink files tracked by git directly inside domain folders."""
    out = subprocess.run(
        ["git", "ls-files", "-s"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    tools = set()
    for line in out.splitlines():
        mode, _, _, path = line.split(maxsplit=3)
        if (
            mode == "100755"
            and path.count("/") == 1
            and path.split("/")[0] not in NOT_DOMAINS
        ):
            tools.add(path)
    return tools


def test_catalogue_lists_tracked_tools() -> None:
    with open(ROOT / "catalogue.tsv") as f:
        paths = {row["path"] for row in csv.DictReader(f, delimiter="\t")}
    assert paths == tracked_tools()


def test_readme_is_generated() -> None:
    generated = subprocess.run(
        [ROOT / "README.md.sh"], capture_output=True, text=True, check=True
    ).stdout
    assert generated == (ROOT / "README.md").read_text()
