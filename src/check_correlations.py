# check_correlations.py
# Validation function for Checks 10 and 11 in scripts/clean_split_data.py.

import numpy as np
import pandas as pd
import pandera.pandas as pa


def check_correlations(df, features, target, threshold=0.9):
    """Check that no feature is too strongly correlated with the target or
    with another feature.

    Missing correlations (for example, from a column with only one value)
    are ignored.

    Parameters
    ----------
    df : pandas.DataFrame
        The data to check, such as the training set.
    features : list of str
        Names of the numeric feature columns.
    target : str
        Name of the target column.
    threshold : float, optional
        Largest absolute correlation allowed, between 0 and 1. A check
        fails when a correlation is equal to or above this value.
        Default is 0.9.

    Returns
    -------
    pandas.DataFrame
        The same data frame, unchanged, when both checks pass.

    Raises
    ------
    TypeError
        If df is not a pandas DataFrame.
    ValueError
        If a column is missing or threshold is not between 0 and 1.
    pandera.errors.SchemaError
        If a correlation is equal to or above the threshold.

    Examples
    --------
    >>> check_correlations(train_df, ["danceability", "energy"], "top_10")
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")
    missing = [col for col in [*features, target] if col not in df.columns]
    if missing:
        raise ValueError(f"Columns not found in df: {missing}")

    # Check 10: no feature is too strongly correlated with the target
    def no_strong_target_correlation(data):
        correlations = data[features].corrwith(data[target]).abs()
        return bool(np.nan_to_num(correlations.to_numpy()).max() < threshold)

    # Check 11: no two features are too strongly correlated with each other
    def no_strong_feature_correlation(data):
        correlations = data[features].corr().abs().to_numpy(copy=True)
        np.fill_diagonal(correlations, 0)
        return bool(np.nan_to_num(correlations).max() < threshold)

    schema = pa.DataFrameSchema(
        checks=[
            pa.Check(
                no_strong_target_correlation,
                error=f"A feature has a correlation of {threshold} or more with {target}",
            ),
            pa.Check(
                no_strong_feature_correlation,
                error=f"Two features have a correlation of {threshold} or more",
            ),
        ]
    )
    return schema.validate(df)
