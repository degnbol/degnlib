#!/usr/bin/env python3
import numpy as np
import pandas as pd
from Bio import File
import re

"""
This script is for motif related functions. 
It is not meant to be run on its own, but rather support other scripts.
"""


def read_motifs(handleish, delimiter=None, skip='#'):
    """
    Read matrix/matrices from file.
    If multiple matrices are provided, also provide name for each motif to match against sequence IDs.
    File format: alignment position along rows, alphabet along columns.
    Scanning for floats to make each matrix.
    Non-empty row with text is considered key for the following matrix. First row is used if there are multiple text rows before a matrix.
    If first row of matrix is int and the rest are float the first is assumed to be position index and is removing.
    empty lines and text lines separate each matrix.
    :param handleish: Motif file with PFM(s) (Position Frequency Matrix) or other matrix representation of sequence motifs.
    :param delimiter: delimiter character. Default=None meaning whitespace
    :param skip: skip lines starting with this character
    :return: numpy or pandas array, list of arrays, or dict with arrays
    """
    arrays, names = [], []
    text_lines, number_lines = [], []
    
    with File.as_handle(handleish) as infile:
        for line in infile:
            if line.startswith(skip): continue
            line = line.strip()
            try: # are we at a row of numbers?
                [float(l) for l in line.split(delimiter)]
            except ValueError:
                if number_lines: # we just started reading a new text header
                    array, name = _read_motif(text_lines, number_lines, delimiter)
                    arrays.append(array)
                    names.append(name)
                    text_lines, number_lines = [], []
                text_lines.append(line)
            else:
                number_lines.append(line)
    
    if len(arrays) == 1: return arrays[0]
    if all(name is None for name in names): return arrays
    if any(name is None for name in names):
        raise IOError("Some arrays in the motif file lacks naming.")
    return dict(zip(names, arrays))


def _read_motif(text_lines, number_lines, delimiter=None):
    """
    Read a single motif entry
    :param text_lines: list of strings. The text lines where the first line is name and last line can be alphabet
    :param number_lines: list of strings. First column might be position indices.
    :return: numpy or pandas array, string name or None
    """
    name = None if len(text_lines) == 0 else text_lines[0]
    array = [ls.split(delimiter) for ls in number_lines]
    # is the first column integers?
    try: [int(row[0]) for row in array]
    except ValueError:
        array = np.asarray(array, dtype=float)
    else:
        # is the whole array actually integers or only the first column?
        try: [[int(cell) for cell in row] for row in array]
        except ValueError: # only the first column is integers and the rest are floats. Remove the first column.
            array = np.asarray([row[1:] for row in array], dtype=float)
        else: # the whole matrix is integers. Read as integer instead of float.
            array = np.asarray(array, dtype=int)
    
    # is an alphabet provided?
    if len(text_lines) > 1:
        alphabet = text_lines[-1]
        if len(alphabet) == array.shape[1]:
            alphabet = list(alphabet)
        else:
            alphabet = alphabet.split()
            # in case there is a name provided for an position index column
            if len(alphabet) == array.shape[1] + 1:
                alphabet = alphabet[1:]
            # not an alphabet, doesn't match in number of cells
            elif len(alphabet) != array.shape[1]:
                return array, name
        
        # a valid alphabet should only be letters, and all letters should have the same case
        if re.fullmatch("[a-z]+|[A-Z]+", "".join(alphabet)):
            array = pd.DataFrame(array, columns=alphabet)
    
    return array, name