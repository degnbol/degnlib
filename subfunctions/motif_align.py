#!/usr/bin/env python3
import argparse
import numpy as np
from degnutil import argument_parsing as argue, motif_util as mot

def get_parser():
    parser = argparse.ArgumentParser(description="Align motifs all vs all. Inspired by MEME tomtom.")
    argue.inoutfile(parser, help="MEME minimal format.")
    parser.add_argument("-l", "--length", help="Length of alignment.")
    
    return parser


def parse_args(args):
    return argue.parse_inoutfile(args)


def main(args):
    args = parse_args(args)
    
    memes = mot.read_meme(args.infile)
    
    for name, motif in memes["matrices"].items():
        pass
    
    mot.write_meme(args.outfile, **memes)


if __name__ == '__main__':
    main(get_parser().parse_args())

