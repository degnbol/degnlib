#!/usr/bin/env python3
# coding=utf-8
import numpy as np
import argparse
from sklearn.metrics import auc as AUC, roc_curve, roc_auc_score
from .rocauc import read, y_true_y_score
from .degnutil import read_write as rw, pandas_util as panda, sci_util as sci, array_util as ar


def get_parser():
    parser = argparse.ArgumentParser(
        description="Plot precision-recall curve and get average precision-recall score.")
    parser.add_argument("path", nargs="+", 
                        help="Single file with column y_true and y_score or an even number of files "
                             "where the first files half of files have y_true for different curves "
                             "and the last half the corresponding y_scores.")
    parser.add_argument("-out", "--outfile", help="Save plot to file (default is printing to screen).")
    parser.add_argument("-title", "--title")
    parser.add_argument("-legend", "--legend", nargs="*", help="Legend text for each curve.")
    return parser
    
    
def get_args():
    return get_parser().parse_args()


def precision_recall_plot(fpr, tpr, legend):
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
    
    colors = ['darkorange', 'navy', 'forestgreen', 'maroon', 'purple', 'gold', 'blue', 'black']
    
    for _fpr, _tpr, _legend, color in zip(fpr, tpr, legend, colors):
        auc = AUC(_fpr, _tpr)
        plt.plot(_fpr, _tpr, color=color, label=_legend + ' (area={:0.3f})'.format(auc))
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.005])
    plt.xlabel('False positive rate')
    plt.ylabel('True positive rate')
    plt.legend(loc="lower right")


def plot(fpr, tpr, legend, title, path=None):
    plt.figure()
    precision_recall_plot(fpr, tpr, legend)
    if title is not None: plt.title(title)
    if path is None: plt.show()
    else:
        plt.savefig(path)
        plt.clf()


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
                 sci.roc_macro(y_true, y_score)[:2],
                 sci.roc_micro(y_true, y_score)[:2],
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


def main(args):
    y_trues, y_scores = read(args.path)
    
    fprs, tprs, legends = [], [], []
    for y_true, y_score, legend in zip(y_trues, y_scores, args.legend):
        fpr, tpr = ROCs(y_true, y_score)
        fprs += fpr
        tprs += tpr
        if len(fpr) == 1: legends.append(legend)
        else: legends += [legend + " " + l for l in ["neg", "pos", "macro", "micro", "abs"]]
        
    for fpr, tpr in zip(fprs, tprs): print(AUC(fpr, tpr))
    plot(fprs, tprs, legends, args.title, args.outfile)


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    main(get_args())




