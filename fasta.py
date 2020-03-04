#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue
from degnutil.input_output import open_
import os
import re
from Bio import SeqIO


def get_parser():
    parser = argparse.ArgumentParser(description="Collection of small scripts for fasta files.")
    subparsers = argue.subparser_group(parser)
    subparsers.add_parser("range", parents=[get_range_parser()], add_help=False).set_defaults(function=range_function)
    
    return parser


def get_range_parser():
    parser = argparse.ArgumentParser(description="Return ranges from each sequence.")
    argue.inoutfile(parser)
    parser.add_argument("-r", "--range", nargs="+",
                              help="A range given as a start and end number, "
                                   "separated by any non-number character(s) (e.g. ... or - or a space). "
                                   "A filename can also be used, with sequence IDs and ranges (e.g. tab-separated ID, then range).")
    parser.add_argument("-0", "--origin", default=1, type=int, help="Is the range values zero-indexed, one-indexed, etc.? Default=1.")
    return parser
    

def get_args():
    args = get_parser().parse_args()
    argue.parse_inoutfile(args)
    args.infile, args.outfile = args.inoutfile
    
    if len(args.range) == 1:
        if os.path.isfile(args.range[0]): return args
        args.range = re.findall("[0-9]+", args.range[0])
    if len(args.range) == 2:
        args.range = [int(args.range[0]), int(args.range[1])]
    if len(args.range) > 2:
        raise argparse.ArgumentTypeError("Range with more than two values not implemented.")
    return args

def read_ranges(filename):
    """
    Read a mapping of ranges for sequences.
    :param filename: file with sequence IDs and ranges on each line separated by whitespace
    :return: dict mapping IDs to ranges
    """
    ids = []
    ranges = []
    
    with open(filename) as fh:
        for line in fh:
            line = line.strip().split()  # any white-space
            numbers = []
            for cell in line:
                number = re.fullmatch("[0-9]+", cell)
                if number is not None:
                    numbers.append(int(number[0]))
                    continue
                number = [re.match("[0-9]+", cell), re.findall("[0-9]+$", cell)]
                if number[0] is not None and len(number[1]) == 1:
                    numbers.append(int(number[0][0]))
                    numbers.append(int(number[1][0]))
                    continue
                # if numbers were not found it must be the sequence ID
                ids.append(cell)
            assert len(numbers) == 2, "Too many numbers found in a line"
            ranges.append(numbers)
    
    assert len(ids) == len(ranges), "Different numbers of IDs and ranges found"
    return dict(zip(ids, ranges))


def range_function(args):
    # are we using a file of ranges or a single overall range?
    if len(args.range) == 2:
        def get_range(_):
            return args.range
    else:
        id2range = read_ranges(args.range[0])
        def get_range(sequence_id):
            return id2range[sequence_id]
        
    with open_(args.infile, 'r') as infile, open_(args.outfile, 'w') as outfile:
        for record in SeqIO.parse(infile, "fasta"):
            start, end = get_range(record.id)
            # +1 for including the final index
            record.seq = record.seq[start-args.origin : end+1-args.origin]
            SeqIO.write(record, outfile, "fasta")
                

if __name__ == '__main__':
    parsed_args = get_args()
    parsed_args.function(parsed_args)

