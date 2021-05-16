#!/usr/bin/env python3
# coding=utf-8
import numpy as np
import argparse
from sklearn.metrics import auc as AUC, roc_curve, roc_auc_score
from matplotlib.font_manager import FontProperties
from degnutil import read_write as rw, pandas_util as panda, sci_util as sci, array_util as ar, plot_util as plo


def get_parser():
    parser = argparse.ArgumentParser(
        description="Plot ROC curve and get AUC.")
    parser.add_argument("path", nargs="+", 
                        help="Single file with column y_true and y_score or an even number of files "
                             "where the first files half of files have y_true for different curves "
                             "and the last half the corresponding y_scores.")
    parser.add_argument("-out", "--outfile", help="Save plot to file (default is printing to screen).")
    parser.add_argument("-title", "--title", default="ROC")
    parser.add_argument("-leg", "--legend", default=[''], nargs="*", 
                        help="Legend text for each curve. "
                             "If only one (or none) is provided, all data will be given the same color and legend.")
    parser.add_argument("-size", "--size", default=3.5, type=float, help="Size of plot in inches.")
    parser.add_argument("-mask", "--mask", nargs="*", 
                        help="File with 1s and 0s on each line indicating rows to use "
                             "or 2D to indicate each entry to include in ROC.")
    parser.add_argument("-trans", "--transparency", type=float, default=1, 
                        help="Get transparency by setting the amount of opaqueness where 1 is opaque and 0 is transparent.")
    parser.add_argument("-small-leg", "--small-legend", action="store_true", help="Set to reduce legend text size.")
    
    return parser
    
    
def get_args():
    args = get_parser().parse_args()
    if len(args.path) > 1:
        if len(args.legend) == 1:
            args.legend = [args.legend[0] for _ in range(len(args.path) // 2)]
        elif len(args.legend) * 2 != len(args.path):
            raise argparse.ArgumentTypeError("Incorrect number of legend texts or paths")
        
    return args


def ROC_plot(fpr, tpr, legend, alpha=1, small_legend=False):
    """
    Plot ROC curves.
    :param fpr: false positive rates or list of them
    :param tpr: true positive rates or list of them
    :param legend: legend text or list of legend texts
    :return: 
    """
    if ar.ndim(fpr) == 1: fpr = [fpr]
    if ar.ndim(tpr) == 1: tpr = [tpr]
    if ar.ndim(legend) == 0: legend = [legend]

    unique, unique_index, unique_inverse = np.unique(legend, return_index=True, return_inverse=True)
    legend, colors = plo.unique_legends(legend)
    aucs = np.asarray([AUC(_fpr, _tpr) for _fpr, _tpr in zip(fpr, tpr)])
    for i in range(len(unique)):
        legend[unique_index[i]] += ' (AUC={:0.3f})'.format(aucs[unique_inverse == i].mean())

    plt.plot([0, 1], [0, 1], color='grey', linestyle='--')
    
    for _fpr, _tpr, _legend, color in zip(fpr, tpr, legend, colors):
        plt.plot(_fpr, _tpr, color=color, label=_legend, alpha=alpha)
    
    pad = 0.005
    plt.xlim([0 - pad, 1 + pad])
    plt.ylim([0 - pad, 1 + pad])
    plt.xlabel('False positive rate')
    plt.ylabel('True positive rate')
    if not small_legend: plt.legend(loc="lower right")
    else:
        fontP = FontProperties()
        fontP.set_size('small')
        plt.legend(loc="lower right", prop=fontP)


def plot(fpr, tpr, legend="ROC curve", title="ROC", path=None, size=3.5, alpha=1, small_legend=False):
    plt.figure(figsize=(size, size))
    ROC_plot(fpr, tpr, legend, alpha, small_legend)
    plt.title(title)
    plt.tight_layout()
    if path is None: plt.show()
    else:
        plt.savefig(path)
        plt.clf()


def y_true_y_score(y_true, y_score):
    """
    Make sure they are of correct format.
    :param y_true: 
    :param y_score: 
    :return: 
    """
    return np.asarray(np.sign(y_true)).ravel(), np.asarray(y_score).ravel()


def ROCs(y_true, y_score):
    """
    Return either simple ROC or ROC for each class plus average ROC as macro and micro.
    :param y_true: boolean or signed
    :param y_score: float scores
    :return: fpr, tpr, each as lists of 1Ds
    """
    y_true, y_score = y_true_y_score(y_true, y_score)
    if not np.any(y_true < 0): return zip(*[roc_curve(y_true, y_score)[:2]])
    return zip(*[roc_curve(y_true < 0, -y_score)[:2],
                 roc_curve(y_true > 0, y_score)[:2],
                 # sci.roc_macro(y_true, y_score)[:2],
                 # sci.roc_micro(y_true, y_score)[:2],
                 roc_curve(abs(y_true), abs(y_score))[:2],])


def ROCAUC(y_true, y_score):
    """
    Get ROC AUC possibly with signed values indicating class.
    :param y_true: array or table
    :param y_score: array or table
    :return: int AUC
    """
    y_true, y_score = y_true_y_score(y_true, y_score)
    if not np.any(y_true < 0): return roc_auc_score(y_true, y_score)
    return AUC(*sci.roc_macro(y_true, y_score))


def read(paths):
    """
    Read y_true, y_score from file(s).
    :param paths: one path or an even number of paths where the first half are y_true and rest are y_score.
    Every pair will then be their own curve
    :return: y_trues, y_scores: which each are lists of vectors/columns
    """
    arrays = [rw.read_array(p) for p in paths]
    if len(arrays) == 1:
        return [[np.asarray(panda.guess_col(arrays[0], options))] 
                for options in (['y_true', 'true', 0], ['y_score', 'score', 1])]
    elif len(arrays) % 2 != 0:
        raise argparse.ArgumentTypeError("Only supporting 1 input file or even number of input files.")
    else:
        arrays = [np.asarray(a) for a in arrays]
        return arrays[:len(arrays)//2], arrays[len(arrays)//2:]


def mask(arrays, masks):
    """
    mask rows in arrays
    :param arrays: 
    :param masks: 
    :return: 
    """
    # if one mask provided, it is used for all
    if len(masks) == 1: masks = [masks[0] for _ in arrays]
    return [a[m == 1] for a, m in zip(arrays, masks)]


def main(args):
    y_trues, y_scores = read(args.path)
    
    # mask rows if mask(s) given
    if args.mask is not None:
        masks = [np.asarray(rw.read_array(p)) for p in args.mask]
        y_trues = mask(y_trues, masks)
        y_scores = mask(y_scores, masks)
    
    # flatten
    y_trues = [a.ravel() for a in y_trues]
    y_scores = [a.ravel() for a in y_scores]
    
    fprs, tprs, legends = [], [], []
    for y_true, y_score, legend in zip(y_trues, y_scores, args.legend):
        fpr, tpr = ROCs(y_true, y_score)
        fprs += fpr
        tprs += tpr
        if len(fpr) == 1: legends.append(legend)
        else: legends += [(legend + " " + l).strip() for l in ["neg", "pos", "abs"]]
        
    for fpr, tpr in zip(fprs, tprs): print(AUC(fpr, tpr))
    plot(fprs, tprs, legends, args.title, args.outfile, args.size, args.transparency, args.small_legend)


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    main(get_args())




