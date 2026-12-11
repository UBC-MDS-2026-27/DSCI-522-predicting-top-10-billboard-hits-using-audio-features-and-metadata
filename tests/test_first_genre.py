# Tests for src/first_genre.py

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.first_genre import first_genre


# Normal case 1: a comma-separated string returns the first genre
def test_comma_separated_string():
    result = first_genre("pop, dance pop, disco")
    assert result == "pop"


# Normal case 2: a string that looks like a list returns the first genre
def test_list_looking_string():
    result = first_genre("['dance pop', 'pop', 'boy band']")
    assert result == "dance pop"


# Edge case: an empty list "[]" returns NaN
def test_empty_list_string():
    result = first_genre("[]")
    assert pd.isna(result)


# Error case: a number is given instead of a character string
def test_not_a_genre():
    with pytest.raises(TypeError):
        first_genre(5)
