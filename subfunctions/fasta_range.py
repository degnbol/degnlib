#!/usr/bin/env python3
import argparse
import os
import re
from Bio import SeqIO

from degnutil import argument_parsing as argue
from degnutil.string_util import subslice
from degnutil.bio_util import copy_seq

def get_parser():
    parser = argparse.ArgumentParser(description="Return ranges from each sequence.")
    argue.inoutfile(parser)
    parser.add_argument("-r", "--range", nargs="+",
                              help="A range given as a start and end number, "
                                   "separated by any non-number character(s) (e.g. ... or - or a space). "
                                   "A filename can also be used, with sequence IDs and ranges (e.g. tab-separated ID, then range).")
    parser.add_argument("-0", "--origin", default=1, type=int, help="Is the range values zero-indexed, one-indexed, etc.? Default=1.")
    parser.add_argument("-a", "--pad", default=0, type=int, help="Add extra positions at both ends of the range. Can be negative. Default=0.")
    parser.add_argument("-d", "--description", action="store_true", help="Write the range to the end of sequence IDs (format: ID 123-456).")
    parser.add_argument("-p", "--per-range", action="store_true", 
                        help="Write sequence for each range provided in range file. "
                             "Default is per sequence in the input fasta file. "
                             "Ignored if range file is not provided.")
    return parser
    

def parse_args(args):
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


def main(args):
    args = parse_args(args)
    
    records = list(SeqIO.parse(args.infile, "fasta"))

    # are we using a file of ranges or a single overall range?
    if len(args.range) == 1:
        range_ids, ranges = read_ranges(args.range[0])
        
        if args.per_range:
            # select records based on ids for each range selection
            records = dict(zip([record.id for record in records], records))
            records = [copy_seq(records[range_id]) for range_id in range_ids] # use SeqRecord to copy
        else:
            # select ranges based on ids for each record
            ranges = dict(zip(range_ids, ranges))
            ranges = [ranges[record.id] for record in records]
        
        # update sequences
        for record, (start, end) in zip(records, ranges):
            record.annotations["slice"] = subslice(record.seq, start, end, args.origin, args.pad)
            record.seq = record.seq[record.annotations["slice"]]
        
    else:
        # update sequences
        for record in records:
            record.annotations["slice"] = subslice(record.seq, args.range[0], args.range[1], args.origin, args.pad)
            record.seq = record.seq[record.annotations["slice"]]

    if args.description:
        for record in records:
            start = record.annotations["slice"].start + args.origin
            end   = record.annotations["slice"].stop  + args.origin - 1
            record.description = "%d-%d" % (start, end)
    
    SeqIO.write(records, args.outfile, "fasta")
           

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

