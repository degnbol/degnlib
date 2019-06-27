#!/usr/bin/env python3
import numpy as np
import pandas as pd

"""
This script is for utilities related to pandas tables.
Some functions are typical functions that are made to work the same on both numpy and pandas.
"""


def sum(array):
    """
    Sum over all values in either a numpy or pandas array
    :param array: numpy or pandas array
    :return: numpy number sum
    """
    try: return array.sum(skipna=True).sum()
    except TypeError: return array.sum()


def min(array, axis=None):
    try: return array.values.min(axis)
    except AttributeError: return array.min(axis)


def max(array, axis=None):
    try: return array.values.max(axis)
    except AttributeError: return array.max(axis)


def mean(array, axis=None):
    try: return array.values.mean(axis)
    except AttributeError: return array.mean(axis)


def median(array, axis=None):
    try: return np.median(array.values, axis)
    except AttributeError: return np.median(array, axis)


def std(array, axis=None):
    try: return array.values.std(axis)
    except AttributeError: return array.std(axis)


def index(array, idx):
    """
    Returns what you would like array[index] to return, but it doesn't when mixing pandas and numpy arrays.
    :param array: numpy or pandas array
    :param idx: numpy or pandas array
    :return: array with same format as input array
    """
    if is_pandas(array) and not is_pandas(idx):
        return array[pd.DataFrame(idx, columns=array.columns, index=array.index)]
    if not is_pandas(array) and is_pandas(idx):
        return array[idx.values]
    return array[idx]


def concat(arrays):
    """
    Concat arrays assumed to be 2D along axis 0.
    :param arrays: collection of pandas DataFrames or numpy arrays
    :return: pandas DataFrame or numpy array
    """
    try: return pd.concat(arrays)
    except TypeError: return np.concatenate([np.atleast_2d(a) for a in arrays])


def concat_pandas(arrays, group=""):
    """
    Concat pandas tables by adding extra rows.
    Optionally a new column is added differentiating between each table.
    :param arrays: collection of pandas arrays, if dict, the keys can be used to differentiate them as new column.
    :param group: string name of the new column that groups tables. Ignore to not add.
    :return: 
    """
    if not group: return pd.concat(arrays)
    return pd.concat(arrays, names=[group]).reset_index(level=0)


def col(table, column):
    """
    Get the column of table either specified by key or int index
    :param table: pandas dataframe
    :param column: 
    :return: column
    """
    try: return table[column]
    except KeyError: return table.iloc[:, int(column)]


def guess_col(table, column_options):
    """
    Get a column from a table flexibly.
    :param table: numpy array or pandas
    :param column_options: list of possible column names or int indexes to try.
    :return: column
    """
    if is_pandas(table):
        for column_option in column_options:
            if column_option in table:
                return col(table, column_option)
    else:
        for column_option in column_options:
            try: return table[:, column_option]
            except IndexError: pass
            


def get_columns(array):
    """
    Get column names from an array assumed to be a 2D table
    :param array: pandas or numpy
    :return: Index or list
    """
    try: return array.columns
    except AttributeError: return list(range(np.atleast_2d(array).shape[1]))


def is_fully_named_pandas(array):
    """
    Return whether array is a pandas DataFrame with both index and column names 
    which are not the default RangeIndex.
    :param array: 
    :return: bool
    """
    try:
        return not isinstance(array.index, pd.RangeIndex) and \
               not isinstance(array.columns, pd.RangeIndex)
    except AttributeError:
        return False


def to_pandas(array, index=None, columns=None, digits=3):
    """
    Create a pandas array optionally using incrementing index and column names
    :param array: numpy array or pandas array
    :param index: string index identifier or list of index names
    :param columns: string column identifier or list of column names
    :param digits: int number of digits to use for incremented naming
    :return: pandas DataFrame
    """
    l_index, l_columns = array.shape
    if index is not None:
        try:
            index = pd.Index(index)
        except TypeError:
            index = [index + "{:0{digits}d}".format(i, digits=digits) for i in range(l_index)]
    if columns is not None:
        try:
            columns = pd.Index(columns)
        except TypeError:
            columns = [columns + "{:0{digits}d}".format(i, digits=digits) for i in range(l_columns)]

    try:  # make sure to handle the case of array being pandas
        array.index = index
        array.columns = columns
    except AttributeError:
        array = pd.DataFrame(array, index=index, columns=columns)
    finally:
        return array


