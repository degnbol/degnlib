#!/usr/bin/env python3
# coding=utf-8
import numpy as np
import argparse
from sklearn.metrics import auc as AUC, roc_curve
from degnutil import read_write as rw, pandas_util as panda, sci_util as sci, array_util as ar


def get_parser():
    parser = argparse.ArgumentParser(
        description="Plot ROC curve and get AUC.")
    parser.add_argument("path", nargs="+", 
                        help="Single file with column y_true and y_score or an even number of files "
                             "where the first files half of files have y_true for different curves "
                             "and the last half the corresponding y_scores.")
    parser.add_argument("-out", "--outfile", help="Save plot to file (default is printing to screen).")
    parser.add_argument("-title", "--title", default="ROC")
    parser.add_argument("-legend", "--legend", default=['ROC curve'], nargs="*", help="Legend text for each curve.")
    return parser
    
    
def get_args():
    return get_parser().parse_args()


def ROC_plot(fpr, tpr, legend):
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
    
    colors = ['darkorange', 'navy', 'forestgreen', 'maroon', 'purple', 'gold', 'black']
    
    for _fpr, _tpr, _legend, color in zip(fpr, tpr, legend, colors):
        auc = AUC(_fpr, _tpr)
        plt.plot(_fpr, _tpr, color=color, label=_legend + ' (area={:0.3f})'.format(auc))
    plt.plot([0, 1], [0, 1], color='grey', linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.005])
    plt.xlabel('False positive rate')
    plt.ylabel('True positive rate')
    plt.legend(loc="lower right")


def plot(fpr, tpr, legend="ROC curve", title="ROC", path=None):
    plt.figure()
    ROC_plot(fpr, tpr, legend)
    plt.title(title)
    if path is None: plt.show()
    else:
        plt.savefig(path)
        plt.clf()


def ROC(y_true, y_score):
    """
    Use either sklearn ROC or custom signed ROC depending on input
    :param y_true: boolean or signed
    :param y_score: float scores
    :return: fpr, tpr
    """
    if np.any(y_true < 0):
        return sci.roc_curve_sign(y_true, y_score)[:2]
    return roc_curve(np.sign(y_true), y_score)[:2]


def ROCAUC(y_true, y_score):
    """
    Get ROC AUC for two arrays or tables
    :param y_true: array or table
    :param y_score: array or table
    :return: int AUC
    """
    y_true, y_score = np.asarray(y_true).ravel(), np.asarray(y_score).ravel()
    return AUC(*ROC(y_true, y_score))


def read(paths):
    """
    Read y_true, y_score from file(s).
    :param paths: one path or an even number of paths where the first half are y_true and rest are y_score.
    Every pair will then be their own curve
    :return: y_true, y_score, which each can be a vector/column or list of vectors/columns
    """
    arrays = [rw.read_array(p) for p in paths]
    if len(arrays) == 1:
        return [np.asarray(panda.guess_col(arrays[0], options)) 
                for options in (['y_true', 'true', 0], ['y_score', 'score', 1])]
    elif len(arrays) % 2 != 0:
        raise argparse.ArgumentTypeError("Only supporting 1 input file or even number of input files.")
    else:
        arrays = [np.asarray(a).ravel() for a in arrays]
        return arrays[:len(arrays)//2], arrays[len(arrays)//2:]


def main(args):
    y_true, y_score = read(args.path)
    if not isinstance(y_true, list):
        fpr, tpr = ROC(y_true, y_score)
        print(AUC(fpr, tpr))
    else:
        fpr, tpr = zip(*(ROC(t, s) for t, s in zip(y_true, y_score)))
        for _fpr, _tpr in zip(fpr, tpr): print(AUC(_fpr, _tpr))
    
    plot(fpr, tpr, args.legend, args.title, args.outfile)
    


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    main(get_args())




