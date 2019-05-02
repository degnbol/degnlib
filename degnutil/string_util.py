#!/usr/bin/env python3
from datetime import timedelta

"""
This script is for utilities related to strings and text.
"""


def parse_number(v):
    """
    Given a string that is a number, convert it to the correct number type.
    :param v: a single number with string type (or only item in collection).
    :return: an int or a float

    Examples:
    "4.0" -> 4.0
    "4" -> 4
    np.asarray([[3]]) -> 3
    """
    try: return parse_value(v.item())
    except (AttributeError, ValueError):
        # we need to make sure the v is str type when trying to convert to integer, 
        # since it would be successfully converted if v was actually v float.
        try: return int(str(v))
        except (ValueError, TypeError):
            return float(v)
            

def parse_value(v):
    """
    Given a string that may be a number, convert it to the correct number type.
    :param v: a string maybe with a single number (or only item in collection).
    :return: an int, a float or string

    Examples:
    "4.0" -> 4.0
    "4" -> 4
    np.asarray([[3]]) -> 3
    "hi" -> "hi"
    """
    try: return parse_number(v)
    except (ValueError, TypeError): return v


def seconds_to_string(seconds):
    """
    Convert a number of seconds to a formatted string representation
    :param seconds: int
    :return: str
    """
    return str(timedelta(seconds=round(seconds)))


def time_to_string(**kwargs):
    """
    Get time formatted from kwargs looking for a seconds, minutes and hours entry.
    It is flexible enough that there can be other keys present and all keys are optional.
    :param kwargs: keywords given maybe including time keywords
    :return: string describing delta time
    """
    return str(timedelta(**{k: kwargs.get(k, 0) for k in ["seconds", "minutes", "hours"]}))
    

def join(a, sep):
    """
    Like builtin join, but also allows numbers
    :param a: list of str, int, float
    :param sep: 
    :return: str
    """
    return sep.join([str(v) for v in a])


def is_empty(s):
    """
    Test if string is empty, or is describing an empty string itself.
    :param s: string
    :return: bool
    """
    return s in ['', '""', "''"]


def binary(integer, width=None):
    """
    Return a string binary version of a 10-base integer.
    Remove the '0b' in the start of the string.
    :param integer: integer to convert
    :param width: optional width to r-adjust the string, padding the left with zeros.
    :return: string binary number
    """
    out = bin(integer)[2:]
    if width is None: return out
    return out.rjust(width, '0')
