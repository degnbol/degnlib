#!/usr/bin/env python3
import argparse
from Bio import SeqIO
from Bio.File import as_handle
from degnutil import argument_parsing as argue, read_write as rw, bio_util as bio, pandas_util as panda
from degnutil.input_output import log
import numpy as np


def get_parser():
    parser = argparse.ArgumentParser(description="Split sequences at specific position(s) or between specific domains.")
    argue.inoutfile(parser)
    parser.add_argument("-t", "--table", required=True,
                        help="Table with a text column of sequence IDs and a column with numbers to indicate places to split. "
                             "If there are two numbers found per row then they are understood as ranges for domains that should be separated. "
                             "In that case a sequence is split at the half-way point between two domains if both domains overlap with the sequence.")
    argue.delimiter(parser)
    argue.header(parser)
    argue.fieldsep(parser)
    argue.kvsep(parser)
    parser.add_argument("-0", "--origin", default="origin",
                        help="Index of the first position in sequences or name of the description field with the info. "
                             'By default look for description field with name "origin", otherwise fallback to using 1.')
    parser.add_argument("-a", "--annotation",
                        help="Seq annotation that is matched against the text column in the -t/--table file. "
                             "Default=seq id. If the table has a header (-H/--header) the default is the text column name.")
    argue.quiet(parser)
    argue.verbose(parser)
    
    return parser
    

def parse_args(args):
    return argue.parse_inoutfile(args)


def split_sequence(record, splits, origin:str="origin"):
    """
    Split sequence at the given positions in "splits".
    Splits after the index (e.g. split=2 means AB|C if 1-indexed)
    :param record: SeqRecord object where description has been parsed to annotations
    :param splits: [int position,...]
    :param origin: str key for origin field
    :return: [SeqRecord seq,...]
    """
    log.debug(record.description)
    records = [record]
    _origin = record.annotations.get(origin, 1)
    for location in np.sort(splits):
        if 0 <= location - _origin < len(records[-1]):
            records, _origin = _split_records(records, location, _origin, origin)
    return records


def split_sequence_domains(record, intervals, origin:str="origin"):
    """
    Split sequence halfway between overlapping domains, marked by ranges.
    :param record: SeqRecord object where description has been parsed to annotations
    :param intervals: [[int start, int end],...]
    :param origin: str key for origin field
    :return: [SeqRecord seq,...]
    """
    # sort based on the earliest start location. Shouldn't matter unless intervals overlap.
    intervals = np.asarray(intervals)
    intervals = intervals[np.argsort(intervals[:,0]),:]
    
    records = [record]
    _origin = record.annotations.get(origin, 1)
    for i in range(len(intervals)-1):
        # end of one interval and beginning of the next should both be inside the sequence
        if 0 <= intervals[i][1] - _origin < len(records[-1]) and 0 <= intervals[i+1][0] - _origin < len(records[-1]):
            # halfway point
            location = int((intervals[i][1] + intervals[i+1][0]) / 2)
            records, _origin = _split_records(records, location, _origin, origin)
    return records


def _split_records(records, location:int, _origin, origin:str="origin"):
    """
    Helper function.
    Splits the last record in "records" and shifts the "_origin"
    :param records: [SeqRecord,...]
    :param location: int split location
    :param _origin: int index of first position in last record of "records"
    :param origin: str annotation key
    :return: [SeqRecord,...], _origin
    """
    # the split distance from origin
    relative = location - _origin + 1
    left, right = bio.slice_seq(records[-1], stop=relative), bio.slice_seq(records[-1], start=relative)
    # move origin to start of the rightmost sequence
    _origin = right.annotations[origin] = _origin + relative
    records = records[:-1] + [left, right]
    return records, _origin


def get_annotation(record, annotation=None):
    """
    :param record: 
    :param annotation: name of the annotation key in seq descriptions
    :return: identifier that is found in the text column of the table.
    """
    if annotation is None: return record.id
    return record.annotations[annotation]


def main(args):
    args = parse_args(args)

    keys, integers, annotation = panda.read_id_integers(args.table, args.delimiter, args.header)
    # manually setting args.key takes priority over what is found in the file
    if args.annotation is None: args.annotation = annotation
    for v in integers: assert len(v) <= 2, "More than two numbers found in table row(s)."
    for v in integers: assert len(v) > 0, "No numbers found in table row(s)."
    # make mapping from ID to a list of ranges or split positions.
    # splittings = {str ID:[[int start, int end],...],...} OR
    # splittings = {str ID:[[int split],...],...}
    splittings = {k: [] for k in keys}
    is_ranges = all(len(i) == 2 for i in integers)
    if is_ranges:
        log.info("Splitting halfway between ranges")
        for k, v in zip(keys, integers): splittings[k].append(v)
    else:
        for k, v in zip(keys, integers): splittings[k].extend(v)
    
    n_splits = 0
    
    records = bio.yield_parsed_records(SeqIO.parse(args.infile, "fasta"))
    with as_handle(args.outfile, 'w') as outfile:
        if is_ranges:
            for record in records:
                try: splitting = splittings[get_annotation(record, args.key)]
                except KeyError: bio.write(str(record.seq), record.description, outfile)
                else:
                    for seq in bio.yield_deparsed_seqs(split_sequence_domains(record, splitting, args.origin)):
                        bio.write(str(seq.seq), seq.description, outfile)
                        n_splits += 1
                    n_splits -= 1  # one less split than number of seqs written
        else:
            for record in records:
                try: splitting = splittings[get_annotation(record, args.key)]
                except KeyError: bio.write(str(record.seq), record.description, outfile)
                else:
                    for seq in bio.yield_deparsed_seqs(split_sequence(record, splitting, args.origin)):
                        bio.write(str(seq.seq), seq.description, outfile)
                        n_splits += 1
                    n_splits -= 1  # one less split than number of seqs written
    
    log.info("Number of splits:\t" + str(n_splits))


if __name__ == '__main__':
    main(get_parser().parse_args())

