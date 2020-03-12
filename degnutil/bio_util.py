#!/usr/bin/env python3

"""
This script is for utilities related to bio, specifically the Bio package.
"""

from Bio.SeqRecord import SeqRecord


def copy_seq(record):
    return SeqRecord(record.seq, record.id, record.name, record.description, record.dbxrefs, 
                     record.features, record.annotations, record.letter_annotations)



