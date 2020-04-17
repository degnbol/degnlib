#!/usr/bin/env python3
import argparse
import pandas as pd
from degnutil import argument_parsing as argue, bio_util as bio, pandas_util as panda
from Bio.File import as_handle
import warnings
# The line "col = np.where(key_or_index == header)[0]" in column_index causes a future warning.
# The future behavior was the intended behavior, however it fails comparison of 0 == array(['a', 'b']) due to difference in types.
# The result is the same since it returns False. It would only be a problem if we had e.g. 0 == array(['a', 'b', 0]),
# but the array will always be read as string.
warnings.simplefilter(action='ignore', category=FutureWarning)

def get_parser():
    parser = argparse.ArgumentParser(description="Convert a table to fasta.")
    argue.inoutfile(parser)
    argue.delimiter(parser)
    argue.header(parser)
    parser.add_argument("-i", "--id", dest="ids", default=[0], nargs="*", help="Name or index of sequence ID column(s). Default=[0].")
    parser.add_argument("-s", "--seq", default=-1, help="Sequence column number or name. Default=-1 (last column).")
    
    return parser


def parse_args(args):
    return argue.parse_inoutfile(argue.parse_delimiter(args))
    

def main(args):
    args = parse_args(args)
    
    infile = panda.read_pandas(args.infile, args.delimiter, args.header)
    
    with as_handle(args.outfile, 'w') as outfile:
        for sequence, descriptions in zip(panda.col(infile, args.seq), zip(*(panda.col(infile, _id) for _id in args.ids))):
            bio.write(sequence, " ".join([d for d in descriptions if not pd.isna(d)]), outfile)
    

if __name__ == '__main__':
    main(get_parser().parse_args())

