#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue, motif_util as mot

def get_parser():
    parser = argparse.ArgumentParser(description="Take mean of MEME file.")
    argue.inoutfile(parser)
    parser.add_argument("-n", "--name", default="mean_motif", help="Name the resulting motif.")
    
    return parser


def parse_args(args):
    return argue.parse_inoutfile(args)


def main(args):
    args = parse_args(args)
    memes = mot.read_meme(args.infile)
    if len(memes["n_samples"]) == 0:
        memes["n_samples"] = {k:mot.estimate_n_samples(v) for k,v in memes["empPPM"].items()}
    PFM = sum(v * memes["n_samples"][k] for k,v in memes["empPPM"].items())
    n_samples = sum(memes["n_samples"][k] for k in memes["empPPM"])
    
    mot.write_meme(args.outfile, {args.name: PFM / n_samples}, alphabet=memes["alphabet"], 
                   strands=memes["strands"], bg_freq=memes["bg_freq"], n_samples=n_samples)


if __name__ == '__main__':
    main(get_parser().parse_args())

