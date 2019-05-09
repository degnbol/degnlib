#!/usr/bin/env python3
import math
import numpy as np
from scipy.stats import truncnorm
from sklearn.utils.extmath import stable_cumsum
import warnings

"""
This script is for utilities related to arrays, 
e.g. numpy, scipy arrays.
"""


def ascol(arr1d):
    return arr1d.reshape((-1, 1))


def l1(arr):
    return abs(arr).sum()


def l2(arr):
    return (arr ** 2).sum()


def michaelis_menten(arr, K_M=0.5):
    """
    Michaelis-Menten inspired l-norm.
    :param arr: array or tensor
    :param K_M: decides steepness. It holds michaelis_menten(K_M) = 0.5
    :return: float
    """
    arr = abs(arr)
    return (arr / (K_M + arr)).sum()


def logFC(wt, obs):
    """
    Get the logFC = log2(ko/wt) for some measurement values, e.g. x, y, phi, xyphi, etc.
    :param wt: array with wildtype measurements. The last dimension separates the variables.
    wildtype array should have 1 less dimensions than obs array.
    :param obs: array with observed measurements. The last dimension separates the variables.
    With three dimensions they should be for condition/experiment, time, node respectively.
    :return: logFC values for the observed measurements relative to wildtype.
    """
    return np.log2(obs / wt)


def where(logical):
    """
    To find the integer index of a logical where you know there is only one answer, 
    or you are only interested in the first instance.
    :param logical: boolean array
    :return: int index
    """
    return np.nonzero(logical)[0][0]


def invwhere(index, length, dtype=bool):
    """
    Inverse of the where/nonzero function.
    Convert an integer index to a boolean/logical index.
    :param index: int or list of ints
    :param length: length of the output
    :param dtype: can be int or float to get 1s and 0s instead of True and False
    :return: 
    """
    out = np.zeros(length, dtype=dtype)
    out[index] = 1
    return out


def normal_matrix(matrix):
    """Create a matrix with normal random values using param matrix as mask."""
    matrix = np.asarray(matrix, dtype=bool)
    std = 1. / math.sqrt(matrix.shape[0] * matrix.shape[1])
    out = np.random.normal(scale=std, size=matrix.shape)
    out[~matrix] = 0
    return np.asarray(out, dtype='float32')


def inv(arr):
    """
    inverse matrix that works for difficult matrices.
    See unit test for example.
    :param arr: numpy array
    :return: numpy array inverse of arr
    """
    I = np.eye(arr.shape[1], dtype='float64')
    return np.linalg.solve(arr.astype('float32'), I).astype('float64')


def cov(arr):
    """
    Fix a small difference from symmetry that can occur in the covariance func.
    :param arr: 
    :return: 
    """
    return symmetric(np.cov(arr))


def corr(arr, arr2=None):
    """
    Fix that corrcoef automatically makes float64.
    Fix a small difference from symmetry that can occur in the correlation estimate.
    :param arr: 
    :return: 
    """
    cor = np.corrcoef(arr, arr2).astype('float32')
    return symmetric(cor)


def precision(arr):
    """
    Get the estimated precision matrix given observations.
    Fix the small difference from symmetry that can occur in the inverse estimate.
    WARNING: this result will be a float64 since it is big. 
    It can sometimes give incorrect dot on another float64 for some reason.
    :param arr: observations of variables. 
    Each row is a variable, each column is observations across variables.
    :return: estimated precision matrix. 
    """
    return inv(cov(arr))


def partial_corr(arr):
    """
    Get the estimated partial correlation matrix given observations.
    :param arr: observations of variables. 
    Each row is a variable, each column is observations across variables.
    :return: estimated partial correlation matrix. 
    """
    return _partial_corr(cov(arr))
    

def _partial_corr(cov):
    """
    Get the estimated partial correlation matrix given covariance.
    :param cov: covariance square matrix. 
    :return: estimated partial correlation matrix. 
    """
    prec = inv(cov)
    prec_ii = prec_jj = np.diag(prec)
    # following formula is meaningless for the diagonal
    pcor = -prec / np.sqrt(np.outer(prec_ii, prec_jj))
    np.fill_diagonal(pcor, 1)
    return pcor


def partial_correlation_1st(rAB, rAC, rBC):
    """
    1st order partial correlation. 
    There is a difference of sign between this and the matrix method for some reason.
    :param rAB: correlation
    :param rAC: correlation
    :param rBC: correlation
    :return: rAB.C correlation
    """
    return (rAB - rAC*rBC) / np.sqrt((1 - rAC**2) * (1 - rBC**2))


def symmetric(arr):
    """
    Force an array to be symmetrical by averaging.
    :param arr: array that ideally is close to symmetric.
    :return: symmetric array
    """
    return (arr + arr.T) / 2


def fill_except_diag(a, fill):
    """
    Fill entries in an array that is not in the diagonal.
    :param a: array to insert values in.
    :param fill: scalar or array to insert.
    :return: array with filled entries for chaining.
    """
    # first assume matrix
    try: fill = fill.T.flat
    # otherwise it's a scalar
    except AttributeError: pass
    a.T[~np.eye(a.shape[1], dtype=bool)] = fill
    return a


