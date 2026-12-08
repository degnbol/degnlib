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

### alignment

| path | language | purpose | broken |
| --- | --- | --- | --- |
| alignment/alignment_consensus_location.py | Python | Convert locations relative to unaligned sequences into locations relative to consensus origin (0-indexed). |  |
| alignment/alignment_squeeze.py | Python | hmmalign will produce alignments where the terminal unmatched letters are moved outside consensus region. This function moves them into the consensus, next to the other letters where they actually are in the sequence. |  |
| alignment/water.sh | shell | Call emboss water for all-vs-all entries between two fasta files. |  |
| alignment/water_score.sh | shell | All-vs-all emboss water alignment scores as a table. |  |
| alignment/water_scores.sh | shell | All-vs-all emboss water length, identity, gaps and score as a table. |  |

### classify

| path | language | purpose | broken |
| --- | --- | --- | --- |
| classify/auc | Python | Calculate AUC. Intended to work as a mlr stats2 function. Table given as stdin or first arg. Writes table to stdout. |  |
| classify/precrecall.py | Python | Plot precision-recall curve and get average precision-recall score. | Imports read from rocauc.py, which no longer defines it. |
| classify/rocauc.py | Python | Plot ROC curve and get AUC. |  |

### fasta

| path | language | purpose | broken |
| --- | --- | --- | --- |
| fasta/fasta.jl | Julia | Run a Julia fasta tool as a subcommand (IC). |  |
| fasta/fasta_count_code.py | Python | Count number of occurrences of a code (letter) in each position. |  |
| fasta/fasta_delete_lower.py | Python | Delete lowercase letters from fasta. |  |
| fasta/fasta_filter_quality.py | Python | Filter out sequences of poor quality, stemming from bad alignment. |  |
| fasta/fasta_IC.jl | Julia | Information content of sequences, overall or grouped by sequence ID. |  |
| fasta/fasta_length.py | Python | Print length of each sequence. |  |
| fasta/fasta_map.py | Python | Add a field to seq descriptions from a table that maps from a currently present field to the new field. |  |
| fasta/fasta_motif_align.py | Python | Align sequences to motifs. Ungapped alignment, i.e. the sequences will not be broken into pieces. Each sequence is simply moved along each position of the motif for best match. |  |
| fasta/fasta_pad.py | Python | Pad something to one or both ends of sequences. |  |
| fasta/fasta_range.py | Python | Return ranges from each sequence. |  |
| fasta/fasta_replace.py | Python | Replace codes (characters). Default is random replacement from the alphabet found in the file. |  |
| fasta/fasta_split.py | Python | Split sequences at specific position(s) or between specific domains. |  |
| fasta/fasta_swalign.py | Python | Align with Smith-Waterman. |  |
| fasta/fasta_table.py | Python | Convert fasta to table. |  |
| fasta/fasta_three2one.py | Python | Convert sequences from 3-letter codes to 1-letter codes. |  |
| fasta/fasta_trim_lower.py | Python | Trim lowercase letters from sequences. Written originally for 'hmmalign --outformat A2M' output in order to trim what is outside the profileHMM consensus sequence. hmmalign can also do this with argument --trim, however we want to know how much was trimmed (see -0/--origin). |  |
| fasta/fasta_unwrap.py | Python | Write unwrapped sequences. |  |
| fasta/lengths.sh | shell | Print length of each line from stdin to stdout |  |

### graph

| path | language | purpose | broken |
| --- | --- | --- | --- |
| graph/graph_connected.py | Python | Get groups of connected nodes. |  |
| graph/open-xgmml | shell | Open .xgmml file(s) in Cytoscape. |  |
| graph/open-xgmml.py | Python | Import .xgmml networks into a running Cytoscape. |  |
| graph/xgmml2pdf.py | Python | Make .pdf export(s) from .xgmml file(s) using cytoscape. |  |

### hmmer

| path | language | purpose | broken |
| --- | --- | --- | --- |
| hmmer/hmmer_entropy.py | Python | Print entropy for each file. base=2. |  |

