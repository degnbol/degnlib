#!/usr/bin/env python3
import sys
import argparse
from degnutil import argument_parsing as argue
from Bio import SeqIO


def get_parser():
    parser = argparse.ArgumentParser(description="Write unwrapped sequences.")
    argue.infiles(parser)
    return parser
    
def main(args):
    outfile = SeqIO.FastaIO.FastaWriter(sys.stdout, wrap=None)
    for infile in args.infiles:
        outfile.write_file(data)


if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