def random_mask(maximum, shape, empty_diag=False):
    """
    Create a 2d array of randomly distributed 1s and 0s 
    where each column has between 1 and "maximum" number of 1s.
    :param maximum: int maximum number of 1s in any given column
    :param shape: shape of array
    :param empty_diag: make sure the diagonal is left out and is empty
    :return: 2d numpy array
    """
    def _random_mask(maximum, shape):
        arr = np.zeros(shape)
        ns = np.random.randint(1, maximum + 1, shape[1])
        for i, n in enumerate(ns):
            arr[:n,i] = 1
            np.random.shuffle(arr[:,i])
        return arr
    
    if not empty_diag: return _random_mask(maximum, shape)
    # leave out diagonal from design
    fill = _random_mask(maximum, (shape[0]-1, shape[1]))
    # add empty diagonal elements
    return fill_except_diag(np.zeros(shape), fill)
        
        
def normal_trunc(lower=-1, upper=1, mean=None, std=None, size=1):
    if mean is None: mean = (lower + upper) / 2
    if std is None: std = (upper - lower) / 6
    a, b = (lower - mean) / std, (upper - mean) / std
    return truncnorm.rvs(a, b, loc=mean, scale=std, size=size)


def fl(arr):
    return arr.astype("float32", copy=False)


def binary(num, width=None):
    """
    Convert an integer to binary where the binary number is represented as a list of booleans.
    :param num: integer to convert
    :param width: optional width
    :return: 1D bool array representation of the number
    """
    return np.asarray(list(np.binary_repr(num, width)), dtype=int).astype(bool)


def nonzero_mean(arr, axis=None):
    """
    Mean across the nonzero values in an array.
    :param arr: numpy array
    :param axis: reduction along this axis
    :return: 
    """
    nominator = arr.sum(axis=axis)
    denominator = (arr != 0).sum(axis=axis)
    try: denominator[denominator == 0] = 1
    except TypeError:
        if denominator == 0:
            denominator = 1
    return nominator / denominator


def roc_curve_sign(y_true, y_score, drop_intermediate=True):
    """
    A version of roc curve calculation (lists tpr, fpr) 
    where instead of having a boolean classification problem and changing a threshold to see how many tp and fp we get,
    we have two categories, decided by sign (-1: first class, 0: no class, 1: second class).
    So we trust that a score with absolute value above the threshold has a sign that is the accurate classification.
    
    Can e.g. be used for edges in a network, where 0 is a negative example, -1, or 1 is a positive example meaning there is an edge.
    A true positive is finding an edge with a specific sign, a false positive is finding an edge but it is not actually there.
    A false negative is not finding an edge which is there and true negative is not indicating any edge while it being true.
    :param y_true: 
    :param y_score: 
    :return: 
    """
    fps, tps, thresholds = sign_clf_curve(y_true, y_score)
    
    # Attempt to drop thresholds corresponding to points in between and
    # collinear with other points. These are always suboptimal and do not
    # appear on a plotted ROC curve (and thus do not affect the AUC).
    # Here np.diff(_, 2) is used as a "second derivative" to tell if there
    # is a corner at the point. Both fps and tps must be tested to handle
    # thresholds with multiple data points (which are combined in
    # _binary_clf_curve). This keeps all cases where the point should be kept,
    # but does not drop more complicated cases like fps = [1, 3, 7],
    # tps = [1, 2, 4]; there is no harm in keeping too many thresholds.
    if drop_intermediate and len(fps) > 2:
        optimal_idxs = np.where(np.r_[True,
                                      np.logical_or(np.diff(fps, 2),
                                                    np.diff(tps, 2)),
                                      True])[0]
        fps = fps[optimal_idxs]
        tps = tps[optimal_idxs]
        thresholds = thresholds[optimal_idxs]

    if tps.size == 0 or fps[0] != 0 or tps[0] != 0:
        # Add an extra threshold position if necessary
        # to make sure that the curve starts at (0, 0)
        tps = np.r_[0, tps]
        fps = np.r_[0, fps]
        thresholds = np.r_[thresholds[0] + 1, thresholds]

    if fps[-1] <= 0:
        warnings.warn("No negative samples in y_true, "
                      "false positive value should be meaningless")
        fpr = np.repeat(np.nan, fps.shape)
    else:
        fpr = fps / fps[-1]

    if tps[-1] <= 0:
        warnings.warn("No positive samples in y_true, "
                      "true positive value should be meaningless")
        tpr = np.repeat(np.nan, tps.shape)
    else:
        tpr = tps / tps[-1]

    return fpr, tpr, thresholds



def sign_clf_curve(y_true, y_score):
    """
    from sklearn.metrics.ranking import _binary_clf_curve
    :param y_true: 
    :param y_score: 
    :return: 
    """
    
    # sort scores and corresponding truth values
    desc_score_indices = np.argsort(abs(y_score), kind="mergesort")[::-1]
    y_score = y_score[desc_score_indices]
    y_true = y_true[desc_score_indices]

    # y_score typically has many tied values. Here we extract
    # the indices associated with the distinct values. We also
    # concatenate a value for the end of the curve.
    distinct_value_indices = np.where(np.diff(abs(y_score)))[0]
    threshold_idxs = np.r_[distinct_value_indices, y_true.size - 1]

    # accumulate the true positives with decreasing threshold
    tps = stable_cumsum(y_true != 0 & (y_true == np.sign(y_score)))[threshold_idxs]
    fps = 1 + threshold_idxs - tps
    return fps, tps, abs(y_score[threshold_idxs])






