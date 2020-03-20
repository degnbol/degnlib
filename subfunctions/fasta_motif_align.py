#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue
import os
import re
from Bio import SeqIO
from Bio.SeqRecord import SeqRecord

def get_parser():
    parser = argparse.ArgumentParser(description="Print length of each sequence.")
    argue.infiles(parser)
    return parser
    
def main(args):
    for infile in args.infiles:
        for record in SeqIO.parse(infile, "fasta"):
            print(len(record.seq))

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

