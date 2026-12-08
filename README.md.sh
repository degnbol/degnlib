#!/usr/bin/env zsh
set -euo pipefail
cd ${0:A:h}

cat <<'EOF'
# degnlib

Command-line tools for scientific work, mostly on sequences, motifs and tables.
Each folder is a domain of independent tools.

## Run

- Python tools are [uv](https://docs.astral.sh/uv/) scripts: each declares its
  dependencies inline (PEP 723), so `./fasta/fasta_table.py` runs from any directory.
- `<domain>.py` runs the tools of a domain as subcommands, e.g. `fasta.py table`.
  `fasta.py --help` lists them. For `fasta.py <TAB>` completion in zsh, add the
  domain folders to `path` and `completion/` to `fpath`.
- Julia tools are not subcommands of `<domain>.py`, since some verbs exist in both
  languages (`motif.py align`, `motif.jl align`).
- Julia tools run through `fasta/fasta.jl` and `motif/motif.jl`, with the Julia
  environment in the same folder. Run `julia --project=fasta -e 'using Pkg; Pkg.instantiate()'` once.

## Layout

- `degnlib/`: Python helper package that the Python tools share.
- `DegnLib.jl/`: Julia helper package that the Julia tools share.
- `dispatch.py`: the subcommand dispatcher; `<domain>/<domain>.py` links to it.
- `catalogue.tsv`: every tool, the source of the tables below (`./README.md.sh > README.md`).
- `table/excel/`: vendored [xls2csv](https://metacpan.org/release/KEN/xls2csv-1.07),
  under its own licence (same terms as Perl).

## Licence

GPL-3.0, see `LICENSE`.

## Tools
EOF

for domain in $(mlr --itsv --onidx --headerless-csv-output cut -f domain then uniq -g domain catalogue.tsv); do
    print "\n### $domain\n"
    mlr --itsv --omd filter -s domain=$domain '$domain == @domain' then cut -f path,language,purpose,broken catalogue.tsv
done
