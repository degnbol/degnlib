from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord

from degnlib import string_util as st

"""
This script is for testing if string functions are working.
"""


def test_parse_number() -> None:
    assert st.parse_number("3") == 3
    assert st.parse_number(3) == 3
    assert st.parse_number(3.5) == 3.5
    assert st.parse_number("3.1") == 3.1
    assert st.parse_number("3.0") == 3.0
    assert isinstance(st.parse_number("3.0"), float)


def test_parse_value() -> None:
    assert st.parse_value("3") == 3
    assert st.parse_value(3) == 3
    assert st.parse_value("3.1") == 3.1
    assert st.parse_value("3.0") == 3.0
    assert isinstance(st.parse_value("3.0"), float)
    assert st.parse_value("hej") == "hej"
    assert st.parse_value("4.d") == "4.d"


def test_substring() -> None:
    seq = "ABDJSDKSHDKHDKSJHD"
    assert st.substring(seq, 3, 6, 1) == "DJSD"
    assert st.substring(seq, 3, 6, 1, 1) == "BDJSDK"
    assert st.substring(seq, 3, -2) == ""
    assert st.substring(seq, 3, -2, 0, 2) == ""
    assert st.substring(seq, -3, 7) == st.substring(seq, 0, 7)
    assert st.substring(seq, -3, 7, 0, 1) == st.substring(seq, 0, 8)


def test_count_uppercase() -> None:
    assert st.count_uppercase("aBc-DE.") == 3
    assert st.count_uppercase(Seq("aBc-DE.")) == 3
    assert st.count_uppercase(SeqRecord(Seq("aBc-DE."))) == 3
    assert st.count_uppercase("abc") == 0


def test_delete_lowercase() -> None:
    assert st.delete_lowercase("aBc-DE.f") == "B-DE."
    assert st.delete_lowercase(Seq("aBc-DE.f")) == "B-DE."
    assert st.delete_lowercase(SeqRecord(Seq("aBc-DE.f"))) == "B-DE."
