#!/usr/bin/env python3
# coding=utf-8
import numpy as np
import argparse
from sklearn.metrics import auc as AUC, roc_curve
from degnutil import read_write as rw, array_util as ar, pandas_util as panda, sci_util as sci


def get_parser():
    parser = argparse.ArgumentParser(
        description="Plot ROC curve and get AUC.")
    parser.add_argument("path", nargs="+", 
                        help="Files with y_true and y_score or single file with column y_true and y_score.")
    parser.add_argument("-out", "--outfile", help="Save plot to file (default is printing to screen).")
    parser.add_argument("-title", "--title", default="ROC")
    return parser
    
    
def get_args():
    return get_parser().parse_args()


def ROC_plot(fpr, tpr):
    auc = AUC(fpr, tpr)
    plt.plot(fpr, tpr, color='darkorange', label='ROC curve (area = {:0.2f})'.format(auc))
    plt.plot([0, 1], [0, 1], color='navy', linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.005])
    plt.xlabel('False positive rate')
    plt.ylabel('True positive rate')
    plt.legend(loc="lower right")


def plot(fpr, tpr, title="ROC", path=None):
    plt.figure()
    ROC_plot(fpr, tpr)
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
    return roc_curve(y_true, y_score)[:2]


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
    arrays = [rw.read_array(p) for p in paths]
    if len(arrays) == 2: return arrays
    elif len(arrays) == 1:
        return panda.guess_col(arrays[0], ['y_true', 'true', 0]), \
               panda.guess_col(arrays[0], ['y_score', 'score', 1])
    else:
        raise argparse.ArgumentTypeError("Only 1 or 2 input files supported")


def main(args):
    y_true, y_score = read(args.path)
    y_true, y_score = np.asarray(y_true).ravel(), np.asarray(y_score).ravel()
    fpr, tpr = ROC(y_true, y_score)
    plot(fpr, tpr, args.title, args.outfile)
    print(AUC(fpr, tpr))


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    main(get_args())
