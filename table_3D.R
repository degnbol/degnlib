#!/usr/bin/env Rscript
# convert a regular "2D" table into a "3D" table.
# by 2D or 3D I mean whether there are multiple values stored in each field of the table.
# if the table is 2D there is only one value delimiter (e.g. tab), if it is 3D there will be 2 delimiters 
# (e.g. tab separated fields, and comma separated values within fields.)
# currently written to assume tab separated file with comma separated values within fields.
# USAGE: table_3D.R by_column_name < infile.tsv > outfile.tsv
# infile has a file header (outfile will get the same header).
# Argument by_column_name: 
#   1 positional argument required to specify a column where rows are collapsed for each unique value in said column 
#   (data.table "by" parameter).
library(data.table)

# collapse with a delimiter unless all values are identical
collapse_column = function(values, delimiter=",") {
    if(all(values == values[1])) {
        values[1]
    } else {
        paste0(values, collapse=delimiter)
    }
}

# apply collapse_column to a data.table for each unique value in a selected "by" column
get_collapsed = function(col, by, DT, delimiter=",") {
    DT[, .(out=collapse_column(get(col), delimiter)), by=get(by)]$out
}

# debug
if(F) {
    infile = fread("~/biosustain/enrichment/N_Acetylcysteine_fisher_genes.tsv")
    by = "GO"
}
infile = fread("cat /dev/stdin")
by = commandArgs(T)[1]


out = data.table(sapply(colnames(infile), get_collapsed, by, infile))
fwrite(out, sep="\t")
