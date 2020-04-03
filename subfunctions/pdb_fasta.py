#!/usr/bin/env python3
import argparse
from Bio.File import as_handle
from pathlib import Path
from degnutil import argument_parsing as argue, bio_util as bio

def get_parser():
    parser = argparse.ArgumentParser(description="Extract all sequences from a pdb file including start index.")
    argue.inoutfile(parser)
    return parser

def parse_args(args):
    return argue.parse_inoutfile(args)

def main(args):
    args = parse_args(args)
    name = Path(args.infile).stem
    structure = bio.read_pdb(args.infile)
    with as_handle(args.outfile, 'w') as outfile:
        for seq, chain, origin in bio.yield_pdb_sequences(structure):
            bio.write(seq, "{}:{} origin={}".format(name, chain, origin), outfile)


if __name__ == '__main__':
    main(get_parser().parse_args())

