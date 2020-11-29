#!/usr/bin/env python3
import argparse
from degnutil import argument_parsing as argue, string_util as st
import pandas as pd
from xlsxwriter.table import Table
from xlsxwriter.worksheet import Worksheet
from warnings import warn
from pathlib import Path

# modify Table to allow for filtering

def filter_column(self, criteria):
    tokens = self._extract_filter_tokens(criteria)
    if not (len(tokens) == 3 or len(tokens) == 7):
        warn("Incorrect number of tokens in criteria '%s'" % criteria)
    return self._parse_filter_expression(criteria, tokens)

def _write_auto_filter(self):
    """Extend Table to show active filters by copying code from Worksheet."""
    autofilter = self.properties.get('autofilter', 0)
    col_id = self.properties.get('col_id', 0)
    criteria = self.properties.get('criteria', 0)
    if not autofilter: return

    if not criteria:
        self._xml_empty_tag('autoFilter', [('ref', autofilter)])
    else:
        tokens = self.filter_column(criteria)
        self._xml_start_tag('autoFilter', [('ref', autofilter)])
        self._xml_start_tag('filterColumn', [('colId', col_id)])
        self._write_custom_filters(tokens)
        self._xml_end_tag('filterColumn')
        self._xml_end_tag('autoFilter')

# add filtering to the table auto filter writer
Table._extract_filter_tokens = Worksheet._extract_filter_tokens
Table._parse_filter_expression = Worksheet._parse_filter_expression
Table._parse_filter_tokens = Worksheet._parse_filter_tokens
Table._write_custom_filter = Worksheet._write_custom_filter
Table._write_custom_filters = Worksheet._write_custom_filters
Table.filter_column = filter_column
Table._write_auto_filter = _write_auto_filter


def get_parser():
    parser = argparse.ArgumentParser(description="Convert table file(s) into an excel file.")
    parser.add_argument('infile', nargs="*", default=[], help="Table(s) or text file(s).")
    argue.outfile(parser)
    parser.add_argument("-s", "--sheet", default=["Sheet1"], nargs="+",
                        help="Sheet name(s) for each infile. If sheet names are repeated then tables are concatenated in the same sheet.")
    parser.add_argument("-f", "--format", action="store_true", help="Format as table.")
    parser.add_argument("-c", "--criteria", nargs="+", help="Filtering criteria for each table, e.g. \"row <= 10\".")
    parser.add_argument("-p", "--prefix", nargs="+", help="File(s) to write just before infile(s) without gap.")
    parser.add_argument("--gap", type=int, default=1, help="How much gap to insert between concatenated tables. Default=1.")
    parser.add_argument("-a", "--args", help="Provide args in a table file where header is the long name of the arg.")
    parser.add_argument("-w", "--autofit", action="store_true", help="Try to adjust widths of columns to the table contents.")
    return parser


def parse_args(args):
    if args.args is not None:
        table = pd.read_table(args.args, sep="\t")
        for col in table:
            setattr(args, col.lstrip('-'), table[col])

    # we don't want to worry about accidentally forgetting a space at either end
    args.sheet = [s.strip() for s in args.sheet]
    if len(args.sheet) == 1:
        args.sheet = [args.sheet[0] for _ in args.infile]
    else:
        assert len(args.sheet) == len(args.infile)

    if args.criteria is not None and not args.format:
        raise NotImplementedError("Use -f/--format when filtering.")

    if args.criteria is None:
        args.criteria = [None for _ in args.infile]
    elif len(args.criteria) == 1:
        args.criteria = [args.criteria[0] for _ in args.infile]
    else:
        assert len(args.criteria) == len(args.infile)

    if args.prefix is None:
        args.prefix = [None for _ in args.infile]
    elif len(args.prefix) == 1:
        args.prefix = [args.prefix[0] for _ in args.infile]
    else:
        assert len(args.prefix) == len(args.infile)


def read_file(fname):
    """
    Read table or text file based on file ending.
    :param fname:
    :return: pandas or list of strings.
    """
    if fname is None or fname == '' or pd.isna(fname): return None
    try:
        if fname.endswith('.tsv'): return pd.read_table(fname)
        if fname.endswith('.csv'): return pd.read_csv(fname)
        if fname.endswith('.txt'): return Path(fname).read_text().splitlines()
    except:
        warn("Problem reading {}".format(fname))
        raise
    raise NotImplementedError("Unknown file format.")


