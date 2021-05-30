#!/usr/bin/env zsh
# using mlr to cat tsv tables. The reorder is key, mlr cat doesn't reorder columns to make a cat work.
mlr --tsv reorder -f <(head -n1 $1 | tr '\t' ',') $@ # STDOUT

