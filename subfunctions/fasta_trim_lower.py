#!/usr/bin/env python3
import argparse
import numpy as np
from Bio import SeqIO
from Bio.File import as_handle
from degnutil import argument_parsing as argue, bio_util as bio


def get_parser():
    parser = argparse.ArgumentParser(description="Trim lowercase letters from either end of sequences. "
                                                 "Written specifically for hmmalign output in order to trim what is outside the profileHMM consensus sequence. "
                                                 "hmmalign can also do this with argument --trim, however we want to know how much was trimmed (see -0/--origin).")
    argue.inoutfile(parser)
    parser.add_argument("-0", "--origin", help="Field name in header for index of first letter in sequence. If provided, then the field will be updated to reflect the trim.")
    parser.add_argument("-d", "--sep", dest="fieldsep", default=' ', help="Sequence id field separator")
    parser.add_argument("-D", "--sep2", default='=', dest="kvsep", help="Sequence id key/value pair separator")
    
    return parser
    

def parse_args(args):
    return argue.parse_inoutfile(args)


def trim_lowercase(seq):
    """
    Lowercase letters trimmed from either end of a sequence.
    Also get the amount of letters trimmed from the start.
    :param seq: string, Seq, or SeqRecord
    :return: (seq, int start)
    """
    _seq = np.char.asarray(list(seq))
    start, end = np.where(~_seq.islower())[0][[0,-1]]
    # +1 to be inclusive
    return seq[start:end+1], start


def main(args):
    args = parse_args(args)
    
    records = SeqIO.parse(args.infile, "fasta")
    
    with as_handle(args.outfile, 'w') as outfile:
        if args.origin is None:
            for record in records:
                bio.write(trim_lowercase(str(record.seq))[0], record.description, outfile)
        else:
            for record in records:
                seq, ntrim = trim_lowercase(str(record.seq))
                description = record.description.split(args.fieldsep)
                for i, field in enumerate(description):
                    kv = field.split(args.kvsep)
                    if len(kv) == 2 and kv[0] == args.origin:
                        description[i] = args.origin + args.kvsep + str(int(kv[1]) + ntrim)
                bio.write(seq, description, outfile)


if __name__ == '__main__':
    main(get_parser().parse_args())

