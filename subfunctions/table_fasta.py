#!/usr/bin/env python3
import sys
import argparse
from degnutil import argument_parsing as argue, bio_util as bio
from Bio import File, SeqIO
import numpy as np

def get_parser():
    parser = argparse.ArgumentParser(description="Convert a table to fasta.")
    argue.inoutfile(parser)
    argue.delimiter(parser)
    parser.add_argument("-i", "--id", default=[0], nargs="*", help="Name or index of sequence ID column(s). Default=[0].")
    parser.add_argument("-s", "--seq", default=1, help="Sequence column number or name. Default=1.")
    parser.add_argument("-H", "--header", action="store_true", help="Flag if file has header to make sure first line is not considered a sequence record. "
                                                                    "If -i or -s contains header names, it will not be necessary to set this flag.")
    return parser

def parse_args(args):
    argue.parse_inoutfile(args)
    args.infile, args.outfile = args.inoutfile
    return args

def column_index(header, key_or_index):
    """
    Find the index of the key in the header. Raise argparse errors in case of bad key.
    :param header: list of header keys
    :param key_or_index: string. key matching header keys or the index in the header (maybe as string).
    :return: (int index, string key or None if the key was an index)
    """
    header = np.asarray(header)
    col = np.where(key_or_index == header)[0]
    if len(col) == 0:
        try: return int(key_or_index), None
        except ValueError:
            raise argparse.ArgumentTypeError("Column %s not found" % key_or_index)
    elif len(col) > 1:
        raise argparse.ArgumentTypeError("Column name %s found multiple times" % key_or_index)
    return col[0], key_or_index
    

def main(args):
    args = parse_args(args)
    
    with File.as_handle(args.infile) as infile, File.as_handle(args.outfile, 'w') as outfile:
        # potential header
        line = next(infile).strip().split(args.delimiter)
        id_keys = [column_index(line, id_key) for id_key in args.id]
        seq_key = column_index(line, args.seq)
        # is first line a sequence record instead of header?
        if not args.header and all([k[1] is None for k in id_keys]) and seq_key[1] is None:
            bio.write(line[seq_key[0]], " ".join([line[k[0]] for k in id_keys]), outfile)
        for line in infile:
            line = line.strip().split(args.delimiter)
            bio.write(line[seq_key[0]], " ".join([line[k[0]] for k in id_keys]), outfile)
    

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

