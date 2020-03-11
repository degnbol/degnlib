#!/usr/bin/env python3
import argparse
import numpy as np
# from scipy.stats import entropy
from degnutil import argument_parsing as argue
from degnutil.hmmer_util import parse_hmmer

def get_parser():
    parser = argparse.ArgumentParser(description="Print entropy for each file. base=2.")
    argue.infiles(parser)
    return parser

def entropy2(x):
    return -sum(x * np.log2(x))

def main(args):
    for file in args.infiles:
        match_emissions = np.concatenate(parse_hmmer(file)["match_emission"])
        # print(entropy(match_emissions, base=2))
        print(entropy2(match_emissions))

if __name__ == '__main__':
    parsed_args = get_parser().parse_args()
    main(parsed_args)

