#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "degnlib",
#     "biopython",
# ]
# [tool.uv.sources]
# degnlib = { path = "..", editable = true }
# ///
import argparse
from pathlib import Path

from Bio.File import as_handle

from degnlib import argument_parsing as argue
from degnlib import bio_util as bio


def get_parser():
    parser = argparse.ArgumentParser(
        description="Extract all sequences from a pdb file including start index."
    )
    argue.infiles(parser)
    argue.outfile(parser)
    return parser


def main(args) -> None:
    with as_handle(args.outfile, "w") as outfile:
        for infile in args.infiles:
            name = Path(infile).stem
            structure = bio.read_pdb(infile)
            for seq, chain, origin, alphabet in bio.yield_pdb_sequences(structure):
                bio.write(
                    seq, f"{name}:{chain} origin={origin} alphabet={alphabet}", outfile
                )


if __name__ == "__main__":
    main(get_parser().parse_args())
