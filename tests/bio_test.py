from Bio.Seq import Seq

from degnlib import bio_util as bio


def test_insertion_index() -> None:
    assert bio.insertion_index("..xx.x..").tolist() == [
        False,
        False,
        False,
        False,
        True,
        False,
        False,
        False,
    ]
    assert bio.insertion_index(Seq("x..x")).tolist() == [False, True, True, False]