def to_edges(array, threshold=0.):
    """
    Convert an array to DataFrame of edges, using a cutoff to remove weak connections. 
    The values in the array are put in a column named "weight"
    :param array: pandas array, column names are from nodes, index names are target nodes
    :param threshold: float threshold. keep edge with weight x if abs(x) > threshold
    :return: pandas DataFrame
    """
    return pd.DataFrame(list(yield_edges(array, threshold=threshold)), columns=["source", "target", "weight"])


def yield_edges(array, threshold=0.):
    """
    Yield edges from array. Optional threshold can be used to ignore weak connections.
    :param array: pandas array, column names are from nodes, index names are target nodes
    :param threshold: float threshold. yield edge with weight x if abs(x) > threshold
    :return: generator [source, target, weight]
    """
    for source in array:
        for target in array.index:
            weight = array[source][target]
            if abs(weight) > threshold:
                yield [source, target, weight]


def arrays_to_edges(arrays, threshold=0., group=""):
    """
    Use multiple arrays where edges are taken from all if they are stronger than a threshold.
    Optionally values from each group get a descriptor added to a new grouping column to tell them apart.
    :param arrays: collection of arrays, use dict so dict keys can be used as the descriptor of the array.
    :param threshold: float threshold to filter edge strength.
    :param group: string name to use for a new column to tell original arrays apart.
    :return: pandas DataFrame
    """
    try:
        arrays = {k: to_edges(a, threshold=threshold) for k, a in arrays.items()}
    except AttributeError:
        arrays = [to_edges(a, threshold=threshold) for a in arrays]
    return concat_pandas(arrays, group)


def to_nodes(names, **properties):
    """
    Convert a collection of names to pandas DataFrame with columns "name", and keys from properties argument.
    :param names: list or other collection
    :param properties: keyword properties, e.g. type="pk"
    :return: pandas DataFrame
    """
    nodes = pd.DataFrame(names, columns=["name"])
    for k, v in properties.items(): nodes[k] = v
    return nodes


def names_to_nodes(names):
    """
    Use multiple name lists.
    Optionally values from each group get a descriptor added to a new grouping column to tell them apart.
    :param names: collection of name collections, e.g. dict of strings.
    use dict so dict keys can be used as the descriptor of the list elements.
    :return: pandas DataFrame
    """
    return concat_pandas({k: to_nodes(n) for k, n in names.items()}, group="type")


def is_pandas(array):
    return hasattr(array, "columns")


def remove_column_index(array, index):
    """
    Drop a range of columns from a pandas dataframe
    :param array: pandas dataframe
    :param index: iterable e.g. range or list or 1D array
    :return: array with the columns determined by index removed
    """
    columns = np.asarray(array.columns)[index]
    return array.drop(columns, axis=1)


def remove_row_index(array, index):
    """
    Drop a range of rows from a pandas dataframe
    :param array: pandas dataframe
    :param index: iterable e.g. range or list or 1D array
    :return: array with the rows determined by index removed
    """
    rows = np.asarray(array.index)[index]
    return array.drop(rows, axis=0)


def insert_column(array, index, column, value):
    """
    Insert a column in a pandas dataframe
    :param array: pandas dataframe
    :param index: position to insert the column in
    :param column: string name of column to insert
    :param value: value to insert in the row
    :return: pandas dataframe
    """
    # we want to not do inline to be consistent with the insert_row function
    array = array.copy()
    array.insert(index, column, value)
    return array


def insert_row(array, index, row, value):
    """
    Insert a row in a pandas dataframe
    :param array: pandas dataframe
    :param index: position to insert the row in
    :param row: string name of row to insert
    :param value: value to insert in the row
    :return: pandas dataframe
    """
    # there's something weird happening if you use "..." as pandas index
    if row == "...": row = ".."
    insert = pd.DataFrame(value, columns=array.columns, index=[row])
    return pd.concat((array.iloc[:index, ], insert, array.iloc[index:, ]))


def iloc(arr):
    """
    Like iloc of pandas but also works if we are using a numpy array
    :param arr: numpy or pandas
    :return: 
    """
    try: return arr.iloc
    except AttributeError: return arr

