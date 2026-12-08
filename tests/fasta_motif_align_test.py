"""Test ungapped alignment of sequences to motifs (fasta/fasta_motif_align.py)."""

import sys
from pathlib import Path

DATA = Path(__file__).parent / "test_data"
sys.path.insert(0, str(Path(__file__).parents[1] / "fasta"))
import fasta_motif_align
import pytest


@pytest.mark.xfail(
    strict=True,
    reason="Assigns a numpy array to SeqRecord.seq, which current Biopython rejects.",
)
def test_align(tmp_path: Path) -> None:
    outfile = tmp_path / "small.aln.fa"
    args = [str(DATA / "small.fa"), str(outfile), "-m", str(DATA / "empPPMs.tsv")]
    fasta_motif_align.main(fasta_motif_align.get_parser().parse_args(args))

    assert outfile.read_text() == (DATA / "small.correct.aln.fa").read_text()
