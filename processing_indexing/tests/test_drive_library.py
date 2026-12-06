"""Unit tests for the local Drive-library lexical index.

The tokenizer is the matcher for every query that reaches this path, so it
must keep the same information an operator would type: camera numbers, dates,
and times are digits, not decoration.
"""
from processing_indexing.drive_library import tokenize


def test_tokenize_keeps_digits():
    assert tokenize("Camera 01 at 20260806 14:30") == [
        "camera",
        "01",
        "at",
        "20260806",
        "14",
        "30",
    ]


def test_tokenize_keeps_unicode_letters():
    assert tokenize("नमस्ते दुनिया") == ["नमस्ते", "दुनिया"]


def test_tokenize_is_lowercase_and_drops_punctuation():
    assert tokenize("Red CAR, parked!") == ["red", "car", "parked"]
