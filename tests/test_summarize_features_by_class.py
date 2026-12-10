import pandas as pd
import pytest

from src.summarize_features_by_class import summarize_features_by_class

# Two songs in each class
df = pd.DataFrame({"top_10": [0, 0, 1, 1], "energy": [0.2, 0.4, 0.6, 1.0]})


# counts the songs in each class
def test_counts_songs_in_each_class():
    result = summarize_features_by_class(df, "top_10", ["energy"])
    assert list(result["n"]) == [2, 2]


# averages the feature for each class
def test_averages_each_feature():
    result = summarize_features_by_class(df, "top_10", ["energy"])
    assert list(result["energy"]) == [0.3, 0.8]


# missing value is left out of the average
def test_ignores_missing_values():
    df_missing = pd.DataFrame({"top_10": [0, 0, 1], "energy": [0.2, None, 0.6]})
    result = summarize_features_by_class(df_missing, "top_10", ["energy"])
    assert list(result["energy"]) == [0.2, 0.6]


# the data is not a DataFrame
def test_not_a_dataframe():
    with pytest.raises(TypeError):
        summarize_features_by_class([0, 1], "top_10", ["energy"])
