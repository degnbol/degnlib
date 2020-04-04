#!/usr/bin/env python3

"""
This script is for utilities related to bio, specifically the Bio package.
"""
import sys
from Bio import SeqIO, File
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from Bio.PDB import PDBParser
from Bio.Data import IUPACData
from numpy import ndim
from pathlib import Path


def get_three2one():
    """
    Inspired by Bio.SeqUtils.seq1
    :return: dict
    """
    three2one = dict((k.upper(), v) for k, v in IUPACData.protein_letters_3to1_extended.items())
    three2one['TER'] = '*'
    return three2one


def three2one(seq, undef_code='X'):
    """
    
    :param seq: list of 3 letter codes 
    :param undef_code: code to use for unknown 3 letter codes
    :return: list of 1 letter codes
    """
    _three2one = get_three2one()
    try:
        return [_three2one[c.upper()] for c in seq]
    except KeyError:
        sys.stderr.write("Unknown codes: " + str([c for c in seq if c.upper() not in _three2one]) + '\n')
        return [_three2one.get(c.upper(), undef_code) for c in seq]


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
        # hetflag id[0] == ' ' means it is not water ('W') or a heterogen residue (regex 'H.*')
        # https://www.wwpdb.org/documentation/file-format-content/format33/sect4.html
        seq = [res.resname.strip() for res in chain if res.id[0] == ' ']
        # in the case of pdb files a 3 letter code will mean it is amino acids
        if all(len(l) == 3 for l in seq):
            yield "".join(three2one(seq)), chain.id, origin, 'prot'
        else:
            assert all(len(l) == 1 for l in seq), "Inconsistent code lengths (should be 3 or 1 in all cases)"
            yield "".join(seq), chain.id, origin, 'nucl'


