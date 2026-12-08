"""Test verb discovery and descriptions of the subcommand dispatcher (dispatch.py)."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from dispatch import description, tool_paths


def write(path, text, executable: bool = True):
    path.write_text(text)
    path.chmod(0o755 if executable else 0o644)
    return path


def test_tool_paths(tmp_path: Path) -> None:
    write(tmp_path / "fasta_count_code.py", "")
    write(tmp_path / "fasta_unjag.sh", "")
    write(tmp_path / "fasta_IC.jl", "")
    write(tmp_path / "fasta_draft.py", "", executable=False)
    write(tmp_path / "table_fasta.py", "")
    write(tmp_path / "lengths.sh", "")

    assert list(tool_paths(tmp_path, "fasta")) == ["count-code", "unjag"]


def test_description_argparse(tmp_path: Path) -> None:
    path = write(
        tmp_path / "a.py",
        '"""Docstring."""\nimport argparse\nargparse.ArgumentParser(description="""Convert\n fasta.\n\nMore.""")\n',
    )
    assert description(path) == "Convert fasta."


def test_description_docstring(tmp_path: Path) -> None:
    path = write(
        tmp_path / "a.py", '#!/usr/bin/env python3\n"""Count codes.\n\nDetails."""\n'
    )
    assert description(path) == "Count codes."


def test_description_comment_after_metadata(tmp_path: Path) -> None:
    text = '#!/usr/bin/env -S uv run --script\n# /// script\n# dependencies = ["pandas"]\n# ///\n# coding=utf-8\n# Merge tables.\nx = 1\n'
    path = write(tmp_path / "pd-cat", text)
    assert description(path) == "Merge tables."


def test_description_shell(tmp_path: Path) -> None:
    path = write(tmp_path / "a.sh", "#!/usr/bin/env zsh\n# Unjag a column.\necho\n")
    assert description(path) == "Unjag a column."


def domain(tmp_path: Path):
    """A domain folder `text/` with dispatcher link and one shell tool."""
    folder = tmp_path / "text"
    folder.mkdir()
    os.symlink(ROOT / "dispatch.py", folder / "text.py")
    write(folder / "text_echo.sh", '#!/bin/sh\n# Echo arguments.\nprintf "%s" "$*"\n')
    return folder


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, check=False)


def test_dispatch_runs_tool(tmp_path: Path) -> None:
    assert run(domain(tmp_path) / "text.py", "echo", "a", "b").stdout == "a b"


def test_dispatch_through_another_symlink(tmp_path: Path) -> None:
    folder = domain(tmp_path)
    os.symlink(folder / "text.py", tmp_path / "text.py")
    assert run(tmp_path / "text.py", "echo", "a").stdout == "a"


def test_dispatch_list(tmp_path: Path) -> None:
    folder = domain(tmp_path)
    assert (
        run(folder / "text.py", "--list").stdout
        == f"echo\tEcho arguments.\t{folder / 'text_echo.sh'}\n"
    )


def test_dispatch_without_args_is_usage_error(tmp_path: Path) -> None:
    result = run(domain(tmp_path) / "text.py")
    assert (result.returncode, result.stdout) == (2, "")
    assert "echo" in result.stderr


def test_dispatch_without_tools_fails(tmp_path: Path) -> None:
    os.symlink(ROOT / "dispatch.py", tmp_path / "text.py")
    assert run(tmp_path / "text.py", "--help").returncode == 1
