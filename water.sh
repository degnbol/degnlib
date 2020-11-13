#!/usr/bin/env zsh
# install water with conda install -c bioconda emboss
# water.sh seqs.fa [-gapopen 10] [-gapextend 0.5] < infile.fa > outfile
tmpfile=$RANDOM.tmp
cat - | fasta.py table | while read line; do
    echo ">$line" | tr '\t' '\n' > $tmpfile
    water -auto -stdout $tmpfile ${=@}
done

rm $tmpfile

