#!/usr/bin/env zsh
# USAGE
# lengths.sh < infile > outfile or cat infile | lengths.sh > outfile
while IFS= read -r line; do
  echo ${#line}
done