def pd_parse_values(table):
    # in case of columns with both strings and numbers, the whole column will by default be string.
    # Let's instead have it contain numbers if the value can be parsed as one.
    if type(table) != pd.DataFrame: return table
    return table.applymap(st.parse_value)


def add_table(table, sheet_name, writer, startrow=0, startcol=0, format=False, criteria=None):
    table.to_excel(writer, sheet_name=sheet_name, index=False, startrow=startrow, startcol=startcol)
    sheet = writer.sheets[sheet_name]
    if format:
        t = format_as_table(table, sheet, startrow, startcol)
        if criteria:
            filter_table(table, t, sheet, criteria, startrow)


def add_text(lines, sheet_name, writer, startrow=0, startcol=0):
    if sheet_name in writer.sheets:
        sheet = writer.sheets[sheet_name]
    else:
        sheet = writer.book.add_worksheet(sheet_name)
        writer.sheets[sheet_name] = sheet

    for i, line in enumerate(lines):
        sheet.write(startrow+i, startcol, line)


def add(toadd, sheet_name, writer, startrow=0, startcol=0, format=False, criteria=None):
    if toadd is None: return 0
    if type(toadd) == pd.DataFrame:
        add_table(toadd, sheet_name, writer, startrow, startcol, format=format, criteria=criteria)
        return len(toadd) + 1  # +1 for header
    else:
        add_text(toadd, sheet_name, writer, startrow, startcol)
        return len(toadd)


def format_as_table(table, sheet, startrow=0, startcol=0, style='Table Style Light 8'):
    options = {'columns': [{'header': col} for col in table.columns], 'style': style}
    return sheet.add_table(startrow, startcol, startrow + table.shape[0], startcol + table.shape[1] - 1, options)


def filter_table(table, table_dict, sheet, criteria, startrow):
    table_dict['criteria'] = criteria
    criteria = criteria.split()
    col = criteria[0]
    try: table_dict['col_id'] = list(table).index(col)
    except ValueError:
        warn("{} not found among {}".format(col, list(table)))
        return
    # rename col to x in criteria
    criteria[0] = "x"
    criteria = " ".join(criteria)
    for i, x in enumerate(table[col]):
        if not eval(criteria):
            sheet.set_row(startrow + 1 + i, options={'hidden': True})


def autofit(sheet, tables, criteria=None, maximum=25, precision=3, extra=3):
    # filter
    if criteria is not None:
        tables = [t.loc[t.eval(criteria), :] for t in tables]

    floatfmt = "{:." + str(precision) + "f}"

    for i in range(max(t.shape[1] for t in tables)):
        width = 0
        for table in tables:
            if i < table.shape[1]:
                column = table.iloc[:, i]
                if column.dtype == float:
                    width = max(width, len(column.name), max(map(len, [floatfmt.format(v) for v in column])))
                else:
                    width = max(width, len(column.name), max(map(len, map(str, column))))

        sheet.set_column(i, i, min(width + extra, maximum))


def main(args):
    parse_args(args)

    infiles = [pd_parse_values(read_file(fname)) for fname in args.infile]
    prefixes = [pd_parse_values(read_file(fname)) for fname in args.prefix]

    sheets = {s: [] for s in args.sheet}
    for s, t, p, c in zip(args.sheet, infiles, prefixes, args.criteria):
        sheets[s].append([t, p, c])

    with pd.ExcelWriter(args.outfile, engine='xlsxwriter') as writer:
        for sheet_name, tpcs in sheets.items():
            startrow = 0
            for infile, prefix, criteria in tpcs:
                startrow += add(prefix, sheet_name, writer, startrow, format=args.format)
                startrow += add(infile, sheet_name, writer, startrow, format=args.format, criteria=criteria) + args.gap

            if args.autofit:
                tables = [tpc[0] for tpc in tpcs if type(tpc[0]) == pd.DataFrame]
                if len(tables) > 0:
                    autofit(writer.sheets[sheet_name], tables, criteria=criteria)


if __name__ == '__main__':
    main(get_parser().parse_args())


