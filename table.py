#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue

from subfunctions import table_table, table_fasta, table_dense

def get_parser():
    parser = argparse.ArgumentParser(description="Collection of small scripts for table files.")
    subparsers = argue.subparser_group(parser)
    subparsers.add_parser("table", parents=[table_table.get_parser()], add_help=False).set_defaults(function=table_table.main)
    subparsers.add_parser("fasta", parents=[table_fasta.get_parser()], add_help=False).set_defaults(function=table_fasta.main)
    subparsers.add_parser("dense", parents=[table_dense.get_parser()], add_help=False).set_defaults(function=table_dense.main)
    
    return parser

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    parsed_args.function(parsed_args)

