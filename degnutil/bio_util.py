#!/usr/bin/env python3

"""
This script is for utilities related to bio, specifically the Bio package.
"""
from Bio import SeqIO, File
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from Bio.SeqUtils import seq1
from numpy import ndim
from Bio.PDB import PDBParser
from pathlib import Path

def sequence(seq, id, name="", description="", dbxrefs=None, features=None, annotations=None, letter_annotations=None):
    """
    Better default values. Can handle a string sequence.
    :param seq: 
    :param id: 
    :param name: 
    :param description: 
    :param dbxrefs: 
    :param features: 
    :param annotations: 
    :param letter_annotations: 
    :return: SeqRecord object.
    """
    # make sure seq is converted from string to Seq object if it is not already done.
    try: seq = Seq(seq)
    except TypeError: pass
    return SeqRecord(Seq, id, name, description, dbxrefs, features, annotations, letter_annotations)   


def copy_seq(record):
    return SeqRecord(record.seq, record.id, record.name, record.description, record.dbxrefs, 
                     record.features, record.annotations, record.letter_annotations)


def write(seqs, ids, handleish):
    """
    Write fasta format to file with unwrapped sequences.
    :param seqs: one or more string sequences
    :param ids: one or more string ids
    :param handleish: 
    :return: 
    """
    if ndim(seqs) == 0:
        seqs = [seqs]
        ids  = [ids]
    
    with File.as_handle(handleish, 'w') as handle:
        for seq, _id in zip(seqs, ids):
            handle.write(">{}\n{}\n".format(_id, seq))
    

def read_pdb(filename):
    return PDBParser().get_structure(Path(filename).stem, filename)


def yield_pdb_sequences(structure):
    """
    Get the sequence, chain name and residue index for the first letter 
    :param structure: pdb structure
    :return: iterator, each element is (string seq, string chain, int origin, string alphabet)
    """
    for chain in structure.get_chains():
        origin = chain.child_list[0].id[1]
        assert type(origin) is int
        seq = [res.resname.strip() for res in chain]
        # in the case of pdb files a 3 letter code will generally mean it is amino acids, 
        # although there can be exceptions e.g. GTP
        is_aa = all(len(l) == 3 for l in seq)
        if not is_aa: assert all(len(l) == 1 for l in seq), "Inconsistent coding lengths in sequence"
        seq = "".join(seq)
        if is_aa: seq = seq1(seq)
        
        yield seq, chain.id, origin, 'prot' if is_aa else 'nucl'


