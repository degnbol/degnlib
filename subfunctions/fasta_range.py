#!/usr/bin/env python3
import argparse
import os
import re
from Bio import SeqIO
from degnutil import argument_parsing as argue
from degnutil.string_util import subslice
from degnutil.bio_util import copy_seq
from degnutil.input_output import log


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
    parser.add_argument("-f", "--force", action="store_true", 
                        help="By default an error is raised when using range match from file and mapping is missing. "
                             "Set flag to ignore and skip the sequence with missing range.")
    argue.quiet(parser)
    
    return parser
    

def parse_args(args):
    argue.parse_inoutfile(args)
    
    if len(args.range) == 1:
        if os.path.isfile(args.range[0]): return args
        args.range = re.findall("[0-9]+", args.range[0])
        
    # make sure optionals is after positionals
    if os.path.isfile(args.range[-1]):
        raise argparse.ArgumentTypeError("Looks like optionals have been placed before positionals?")
    
    if len(args.range) == 2:
        args.range = [int(args.range[0]), int(args.range[1])]
    elif len(args.range) > 2:
        raise argparse.ArgumentTypeError("Range with more than two values not implemented.")
    return args

def read_ranges(filename):
    """
    Read a mapping of ranges for sequences.
    :param filename: file with sequence IDs and ranges on each line separated by whitespace
    :return: list of tuples mapping IDs to ranges [(id1, [start1, end1]), (id2, [start2, end2]), ...]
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
    return list(zip(ids, ranges))


def _not_found_warning(notfound):
    log.warning("Records not found:\n" + "\n".join(notfound) + "\n")


def main(args):
    args = parse_args(args)
    
    records = list(SeqIO.parse(args.infile, "fasta"))

    # are we using a file of ranges or a single overall range?
    if len(args.range) == 2:
        for record in records:
            record.annotations["slice"] = subslice(record.seq, args.range[0], args.range[1], args.origin, args.pad)
    else:
        # args.range[0] == filename of range file
        ranges = read_ranges(args.range[0])
        
        if args.per_range:
            # select records based on ids for each range selection
            records = dict(zip([record.id for record in records], records))
            try: records = [copy_seq(records[range_map[0]]) for range_map in ranges]
            except KeyError:
                if not args.force: raise
                _not_found_warning(range_map[0] for range_map in ranges if range_map[0] not in records)
                # reduce collections so they match
                ranges = [range_map for range_map in ranges if range_map[0] in records]
                records = [copy_seq(records[range_map[0]]) for range_map in ranges]
        else:
            # convert ranges to lookup without duplicates, assume there are non
            ranges = dict(ranges)
            # select ranges based on ids for each record
            try: ranges = [(record.id, ranges[record.id]) for record in records]
            except KeyError:
                if not args.force: raise
                _not_found_warning(record.id for record in records if record.id not in ranges)
                # reduce collections so they match
                records = [record for record in records if record.id in ranges]
                ranges = [(record.id, ranges[record.id]) for record in records]
        
        assert len(records) == len(ranges)
        for record, (range_id, (start, end)) in zip(records, ranges):
            assert record.id == range_id
            record.annotations["slice"] = subslice(record.seq, start, end, args.origin, args.pad)

    # change sequences
    for record in records:
        record.seq = record.seq[record.annotations["slice"]]

    if args.description:
        for record in records:
            start = record.annotations["slice"].start + args.origin
            end   = record.annotations["slice"].stop  + args.origin - 1
            record.description = "%d-%d" % (start, end)
    
    SeqIO.write(records, args.outfile, "fasta")
           

if __name__ == '__main__':
    main(get_parser().parse_args())

