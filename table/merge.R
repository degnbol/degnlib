#!/usr/bin/env Rscript
# Merge two tables. Currently only left outer join.
# read left_table from stdin and write to stdout with tab separation.
library(data.table)
library(optparse)

arg_parser = OptionParser("merge.R [options] right_table < left_table > outfile", 
			  description="Left join, i.e. right_table values will annotate rows in left_table.",
			  option_list=list(
    make_option(c("-H", "--header"), action="store_true", default=F, help="Set flag to indicate file headers (both files)."),
    make_option(c("-i", "--index"), type="integer", default=1, help="Integer index (default=1) of columns to match in infile. Ignored if -H/--header."),
    make_option(c("-q", "--quiet"), action="store_true", default=F, help="Set flag to print no messages."),
    make_option(c("-s", "--sub"), action="store_true", default=F, 
                help="Set flag to substitute instead of merge, i.e. unmatched columns of right_table are put in place of matched columns of left_table."),
    make_option(c("-c", "--copy"), action="store_true", default=F, 
                help="Set flag to copy values from left_table in cases where there is no match in right_table."),
    make_option(c("-f", "--filter"), action="store_true", default=F, 
                help="Set flag to filter out rows where there is no match in right_table. Not compatible with -c/-copy."),
    make_option(c("--cartesian"), action="store_true", default=F, help="Allow cartesian.")
))
arguments = parse_args(arg_parser, positional_arguments=1)
opts = arguments$options

left.DT = fread("cat /dev/stdin", header=opts$header)
right.DT = fread(arguments$args, header=opts$header)

if(!opts$header) {
    by.x = colnames(left.DT)[opts$index]
    by.y = colnames(right.DT)[1]  # V1
} else {
    by.x = by.y = intersect(colnames(left.DT), colnames(right.DT))
    if(!opts$quiet) {
        message("by.x = by.y = ", paste(by.x, collapse=", "))
    }
}
# for some reason an int column has been string in one file and int in another
for(c in by.x) left.DT[[c]] = as.character(left.DT[[c]])
for(c in by.y) right.DT[[c]] = as.character(right.DT[[c]])

new_cols = colnames(right.DT)[!colnames(right.DT)%in%colnames(left.DT)]
# create temporary column to indicate matches
right.DT$.MATCH = T

outfile = merge(left.DT, right.DT, by.x=by.x, by.y=by.y, all.x=T, sort=F, suffixes=c(".old", ""), allow.cartesian=opts$cartesian)

nomatch = is.na(outfile$.MATCH)
outfile[,.MATCH:=NULL]
if(any(nomatch)) {
    if(!opts$quiet) 
        message(sum(nomatch), " not matched out of ", length(nomatch), " (", formatC(mean(nomatch)*100, 3, format="f", drop0trailing=T), "%).")
    
    if(opts$filter) outfile = outfile[!nomatch]
}

if(opts$copy && any(nomatch)) {
    if(length(by.x) > 1 || length(new_cols) > 1) {
        stop("Copying old values to replacement column only written for single column substitution.")
    }
    if(opts$filter) {
        stop("-f/--filter not compatible with -c/--copy.")
    }
    # copy values from left_table into new columns if there was no match found in right_table
    outfile[nomatch, eval(new_cols):=get(by.x)]
}

if(opts$sub) {
    # reorder so new columns are put in place of the match column
    cols = colnames(outfile)
    # insert at first match column if there are multiple
    after = which(cols%in%by.x)[1]-1
    cols = append(cols[!cols%in%c(by.x, new_cols)], new_cols, after=after)
    # subset that removes and reorders
    outfile = outfile[,..cols]
}
fwrite(outfile, sep="\t", col.names=opts$header)
