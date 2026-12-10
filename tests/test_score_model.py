import os
import sys
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.score_model import score_model


# Normal case 1: perfect predictions
def test_perfect_predictions():
    result = score_model([0, 1, 0, 1], [0, 1, 0, 1])

    assert result == {
        "Accuracy": 1.0,
        "Precision": 1.0,
        "Recall": 1.0,
        "F1": 1.0,
    }


# Normal case 2: partially correct predictions
def test_partial_predictions():
    result = score_model([0, 1, 0, 1], [0, 1, 1, 0])

    assert result == {
        "Accuracy": 0.5,
        "Precision": 0.5,
        "Recall": 0.5,
        "F1": 0.5,
    }


# Edge case: no positive predictions
def test_no_positive_predictions():
    result = score_model([0, 1, 0, 1], [0, 0, 0, 0])

    assert result == {
        "Accuracy": 0.5,
        "Precision": 0.0,
        "Recall": 0.0,
        "F1": 0.0,
    }


# Error case: inputs have different lengths
def test_different_lengths():
    with pytest.raises(ValueError, match="same length"):
        score_model([0, 1, 0], [0, 1])