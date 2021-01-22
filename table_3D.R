#!/usr/bin/env Rscript
# convert a regular "2D" table into a "3D" table.
# by 2D or 3D I mean whether there are multiple values stored in each field of the table.
# if the table is 2D there is only one value delimiter (e.g. tab), if it is 3D there will be 2 delimiters 
# (e.g. tab separated fields, and comma separated values within fields.)
# currently written to assume tab separated file with comma separated values within fields.
# USAGE: table_3D.R by_column_name [by_column_name2 ...] < infile.tsv > outfile.tsv
# infile has a file header (outfile will get the same header).
# Argument by_column_name: 
#   >=1 positional argument(s) required to specify a column where rows are collapsed for each unique value in said column 
#   (data.table "by" parameter).
suppressPackageStartupMessages(library(data.table))
library(optparse)

# collapse with a delimiter unless all values are identical
collapse_column = function(values, delimiter=" ") {
    if(all(values == values[1])) {
        values[1]
    } else {
        paste0(values, collapse=delimiter)
    }
}

# apply collapse_column to a data.table for each unique value in a selected "by" column
get_collapsed = function(col, by, DT, delimiter=" ") {
    DT[, .(out=collapse_column(get(col), delimiter)), by=by]$out
}

# debug
if(F) {
    infile = fread("~/biosustain/enrichment/human/fisher_genes.tsv", sep="\t", colClasses="character")
    by = c("GO", "drug")
}
arg_parser = OptionParser("table_3D.R by_column_name [by_column_name2 ...] < infile > outfile", 
                          option_list=list(
    make_option(c("-d", "--sep"), dest="delimiter", type="character", default="\t", help="Main file delimiter. Default=tab."),
    make_option(c("-D", "--sep2"), dest="delimiter2", type="character", default=" ", help="Value delimiter within cells. Default=space."),
    make_option(c("-f", "--force"), action="store_true", default=F, help="Do operation even if some of provided column names are not found in infile."),
    make_option(c("-q", "--quiet"), action="store_true", default=F, help="No warnings.")
))
arguments = parse_args(arg_parser, positional_arguments=c(1,Inf))
opts = arguments$options
# colClasses="character" so we don't parse numbers, etc. since the types doesn't matter
infile = fread("cat /dev/stdin", sep=opts$delimiter, colClasses="character")
by = arguments$args
for (b in by) {
    if (!any(b==colnames(infile))) {
	    if(!opts$force) {
		    stop(paste(b, "not found among col names"))
	    } else {
		    if(!opts$quiet) message(paste(b, "not found among col names"))
		    by = by[by != b]
	    }
    }
}
if(any(is.na(infile))) {
    narow = rowSums(is.na(infile)) > 0
    infile = infile[!narow]
    if(!opts$quiet) message(paste(sum(narow), "rows discard with NA"))
}

out = data.table(sapply(colnames(infile), get_collapsed, by, infile, opts$delimiter2))
fwrite(out, sep=opts$delimiter)