### motif

| path | language | purpose | broken |
| --- | --- | --- | --- |
| motif/logo.py | Python | Draw sequence logo. |  |
| motif/motif.jl | Julia | Run a Julia motif tool as a subcommand (align, echo). |  |
| motif/motif_align.jl | Julia | Align multiple motifs with restrictions to alignment length. Inspired by tomtom. |  |
| motif/motif_align.py | Python | Align multiple motifs (MMA) with restrictions to alignment length etc. Inspired by tomtom. |  |
| motif/motif_echo.jl | Julia | Read and write motifs unchanged; a template for new Julia motif subcommands. |  |
| motif/motif_mean.py | Python | Take mean of MEME file. |  |
| motif/motif_meme.py | Python | Convert a motif file to MEME format. |  |
| motif/motif_normalize.py | Python | Scale values in arrays so rows sum to 1. |  |
| motif/motif_offset.py | Python | Shift motifs by some offset by padding zeros upstream. Also pads zeros downstream so motifs match in length. |  |
| motif/motif_PPM2PFM.py | Python | Convert PPM to PFM. |  |
| motif/motif_tomtom.py | Python | Replicate of tomtom. Get optimal offsets for pairwise alignments of motifs and p-values. All vs All. Assumes all motif alphabets are identical. Reverse compliment and incomplete scores not implemented. |  |

### pdbx

| path | language | purpose | broken |
| --- | --- | --- | --- |
| pdbx/pdbx_fasta.py | Python | Extract all sequences from a pdb file including start index. |  |

### selex

| path | language | purpose | broken |
| --- | --- | --- | --- |
| selex/selex_delete_insertions.py | Python | Delete insertions in the consensus sequence of an alignment (selex from hmmalign). |  |
| selex/selex_table.py | Python | Convert selex to table. Currently without header. |  |

### shell

| path | language | purpose | broken |
| --- | --- | --- | --- |
| shell/perdir.sh | shell | perform code from inside multiple dirs. |  |
| shell/splitext.sh | shell | Split a path into root and extension. |  |
| shell/view.py | Python | A program intended to be like the unix command less but used for viewing tables. |  |

### table

| path | language | purpose | broken |
| --- | --- | --- | --- |
| table/merge.R | R | Merge two tables. Currently only left outer join. |  |
| table/mlr-uniqs | shell | See the unique values in each column of a .tsv file. |  |
| table/pd-cat | Python | Concatenate tables, matching columns by name. |  |
| table/table_2D.py | Python | Take a table that has multiple fields in each cell and make it into a "2D" table with a single field per cell. If a given row has n fields in one of the cells, then other cells in that row should have 1 or n fields. |  |
| table/table_3D.R | R | convert a regular "2D" table into a "3D" table. |  |
| table/table_dense.py | Python | Copy non-empty cells into empty cells below in order to fill all empty cells. WARNING: pandas have had issues with reading double quotes inside a field which I could not solve by changing reading params. One solution is tr them away and back after this call. |  |
| table/table_excel.py | Python | Convert table file(s) into an excel file. |  |
| table/table_fasta.py | Python | Convert a table to fasta. |  |
| table/table_replace.py | Python | Replace a substring inside cells. E.g. useful to remove newlines inside cells. |  |
| table/table_row_length.py | Python | Show or fix row lengths, which is the number of cells in a row. |  |
| table/table_unjag.sh | shell | unjag a single column from a table. |  |
| table/table_unjag2.sh | shell | unjag two paired columns from a table. |  |
| table/view_table.py | Python | A program intended to be like the unix command less but used for viewing tables. |  |

### text

| path | language | purpose | broken |
| --- | --- | --- | --- |
| text/chars | shell | split stdin into each character. |  |
| text/text_grep.py | Python | Advanced grep. Match from and to patterns to extract range(s) of lines, and patterns from a file. |  |

### uniprot

| path | language | purpose | broken |
| --- | --- | --- | --- |
| uniprot/acc_to_pdb.sh | shell | Get PDB ids from uniprot accessions. |  |
