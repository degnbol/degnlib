#!/usr/bin/env python3
import argparse
import math
import numpy as np
from degnutil import argument_parsing as argue, motif_util as mot, read_write as rw
from degnutil.input_output import log

def get_parser():
    parser = argparse.ArgumentParser(description="Align multiple motifs (MMA) with restrictions to alignment length etc. Inspired by tomtom.")
    argue.inoutfile(parser, help="MEME minimal format.")
    parser.add_argument("-l", "--length", 
            help="Length of alignment. All motifs have to fit inside this length. Trailing parts are trimmed and unaccounted for in alignment scoring.")
    
    return parser


def parse_args(args):
    return argue.parse_inoutfile(args)


def QT2XY(Q, T):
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
    :return: array of ints, score offset, score scale
    """
    low = np.min(Γ)
    high = np.max(Γ)
    if low == high: low -= 1
    offset = low = math.floor(low)
    scale = math.floor(bins / (high-low))
    return np.round((Γ - offset) * scale).astype(int), offset, scale


def optimal_pairwise(Γ_QT, score_offset, score_scale):
    """
    
    :param Γ_QT: region of Γ containing columns for a single query and rows for a single target.
    :param score_offset:
    :param score_scale:
    :return: optimal score, overlap, offset
    """
    scores, overlaps, offsets = zip(*(get_overlap_score(Γ_QT, config, score_offset, score_scale) 
                                      for config in range(1, sum(Γ_QT.shape))))
    scores = np.asarray(scores)
    overlaps = np.asarray(overlaps)
    best  = scores.max() == scores
    best &= (overlaps[best].max() == overlaps)
    best = np.where(best)[0][0]
    return scores[best], overlaps[best], offsets[best]


def get_overlap_score(Γ_QT, config, scores_offset, scores_scale):
    """
    Get the integer score for a specific overlap configuration
    from compute_overlap_score in tomtom.c
    :param Γ_QT: 
    :param config: 
    :param scores_offset: 
    :param scores_scale: 
    :return: integer score, overlap length, offset of query first position relative to target first position 
    """
    wQ, wT = Γ_QT.shape
    if config <= wQ: Q_start, T_start = wQ - config, 0
    else: Q_start, T_start = 0, config - wQ
    scores = [Γ_QT[i, j] for i, j in zip(range(Q_start, wQ), range(T_start, wT))]
    score, overlap = sum(scores), len(scores)
    assert overlap > 0
    # UK: undo the offset when (quantile-) shifted scores are used, 
    # also pvalue is not really probability in this case
    # JIJ: I assume the negative is to make it so the smaller scores are the
    # better ones. This seems to be the case as it is reversed upon return...
    # I had originally assumed that the
    # "temp_score + overlap * scores_offset * scores_scale" was meant to
    # reverse the effect of scaling the matrix to go between 0 and bins but
    # the formula doesn't seem right for that. I would have expected:
    # scores_scale * temp_score + overlap * scores_offset
    # I wonder if it was a mistake?
    # Another posibility is that this is part of the method used to take into
    # account non-overlapping columns, as before calculating p-values
    # in calc_shifted_scores_pvalues_per_query it does:
    # "temp_score - query_len * scores_offset * scores_scale"
    # as query_len is always going to be larger than overlap this results
    # in subracting away "scores_offset * scores_scale" for every
    # non-overlapping query column. However the odd thing about that theory
    # is that the full correction isn't applied here.
    # undo the negation trick used to make the best scores the smallest
    return round(score + overlap * scores_offset * scores_scale), overlap, config - wQ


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
    query = arrays["mean_3"]
    targets = [v for k,v in arrays.items() if k != "mean_3"]
    Q, T = np.asarray(query), np.vstack(targets)
    wQ, wT = len(Q), len(T)
    
    Γ, score_offset, score_scale = integer_score(center_medians(ED(*QT2XY(Q, T))), bins)

    w_targets = [len(target) for target in targets]
    optimal_scores, optimal_overlaps, optimal_offsets = \
        zip(*(optimal_pairwise(Γ[:, target_stop-w_target : target_stop], score_offset, score_scale) 
              for w_target, target_stop in zip(w_targets, np.cumsum(w_targets))))
    
    

    PMFs = get_PMFs(Γ, bins)

    return arrays


def main(args):
    args = parse_args(args)
    memes = mot.read_meme(args.infile)
    memes["matrices"] = align_motifs(memes["matrices"], args.length)
    # mot.write_meme(args.outfile, **memes)


if __name__ == '__main__':
    main(get_parser().parse_args())

