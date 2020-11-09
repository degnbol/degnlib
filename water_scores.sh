#!/usr/bin/env zsh
# install water with conda install -c bioconda emboss
# water_scores.sh seqs.fa [-gapopen 10] [-gapextend 0.5] < infile.fa > scores.tsv
tmpfile=$RANDOM.tmp
outfile=out.$RANDOM.tmp

echo $'seq1\tseq2\tlength\tidentity\tgaps\tscore'

cat - | fasta.py table | while read line; do
    echo ">$line" | tr '\t' '\n' > $tmpfile
    water -auto -stdout $tmpfile ${=@} | grep -E '^# 1|^# 2|^# Length|^# Identity|^# Gaps|^# Score|^$' |
        sed $'s/:.* /\t/' | tr -d '# (%)' | mlr --ixtab --otsv --ips tab --headerless-csv-output cat
done

rm $tmpfile

