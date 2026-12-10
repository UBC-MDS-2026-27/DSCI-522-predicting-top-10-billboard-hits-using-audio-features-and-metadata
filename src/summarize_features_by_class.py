import pandas as pd


def summarize_features_by_class(df, target, features):
    """
    Count the rows and average each feature for each class of a target column.

    Parameters
    ----------
    df : pandas.DataFrame
        The data.
    target : str
        Name of the class column, e.g. "top_10".
    features : list of str
        Names of the numeric columns to average.

    Returns
    -------
    pandas.DataFrame
        One row per class, with the number of rows ("n") and the average of
        each feature, rounded to 2 decimals. Missing values are ignored.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")

    summary = df.groupby(target)[features].mean().round(2)
    summary.insert(0, "n", df[target].value_counts().sort_index())
    return summary
