#!/usr/bin/env python3

"""
This script is for utilities related to bio, specifically the Bio package.
"""
from Bio import SeqIO, File
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from numpy import ndim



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
    

