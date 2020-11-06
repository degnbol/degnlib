#!/usr/bin/env zsh
# install water with conda install -c bioconda emboss
# water.sh seqs.fa [-gapopen 10] [-gapextend 0.5] < infile.fa > scores.tsv
tmpfile=$RANDOM.tmp
outfile=out.$RANDOM.tmp
cat - | fasta.py table | while read line; do
    echo ">$line" | tr '\t' '\n' > $tmpfile
    water -auto -stdout -aformat score $tmpfile ${=@} >> $outfile
done

grep -v '^$' $outfile | grep -v '^#' | tr ' ' '\t' | tr -d '()' | cat <(echo $'seq1\tseq2\tlength\tscore') -

rm $tmpfile $outfile

