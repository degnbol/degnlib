#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue

from subfunctions import fasta_table, fasta_range, fasta_length, fasta_unwrap, fasta_motif_align, fasta_quality

def get_parser():
    parser = argparse.ArgumentParser(description="Collection of small scripts for fasta files.")
    subparsers = argue.subparser_group(parser)
    subparsers.add_parser("table", parents=[fasta_table.get_parser()], add_help=False).set_defaults(function=fasta_table.main)
    subparsers.add_parser("range", parents=[fasta_range.get_parser()], add_help=False).set_defaults(function=fasta_range.main)
    subparsers.add_parser("length", parents=[fasta_length.get_parser()], add_help=False).set_defaults(function=fasta_length.main)
    subparsers.add_parser("unwrap", parents=[fasta_unwrap.get_parser()], add_help=False).set_defaults(function=fasta_unwrap.main)
    subparsers.add_parser("motif-align", parents=[fasta_motif_align.get_parser()], add_help=False).set_defaults(function=fasta_motif_align.main)
    subparsers.add_parser("quality", parents=[fasta_quality.get_parser()], add_help=False).set_defaults(function=fasta_quality.main)
    
    return parser

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    parsed_args.function(parsed_args)

