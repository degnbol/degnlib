#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue, motif_util as mot, read_write as rw
from Bio import SeqIO

def get_parser():
    parser = argparse.ArgumentParser(
        description="Align sequences to motifs. "
                    "Ungapped alignment. Each sequence is simply moved along each position of the motif for best match. ")
    argue.inoutfile(parser)
    argue.delimiter(parser)
    parser.add_argument("-m", "--motif", required=True, 
                        help="Motif file with PFM(s) (Position Frequency Matrix). "
                             "If multiple are provided, also provide name for each motif to match against sequence IDs. "
                             "File format: alignment position along rows, alphabet along columns. "
                             "Scanning for floats to make the PFM(s), earliest (in file) text row before each PFM belongs to the PFM.")
    parser.add_argument("-b", "--bg-freq", 
                        help="Background frequencies for each letter of the alphabet. "
                             "Can be values given directly or as a file."
                             "Default is equal frequency.")
    parser.add_argument("-a", "--alphabet",
                        help="Alphabet to use. Default is sorted unique letters from the sequences. "
                             "Alphabet can also be provided for each PFM as column names.")
    return parser

def parse_args(args):
    argue.parse_inoutfile(args)
    args.infile, args.outfile = args.inoutfile
    return args

def main(args):
    motifs = mot.read_motifs(args.motif, args.delimiter)
    bg_freqs = rw.read_vector(args.bg_freq, args.delimiter)

    print(motifs)
    print(bg_freqs)
    
    # for record in SeqIO.parse(args.infile, "fasta"):
    #     print(len(record.seq))

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

