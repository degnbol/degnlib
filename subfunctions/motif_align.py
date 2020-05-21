#!/usr/bin/env python3
import argparse
import math
import numpy as np
from degnutil import argument_parsing as argue, motif_util as mot, read_write as rw

def get_parser():
    parser = argparse.ArgumentParser(description="Align multiple motifs (MMA) with restrictions to alignment length etc. Inspired by tomtom.")
    argue.inoutfile(parser, help="MEME minimal format.")
    parser.add_argument("-l", "--length", 
            help="Length of alignment. All motifs have to fit inside this length. Trailing parts are trimmed and unaccounted for in alignment scoring.")
    
    return parser


def parse_args(args):
    return argue.parse_inoutfile(args)


def all_vs_all(Q, T):
    """
    Get two 3D arrays for comparison between each column in query and target.
    :param Q: list of matrices or matrix, dim 0 is position, dim 1 is letter
    :param T: list of matrices or matrix, dim 0 is position, dim 1 is letter
    :return: X, Y
    """
    # converts list of matrices to single matrix (cat along dim 0), and does nothing to a matrix.
    Q = np.vstack(Q)
    T = np.vstack(T)
    X = np.asarray([Q for _ in range(len(T))])
    Y = np.asarray([T for _ in range(len(Q))])
    X = np.swapaxes(X, 0, 1)
    return X, Y


def ED(X, Y):
    """
    Euclidean distance score.
    Reduce over the last axis alone, 
    which means if 1d you get a scalar score, if 2d you get a vector of scores and if 3d you get a matrix of scores.
    :param X: array of values, e.g. frequencies for each letter.
    :param Y: array of values, e.g. frequencies for each letter.
    :return: -euclidean distance
    """
    X, Y = np.asarray(X), np.asarray(Y)
    return -np.sqrt(np.sum((X - Y)**2, axis=-1))


def center_medians(Γ):
    """
    Center medians for each row.
    from shift_all_pairwise_scores in tomtom.c
    :param Γ: matrix (2D array)
    :return: matrix
    """
    # medians are made into a column vector so we make sure that they are subtracted for each element along the rows.
    return Γ - np.median(Γ, axis=1)[:, np.newaxis]


def integer_score(Γ, bins):
    """
    Scale scores into range [0,bins]
    from scale_score_matrix in pssm.c
    :param Γ: scalar or array of floats
    :param bins: max number
    :return: array of ints, offset, scale
    """
    low = np.min(Γ)
    high = np.max(Γ)
    if low == high: low -= 1
    offset = low = math.floor(low)
    scale = math.floor(bins / (high-low))
    return np.round((Γ - offset) * scale).astype(int), offset, scale


def get_PMFs(Γ, bins):
    """
    Get probability mass function histogram for all possible ranges within a query.
    from get_pv_lookup_new in tomtom.c
    :param Γ: matrix with integer scores with shape len(query) x len(all targets)
    :param bins: 
    :return: Probability Mass Function values in 3D array, indexing is [start index in query, end index in query, bin in PMF]
    """
    wQ, wT = Γ.shape
    
    # I think this becomes triangular
    PMFs = np.zeros([wQ, wQ, wQ*bins + 1])
    
    # make pdf for each potential section of query (start anywhere and end with any length contained inside the query)
    for start in range(wQ-1, 0-1, -1):
        PDF_last = np.zeros(wQ*bins + 1)
        PDF_last[0] = 1
        # end = start + i is the last query column in the overlap (so "i+1" is the overlap size)
        for i in range(wQ - start):
            for j in range(wT):
                s = Γ[start + i, j]
                PMFs[start, start+i, s:s+i*bins+1] += PDF_last[:i*bins+1] / wT

            PDF_last = PMFs[start, start+i, :]

    return PMFs


def PFMs2ps(PMFs):
    """
    Get p-value = 1-Cumulative Density Function
    :param PMFs: matrix with Probability Mass Function along rows
    :return: matrix with p-values for each point in the PMFs
    """
    # Compute p=1-cdf along rows for motif consisting of columns [start, end]
    # almost the same as 1-pdf_new.cumsum() but not quite. 
    ps = PMFs[:, ::-1].cumsum(axis=1)[:, ::-1]
    ps[ps > 1] = 1
    return ps


def align_motifs(arrays, length, bins=100):
    """
    Align difficult motifs, considering that we want
    - high information content from each motif within the alignment
    - high info content letters should match the same letter in other motifs of high info content
    - high info content letters should fall back to matching other high info letters even if it's not the same letters 
    :param arrays: unaligned motifs potentially of varying lengths. 
    Each array is a matrix where dim 0 is position in sequence, and dim 1 is for letter in alphabet
    :param length: length of alignment.
    :param bins: number of possible integer scores
    :return: aligned motifs each of length "length"
    """
    # tmp using first array as query and the rest as targets
    Q, T = np.asarray(arrays["mean_3"]), np.vstack([v for k,v in arrays.items() if k != "mean_3"])
    wQ, wT = len(Q), len(T)
    
    Γ, offset, scale = integer_score(center_medians(ED(*all_vs_all(Q, T))), bins)
    

    PMFs = get_PMFs(Γ, bins)
    

    return arrays


def main(args):
    args = parse_args(args)
    memes = mot.read_meme(args.infile)
    memes["matrices"] = align_motifs(memes["matrices"], args.length)
    mot.write_meme(args.outfile, **memes)


if __name__ == '__main__':
    main(get_parser().parse_args())

