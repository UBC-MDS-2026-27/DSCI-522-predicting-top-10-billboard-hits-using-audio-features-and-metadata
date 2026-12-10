# Tests for src/check_correlations.py

import os
import sys

import pandas as pd
import pandera.pandas as pa
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.check_correlations import check_correlations

FEATURES = ["a", "b"]


@pytest.fixture
def weak_df():
    """Two features with weak correlations to each other and to the target."""
    return pd.DataFrame(
        {
            "a": [1, 2, 3, 4, 5, 6],
            "b": [3, 1, 4, 6, 2, 5],
            "top_10": [0, 1, 0, 1, 1, 0],
        }
    )


# Normal case 1: weak correlations pass and the data comes back unchanged
def test_weak_correlations_pass(weak_df):
    result = check_correlations(weak_df, FEATURES, "top_10")
    pd.testing.assert_frame_equal(result, weak_df)


# Normal case 2: a feature that copies the target fails Check 10
def test_strong_target_correlation_fails(weak_df):
    df = weak_df.assign(a=weak_df["top_10"] * 2)
    with pytest.raises(pa.errors.SchemaError, match="top_10"):
        check_correlations(df, FEATURES, "top_10")


# Normal case 3: two features that move together fail Check 11
def test_strong_feature_correlation_fails(weak_df):
    df = weak_df.assign(b=weak_df["a"] * 10)
    with pytest.raises(pa.errors.SchemaError, match="Two features"):
        check_correlations(df, FEATURES, "top_10")


# Edge case 1: a column with one value has no correlation, so it is ignored
def test_constant_column_passes(weak_df):
    df = weak_df.assign(b=7)
    result = check_correlations(df, FEATURES, "top_10")
    pd.testing.assert_frame_equal(result, df)


# Edge case 2: a correlation exactly at the threshold fails
def test_correlation_at_threshold_fails(weak_df):
    with pytest.raises(pa.errors.SchemaError):
        check_correlations(
            weak_df.assign(b=weak_df["a"]), FEATURES, "top_10", threshold=1
        )


# Error case 1: input that is not a data frame
def test_not_a_dataframe_raises():
    with pytest.raises(TypeError, match="DataFrame"):
        check_correlations([[1, 2], [3, 4]], FEATURES, "top_10")


# Error case 2: a column that is not in the data frame
def test_missing_column_raises(weak_df):
    with pytest.raises(ValueError, match="not found"):
        check_correlations(weak_df, ["a", "tempo"], "top_10")


# Error case 3: a threshold outside 0 to 1
def test_bad_threshold_raises(weak_df):
    with pytest.raises(ValueError, match="threshold"):
        check_correlations(weak_df, FEATURES, "top_10", threshold=1.5)
