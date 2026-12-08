#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "degnlib",
#     "pynput>=1.8",
# ]
# [tool.uv.sources]
# degnlib = { path = "..", editable = true }
# ///
# coding=utf-8
import argparse
from pathlib import Path

from degnlib import curs_util as curs


def get_parser():
    parser = argparse.ArgumentParser(
        description="A program intended to be like the unix command less but used for viewing tables."
    )
    parser.add_argument("path", help="A path of a file to view.")
    return parser


def get_args():
    return get_parser().parse_args()


def main(args) -> None:
    view = curs.View(Path(args.path).open().readlines())
    view.render()
    curs.end_window(view.win)


if __name__ == "__main__":
    main(get_args())
