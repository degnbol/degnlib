#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue
from Bio import File, SeqIO

def get_parser():
    parser = argparse.ArgumentParser(description="Convert fasta to table.")
    argue.inoutfile(parser)
    parser.add_argument("-d", "--sep", default='\t', dest="delimiter",
                        help="Delimiter character to separate values in file. Default=tab.")
    parser.add_argument("-i", "--id", help='Name of sequence ID column. Default="id" (if -H/--header or -s/--seq is given).')
    parser.add_argument("-s", "--seq", help='Sequence column name. Default="seq" (if -H/--header or -i/--id is given).')
    parser.add_argument("-H", "--header", action="store_true", help="Flag if table should have a header. "
                                                                    "If -i or -s contains header names, it will not be necessary to set this flag.")
    return parser

def parse_args(args):
    if args.id or args.seq: args.header = True
    if args.header:
        if args.id is None: args.id = "id"
        if args.seq is None: args.seq = "seq"
    return argue.parse_inoutfile(args)


def main(args):
    args = parse_args(args)
    
    with File.as_handle(args.outfile, 'w') as outfile:
        if args.header:
            outfile.write(args.delimiter.join([args.id, args.seq]) + '\n')
        for record in SeqIO.parse(args.infile, "fasta"):
            outfile.write(args.delimiter.join([record.description, str(record.seq)]) + '\n')


if __name__ == '__main__':
    main(get_parser().parse_args())

