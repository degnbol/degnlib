#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Module containing various norms."""


import theano.tensor as T


def l1(arr, axis=None):
    """Return the L1 norm of a tensor.
    Parameters
    ----------
    arr : Theano variable.
        The variable to calculate the norm of.
    axis : integer, optional [default: None]
        The sum will be performed along this axis. This makes it possible to
        calculate the norm of many tensors in parallel, given they are organized
        along some axis. If not given, the norm will be computed for the whole
        tensor.
    Returns
    -------
    res : Theano variable.
        If ``axis`` is ``None``, this will be a scalar. Otherwise it will be
        a tensor with one dimension less, where the missing dimension
        corresponds to ``axis``.
    Examples
    --------
    >>> v = T.vector()
    >>> this_norm = l1(v)
    >>> m = T.matrix()
    >>> this_norm = l1(m, axis=1)
    >>> m = T.matrix()
    >>> this_norm = l1(m)
    """
    return abs(arr).sum(axis=axis)


def soft_l1(inpt, eps=1e-8, axis=None):
    """Return a "soft" L1 norm of a tensor.
    The term "soft" is used because we are using :math:`\sqrt{x^2 + \epsilon}`
    in favor of :math:`|x|` which is not smooth at :math:`x=0`.
    Parameters
    ----------
    arr : Theano variable.
        The variable to calculate the norm of.
    eps : float, optional [default: 1e-8]
        Small offset to make the function more smooth.
    axis : integer, optional [default: None]
        The sum will be performed along this axis. This makes it possible to
        calculate the norm of many tensors in parallel, given they are organized
        along some axis. If not given, the norm will be computed for the whole
        tensor.
    Returns
    -------
    res : Theano variable.
        If ``axis`` is ``None``, this will be a scalar. Otherwise it will be
        a tensor with one dimension less, where the missing dimension
        corresponds to ``axis``.
    Examples
    --------
    >>> v = T.vector()
    >>> this_norm = soft_l1(v)
    >>> m = T.matrix()
    >>> this_norm = soft_l1(m, axis=1)
    >>> m = T.matrix()
    >>> this_norm = soft_l1(m)
    """
    return T.sqrt(inpt ** 2 + eps).sum(axis=axis)


def l2(arr, axis=None):
    """Return the L2 norm of a tensor.
    Parameters
    ----------
    arr : Theano variable.
        The variable to calculate the norm of.
    axis : integer, optional [default: None]
        The sum will be performed along this axis. This makes it possible to
        calculate the norm of many tensors in parallel, given they are organized
        along some axis. If not given, the norm will be computed for the whole
        tensor.
    Returns
    -------
    res : Theano variable.
        If ``axis`` is ``None``, this will be a scalar. Otherwise it will be
        a tensor with one dimension less, where the missing dimension
        corresponds to ``axis``.
    Examples
    --------
    >>> v = T.vector()
    >>> this_norm = l2(v)
    >>> m = T.matrix()
    >>> this_norm = l2(m, axis=1)
    >>> m = T.matrix()
    >>> this_norm = l2(m)
    """
    # not sure why we have to use the root
    # return T.sqrt((arr ** 2).sum(axis=axis) + 1e-8)
    return (arr ** 2).sum(axis=axis)


def lp(inpt, p, axis=None):
    """Return the Lp norm of a tensor.
    Parameters
    ----------
    arr : Theano variable.
        The variable to calculate the norm of.
    p : Theano variable or float.
        Order of the norm.
    axis : integer, optional [default: None]
        The sum will be performed along this axis. This makes it possible to
        calculate the norm of many tensors in parallel, given they are organized
        along some axis. If not given, the norm will be computed for the whole
        tensor.
    Returns
    -------
    res : Theano variable.
        If ``axis`` is ``None``, this will be a scalar. Otherwise it will be
        a tensor with one dimension less, where the missing dimension
        corresponds to ``axis``.
    Examples
    --------
    >>> v = T.vector()
    >>> this_norm = lp(v, .5)
    >>> m = T.matrix()
    >>> this_norm = lp(m, 3, axis=1)
    >>> m = T.matrix()
    >>> this_norm = lp(m, 4)
    """
    return ((inpt ** p).sum(axis=axis)) ** (1. / p)


def michaelis_menten(arr, K_M=0.5):
    """
    Michaelis-Menten inspired l-norm.
    :param arr: theano tensor
    :param K_M: decides steepness. It holds michaelis_menten(K_M) = 0.5
    :return: float
    """
    arr = abs(arr)
    return (arr / (K_M + arr)).sum()


def relu(v, offset=0):
    return T.nnet.relu(v - offset)




