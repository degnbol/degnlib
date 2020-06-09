#!/usr/bin/env python3
import argparse
import os
import re
from Bio import SeqIO
from Bio.File import as_handle
from degnutil import argument_parsing as argue, bio_util as bio
from degnutil.bio_util import get_annotation
from degnutil.string_util import subslice
from degnutil.input_output import log
from degnutil.read_write import read_ranges, read_ranges_force
from copy import deepcopy


def get_parser():
    parser = argparse.ArgumentParser(description="Return ranges from each sequence.")
    argue.inoutfile(parser)
    argue.fieldsep(parser)
    argue.kvsep(parser)
    argue.delimiter(parser)
    parser.add_argument("-H", "--header", action="store_true", help="Set flag if a given -r/--range table has header.")
    parser.add_argument("-r", "--range", nargs="+",
                              help="A range given as a start and end number, "
                                   "separated by any non-number character(s) (e.g. ... or - or a space). "
                                   "Can also be a single position. "
                                   "A filename can also be used, with sequence IDs and ranges (e.g. tab-separated ID, then range or single position).")
    parser.add_argument("-0", "--origin", default="origin",
                        help="Index of the first position in sequences or name of the description field with the info. "
                             'By default look for description field with name "origin", otherwise fallback to using 1.')
    parser.add_argument("-a", "--pad", default=0, type=int, help="Add extra positions at both ends of the range. Can be negative. Default=0.")
    parser.add_argument("-D", "--description", action="store_true", help="Write the range to the end of sequence IDs (format: ID 123-456).")
    parser.add_argument("-p", "--per-range", action="store_true", 
                        help="Write sequence for each range provided in range file. "
                             "Default is per sequence in the input fasta file. "
                             "Ignored if range file is not provided.")
    parser.add_argument("-f", "--force", action="store_true", 
                        help="By default an error is raised when using range match from file and mapping is missing or range in table is missing. "
                             "Set flag to ignore and skip sequences with missing range (or write empty sequences, see -k/--keep).")
    parser.add_argument("-k", "--keep", action="store_true", help="Set flag to keep sequences with missing ranges resulting in empty sequences.")
    parser.add_argument("-i", "--id", default="id", help='Identifier or annotation from records to match between record and table entries. Default=id.')
    argue.quiet(parser)
    
    return parser
    

def parse_args(args):
    args = argue.parse_inoutfile(args)
    
    if len(args.range) == 1:
        if os.path.isfile(args.range[0]): return args
        args.range = re.findall("[0-9]+", args.range[0])
        if len(args.range) == 1:
            try: args.range = int(args.range[0])
            except ValueError: raise FileNotFoundError()
            else:
                # make it a range from the given position to the same position
                args.range = [args.range, args.range]
                return args
        elif len(args.range) != 2:
            raise FileNotFoundError()
        
    # make sure optionals is after positionals
    elif os.path.isfile(args.range[-1]):
        raise argparse.ArgumentTypeError("Looks like optionals have been placed before positionals?")
    
    if len(args.range) == 2:
        args.range = [int(args.range[0]), int(args.range[1])]
    elif len(args.range) > 2:
        raise argparse.ArgumentTypeError("Range with more than two values not implemented.")
    return args


def _not_found_warning(notfound):
    log.warning("Records not found:\n" + "\n".join(notfound))


def main(args):
    args = parse_args(args)
    
    records = list(bio.yield_parsed_records(SeqIO.parse(args.infile, "fasta"), args.fieldsep, args.kvsep))

    # are we using a file of ranges or a single overall range?
    if len(args.range) == 2:
        for record in records:
            try: origin = int(args.origin)
            except ValueError: origin = record.annotations[args.origin]
            record.annotations["slice"] = subslice(record.seq, args.range[0], args.range[1], origin, args.pad)
    else:
        # args.range[0] == filename of range file
        read_ranges_func = read_ranges_force if args.force else read_ranges
        ranges = read_ranges_func(args.range[0], args.delimiter, args.header)
        
        if args.per_range:
            # select records based on ids for each range selection
            _n = len(records)
            records = dict(zip([get_annotation(record, args.id) for record in records], records))
            if len(records) < _n:
                if args.force: log.error("Record IDs are not unique, number of potential records to match reduced.")
                else: raise ValueError("Records has to have unique identifiers to use -p/--per-range.")
                
            try: records = [deepcopy(records[range_map[0]]) for range_map in ranges]
            except KeyError:
                if not args.force: raise
                _not_found_warning(range_map[0] for range_map in ranges if range_map[0] not in records)
                if args.keep:
                    records = [deepcopy(records.get(range_map[0], None)) for range_map in ranges]
                else:
                    # reduce collections so they match
                    ranges = [range_map for range_map in ranges if range_map[0] in records]
                    records = [deepcopy(records[range_map[0]]) for range_map in ranges]
        else:
            # convert ranges to lookup without duplicates, assume there are non
            ranges = dict(ranges)
            # select ranges based on ids for each record
            record_ids = [get_annotation(record, args.id) for record in records]
            try: ranges = [(i, ranges[i]) for i in record_ids]
            except KeyError:
                if not args.force: raise
                _not_found_warning(i for i in record_ids if i not in ranges)
                if args.keep:
                    ranges = [(i, ranges.get(i, None)) for i in record_ids]
                else:
                    # reduce collections so they match
                    record_ids, records = zip(*((i, rec) for i, rec in zip(record_ids, records) if i in ranges))
                    ranges = [(i, ranges[i]) for i in record_ids]
        
        assert len(records) == len(ranges)
        for record, (range_id, _range) in zip(records, ranges):
            if record is None or _range is None: continue
            assert get_annotation(record, args.id) == range_id
            try: origin = int(args.origin)
            except ValueError: origin = record.annotations[args.origin]
            record.annotations["slice"] = subslice(record.seq, *_range, origin, args.pad)

    # change sequences
    for record in records:
        if record is not None:
            if "slice" in record.annotations:
                record.seq = record.seq[record.annotations["slice"]]
            else:
                record.seq = record.seq[0:0]

    if args.description:
        for record in records:
            if record is not None:
                if "slice" in record.annotations:
                    try: origin = int(args.origin)
                    except ValueError: origin = record.annotations[args.origin]
                    start = record.annotations["slice"].start + origin
                    end   = record.annotations["slice"].stop  + origin - 1
                    record.description += args.fieldsep + "%d-%d" % (start, end)
    
    with as_handle(args.outfile) as outfile:
        for record in records:
            if record is not None:
                bio.write(record.seq, record.description, outfile)
            elif args.keep:
                outfile.write(">\n")  # empty record
           

if __name__ == '__main__':
    main(get_parser().parse_args())

