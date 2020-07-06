#!/usr/bin/env python3
import argparse
from Bio import SeqIO
from Bio.File import as_handle
from degnutil import argument_parsing as argue, bio_util as bio, read_write as rw, string_util as st
from degnutil.path_util import isfile


def get_parser():
    parser = argparse.ArgumentParser(description="Randomize codes (characters).")
    argue.inoutfile(parser)
    parser.add_argument("-r", "--replace", nargs="+", help="Only replace these codes (characters).")
    parser.add_argument("-a", "--alphabet", nargs="+", help="Sample from this alphabet. Default is from the codes found in the infile.")
    parser.add_argument("-f", "--frequencies", nargs="*", const=True, 
        help="Sample from the alphabet with these frequencies. Default is equal proportions. Set flag with nargs=0 to use frequencies found in infile.")
    
    return parser
    

def parse_args(args):
    return argue.parse_inoutfile(args)


def main(args):
    args = parse_args(args)
    
    records = list(SeqIO.parse(args.infile, "fasta"))

    

    
    with as_handle(args.outfile, "w") as outfile:
        for record in records:
            bio.write(record.seq, record.description, outfile) 
 

if __name__ == '__main__':
    main(get_parser().parse_args())

