#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue
import os
import re
from Bio import SeqIO
from Bio.SeqRecord import SeqRecord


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
    parser.add_argument("-d", "--description", action="store_true", help="Write the range to the end of sequence IDs (format: ID 123-456).")
    parser.add_argument("-p", "--per-range", action="store_true", 
                        help="Write sequence for each range provided in range file. "
                             "Default is per sequence in the input fasta file. "
                             "Ignored if range file is not provided.")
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
    ids, ranges = [], []
    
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
    return ids, ranges


def range_function(args):
    records = list(SeqIO.parse(args.infile, "fasta"))

    # are we using a file of ranges or a single overall range?
    if len(args.range) == 1:
        range_ids, ranges = read_ranges(args.range[0])
        
        if args.per_range:
            # select records based on ids for each range selection
            records = dict(zip([record.id for record in records], records))
            records = [SeqRecord(records[range_id].seq, id=range_id) for range_id in range_ids] # use SeqRecord to copy
        else:
            # select ranges based on ids for each record
            ranges = dict(zip(range_ids, ranges))
            ranges = [ranges[record.id] for record in records]
            
        for record, (start, end) in zip(records, ranges):
            record.seq = record.seq[start-args.origin : end+1-args.origin]
        
        if args.description:
            for record, range_ in zip(records, ranges):
                record.description = "%d-%d" % tuple(range_)
        
        
    else:
        for record in records:
            record.seq = record.seq[args.range[0]-args.origin : args.range[1]+1-args.origin]
        
        if args.description:
            for record in records:
                record.description = "%d-%d" % tuple(args.range)
    
    SeqIO.write(records, args.outfile, "fasta")
           

if __name__ == '__main__':
    parsed_args = get_args()
    parsed_args.function(parsed_args)

