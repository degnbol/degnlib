#!/usr/bin/env python3
"""Run one tool of a degnlib domain as a subcommand.

Each domain folder has a symlink `<domain>.py` to this file, e.g. `fasta/fasta.py`.
The subcommands are the executable files `<domain>_<verb>.*` in the same folder,
except Julia files, which run through `<domain>.jl`.

Usage:
    <domain>.py VERB [ARGS...]   run <domain>_<verb>.* with ARGS
    <domain>.py [-h | --help]    list verbs with a one-line description
    <domain>.py --list           list verb, description and path as TSV (for completion)
"""

import ast
import os
import signal
import sys
from pathlib import Path


def tool_paths(folder: Path, domain: str) -> dict[str, Path]:
    """Map each verb of a domain to its tool file.

    Args:
        folder: domain folder.
        domain: domain name, the prefix of tool filenames.

    Returns:
        Verb (filename without the `<domain>_` prefix and extension, with `_` as `-`)
        to tool path, sorted by verb.
    """
    paths = {}
    for path in folder.glob(f"{domain}_*"):
        if path.suffix != ".jl" and path.is_file() and os.access(path, os.X_OK):
            verb = path.stem.removeprefix(f"{domain}_").replace("_", "-")
            paths[verb] = path
    return dict(sorted(paths.items(), key=lambda item: item[0].lower()))


def first_paragraph(text: str) -> str:
    """Text up to the first blank line, on one line."""
    return " ".join(text.strip().split("\n\n")[0].split())


def description(path: Path) -> str:
    """One-line description of a tool.

    Args:
        path: tool file.

    Returns:
        For Python, the first paragraph of the `description` given to
        ArgumentParser, else of the module docstring. Otherwise, the first comment line after the shebang.
        Empty if none is found.
    """
    text = path.read_text(errors="replace")
    shebang = text.split("\n", 1)[0]
    if path.suffix == ".py" or "python" in shebang or "uv run" in shebang:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            tree = None
        if tree is not None:
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and getattr(node.func, "attr", getattr(node.func, "id", None))
                    == "ArgumentParser"
                ):
                    for keyword in node.keywords:
                        if keyword.arg == "description" and isinstance(
                            keyword.value, ast.Constant
                        ):
                            return first_paragraph(str(keyword.value.value))
            docstring = ast.get_docstring(tree)
            if docstring:
                return first_paragraph(docstring)
    in_metadata = False
    for line in text.splitlines()[1:]:
        comment = line.strip()
        if not comment.startswith("#"):
            break
        comment = comment.lstrip("#").strip()
        if comment.startswith("///"):
            in_metadata = comment != "///"
        elif comment and not in_metadata and not comment.startswith(("coding", "-*-")):
            return comment
    return ""


def domain_link(invoked: Path) -> Path:
    """The `<domain>/<domain>.py` link among the symlinks that lead from `invoked` to this file.

    Args:
        invoked: the path the dispatcher was run as, possibly a symlink to a domain link.

    Returns:
        The last path before the link target is dispatch.py.
    """
    while invoked.is_symlink() and Path(os.readlink(invoked)).name != "dispatch.py":
        invoked = invoked.parent / os.readlink(invoked)
    return invoked


def main() -> None:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    invoked = domain_link(Path(sys.argv[0]))
    domain = invoked.stem
    paths = tool_paths(invoked.parent, domain)
    if not paths:
        sys.exit(f"{invoked.name}: no {domain}_* tools in {invoked.parent}")
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        width = max(map(len, paths))
        lines = [f"usage: {invoked.name} VERB [ARGS...]", "", "verbs:"]
        lines += [
            f"  {verb:<{width}}  {description(path)}" for verb, path in paths.items()
        ]
        print("\n".join(lines), file=sys.stdout if args else sys.stderr)
        sys.exit(0 if args else 2)
    if args[0] == "--list":
        for verb, path in paths.items():
            print(f"{verb}\t{description(path)}\t{path}")
        return
    verb = args[0].replace("_", "-")
    if verb not in paths:
        sys.exit(f"{invoked.name}: unknown verb '{args[0]}'. See {invoked.name} --help")
    path = str(paths[verb])
    os.execv(path, [path, *args[1:]])


if __name__ == "__main__":
    main()
