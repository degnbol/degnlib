#!/usr/bin/env python3

"""
This script is for utilities related to bio, specifically the Bio package.
"""
import sys
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from Bio.PDB import PDBParser
from Bio.PDB.Polypeptide import PPBuilder
from Bio.Data.SCOPData import protein_letters_3to1
from Bio.File import as_handle
import numpy as np
from pathlib import Path


def three2one(seq3, undef_code='X'):
    """
    
    :param seq3: list of 3 letter codes 
    :param undef_code: code to use for unknown 3 letter codes
    :return: list of 1 letter codes
    """
    seq1 = [protein_letters_3to1.get(c.upper(), undef_code) for c in seq3]
    if 'X' in seq1:
        unknowns = np.unique([seq3[i] for i in range(len(seq3)) if seq1[i] == 'X'])
        sys.stderr.write("Unknown codes: " + str(unknowns) + '\n')
    return seq1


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



### IO ###


def write(seq, description, handle):
    """
    Write a fasta format entry.
    :param seq: 
    :param description: 
    :param handle: 
    :return: 
    """
    handle.write(">{}\n{}\n".format(description, seq))


def read_pdb(filename):
    return PDBParser().get_structure(Path(filename).stem, filename)


def yield_pdb_sequences(structure):
    """
    Get the sequence, chain name and residue index for the first letter.
    hetflag id[0] == ' ' means it is not water ('W') or a heterogen residue (regex 'H.*')
    https://www.wwpdb.org/documentation/file-format-content/format33/sect4.html
    :param structure: pdb structure
    :return: iterator, each element is (Seq seq, string chain, int origin, string alphabet)
    """
    ppb = PPBuilder()
    for chain in structure.get_chains():
        pps = ppb.build_peptides(chain)
        if len(pps) == 0:  # not amino acids
            seq = [res.resname.strip().ljust(3) for res in chain]
            waters = np.asarray(seq)=='HOH'
            n_waters = sum(waters)
            # remove water from end, it should not be found other places
            assert n_waters == sum(waters[len(seq)-n_waters:len(seq)]), "Not all waters are at the end"
            seq = three2one(seq[0:len(seq)-n_waters])
            # .rstrip(X) to remove trailing special atoms, e.g. MG, CA, ...
            yield ''.join(seq).rstrip('X'), chain.id, chain.child_list[0].id[1], 'nucl'
        else:
            # position of last residue in last peptide
            end = pps[-1][-1].id[1]
            seq = np.asarray(['-'] * end)
            for pp in pps:
                # -1 since it is 1-indexed
                pos = np.asarray([res.id[1] for res in pp]) - 1
                seq[pos] = list(pp.get_sequence())
            yield ''.join(seq).strip('-'), chain.id, pps[0][0].id[1], 'prot'


def read_selex(handleish):
    """
    Read a selex format file which is just a tab-separated file with name then sequence, 
    except sequences are potentially written in chunks, to avoid long lines
    :param handleish: filename or handle
    :return: ([str name, ...], [str seq, ...])
    """
    names, seqs = [], []
    with as_handle(handleish) as infile:
        # read first chunk of each record
        for line in infile:
            line = line.strip()
            if not line: break
            name, chunk = line.split()
            names.append(name)
            seqs.append(chunk)
        
        i = 0
        for line in infile:
            line = line.strip()
            if not line:
                i = 0
                continue
            name, chunk = line.split()
            assert name == names[i], "Name mismatch for selex format"
            seqs[i] += chunk
            i += 1
    
    return seqs, names
            
