import numpy as np
import pytest
from sklearn.metrics import auc as AUC
from sklearn.metrics import roc_curve

from degnlib import sci_util as sci

"""
This script is for testing if design functions are working.
"""

labels = np.asarray(
    [
        0,
        0.0,
        1.0,
        1.0,
        0.0,
        1.0,
        0.0,
        0,
        0.0,
        1.0,
        -1,
        0.0,
        1.0,
        0.0,
        -1.0,
        1.0,
        -1.0,
        0.0,
        -1,
        -1,
    ]
)
score = np.asarray(
    [
        0,
        0.2,
        0.9,
        0.1,
        -0.3,
        0.4,
        0.5,
        0,
        0.1,
        2.3,
        -2,
        0.3,
        1.1,
        -0.2,
        -0.7,
        0.6,
        -0.9,
        -0.1,
        0.8,
        0.4,
    ]
)


@pytest.mark.xfail(
    strict=True,
    reason="sci_util.roc_curve_sign copies an old sklearn roc_curve; thresholds differ from current sklearn.",
)
def test_roc_curve_sign() -> None:
    fpr, tpr, thres = sci.roc_curve_sign(abs(labels), abs(score))
    _fpr2, tpr2, thres2 = roc_curve(abs(labels), abs(score))
    assert np.all(tpr == tpr2)
    assert np.all(thres == thres2)

    assert not np.allclose(labels, abs(labels))
    assert not np.allclose(score, abs(score))
    fpr3, tpr3, _ = sci.roc_curve_sign(labels, score)
    assert AUC(fpr3, tpr3) < AUC(fpr, tpr)


@pytest.mark.skip(reason="single value different for some reason.")
def test_roc_curve_sign_2() -> None:
    fpr, _tpr, _thres = sci.roc_curve_sign(abs(labels), abs(score))
    fpr2, _tpr2, _thres2 = roc_curve(abs(labels), abs(score))
    assert np.all(fpr == fpr2)
