#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue

from subfunctions import fasta_range, fasta_length, fasta_unwrap

def get_parser():
    parser = argparse.ArgumentParser(description="Collection of small scripts for fasta files.")
    subparsers = argue.subparser_group(parser)
    subparsers.add_parser("range", parents=[fasta_range.get_parser()], add_help=False).set_defaults(function=fasta_range.main)
    subparsers.add_parser("length", parents=[fasta_length.get_parser()], add_help=False).set_defaults(function=fasta_length.main)
    subparsers.add_parser("unwrap", parents=[fasta_unwrap.get_parser()], add_help=False).set_defaults(function=fasta_unwrap.main)
    
    return parser

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    parsed_args.function(parsed_args)

