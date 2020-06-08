#!/usr/bin/env python3
import argparse
from pathlib import Path
from Bio.File import as_handle
from degnutil import argument_parsing as argue
from degnutil.string_util import has_match
from degnutil.input_output import log
from degnutil.path_util import exists

def get_parser():
    parser = argparse.ArgumentParser(description="Match against motif entries, e.g. select a subset of the motifs in the file.")
    argue.inoutfile(parser)
    parser.add_argument("-p", "--pattern", nargs="+", default=None, help="Text(s) to match. Can be each line in a file.")
    parser.add_argument("-H", "--header", default=False, nargs="?", const=True, 
                        help="Indicate a header is present. "
                             "A value can be provided if the header is not a single line. "
                             "It can be a character present as the first character in header lines (e.g. #). "
                             "It can also be a character first present at the end of the header lines, "
                             "e.g. '' to mean an empty line is present after the header lines. "
                             "Can also be an integer to indicate number of header lines.")
    parser.add_argument("-t", "--to", help="Grep from match until this text (e.g. '' for grepping until empty line).")
    parser.add_argument("-e", "--exclusive", action="store_true", help="Exclude -t/--to lines from being shown.")
    return parser


def parse_args(args):
    if args.pattern is not None: 
        if len(args.pattern) == 1:
            if exists(args.pattern[0]):
                args.pattern = Path(args.pattern[0]).read_text().split('\n')
        args.pattern = '|'.join([p for p in args.pattern if p != ''])  # make regex and filter empty match

    try: args.header = int(args.header)
    except ValueError: pass
    if args.header in [r'\n', '']: args.header = "\n"
    if args.to in [r'\n', '']: args.to = "^\n$"
    return argue.parse_inoutfile(args)


def main(args):
    args = parse_args(args)
    
    printing = False
    
    with as_handle(args.infile) as infile, as_handle(args.outfile, 'w') as outfile:
        
        if args.header is not False:
            # reading header
            if args.header is True: outfile.write(next(infile))
            elif isinstance(args.header, int):
                for _ in range(args.header):
                    outfile.write(next(infile))
            else:  
                header_found = False
                i_header = 0  # cannot use enumerate here
                for line in infile:
                    if line.startswith(args.header):
                        header_found = True
                        outfile.write(line)
                        i_header += 1
                    elif not header_found:
                        outfile.write(line)
                        i_header += 1
                    else:
                        # we are no longer looking at a header line
                        if has_match(args.pattern, line):
                            outfile.write(line)
                            printing = True
                log.info("Header read for {} lines.".format(i_header))
        
        if args.to is None:
            for line in infile:
                if has_match(args.pattern, line):
                    outfile.write(line)
        else:
            # printing lines between args.pattern and args.to matches.
            for line in infile:
                if not printing: printing = has_match(args.pattern, line)
                if printing:  # We are at or after a args.pattern match. cannot be replaced with 'else' statement.
                    # look for args.to. If it is at the same line as args.pattern then we keep printing.
                    printing = not has_match(args.to, line) or has_match(args.pattern, line)
                    # if we found args.to we only print on inclusive setting.
                    if printing or not args.exclusive: outfile.write(line)
                               
        

if __name__ == '__main__':
    main(get_parser().parse_args())

