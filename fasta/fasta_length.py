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

from Bio import SeqIO
from Bio.File import as_handle

from degnlib import argument_parsing as argue


def get_parser():
    parser = argparse.ArgumentParser(description="Print length of each sequence.")
    argue.infiles(parser)
    argue.outfile(parser)
    return parser


def main(args) -> None:
    with as_handle(args.outfile, "w") as outfile:
        for infile in args.infiles:
            for record in SeqIO.parse(infile, "fasta"):
                outfile.write(str(len(record.seq)) + "\n")


if __name__ == "__main__":
    parsed_args = get_parser().parse_args()
    main(parsed_args)
