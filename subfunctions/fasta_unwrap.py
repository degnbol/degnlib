#!/usr/bin/env python3
import sys
import argparse
from degnutil import argument_parsing as argue
from Bio import SeqIO


def get_parser():
    parser = argparse.ArgumentParser(description="Write unwrapped sequences.")
    argue.infiles(parser)
    argue.outfile(parser)
    return parser
    
def main(args):
    outfile = SeqIO.FastaIO.FastaWriter(args.outfile, wrap=None)
    for infile in args.infiles:
        outfile.write_file(SeqIO.parse(infile, "fasta"))

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

