# first_genre.py
# Function used in scripts/clean_split_data.py to keep one genre per song.

import ast

import numpy as np
import pandas as pd


def first_genre(val):
    """Return the first genre from a song's list of genres.

    Parameters
    ----------
    val : str, list, tuple or missing value
        A song's genre value from the `spotify_genre` column. It can be a
        string that looks like a list (e.g. "['dance pop', 'pop']"), a
        comma-separated string, a real list or tuple, or a missing value.

    Returns
    -------
    str or float
        The first genre as a string. Returns NaN (a float) if the value is
        missing or the list is empty.

    Raises
    ------
    TypeError
        If val is not a string, list, tuple or missing value (e.g. a number).

    Examples
    --------
    >>> first_genre("['dance pop', 'pop']")
    'dance pop'
    """
    # A real list or tuple: return the first item, or NaN if it's empty
    if isinstance(val, (list, tuple)):
        return val[0] if len(val) > 0 else np.nan

    # A missing value: return NaN
    if pd.isna(val):
        return np.nan

    # Anything that isn't a string by now is the wrong type: stop with an error
    if not isinstance(val, str):
        raise TypeError("val must be a string, list, tuple or missing value.")

    s = val.strip()

    # A string that looks like a list, e.g. "['dance pop', 'pop']"
    try:
        parsed = ast.literal_eval(s)
        if isinstance(parsed, (list, tuple)):
            return parsed[0] if len(parsed) > 0 else np.nan
    except (ValueError, SyntaxError):
        pass

    # A comma-separated string: take the part before the first comma
    if "," in s:
        return s.split(",")[0].strip().strip("'").strip('"')

    # Anything else: return the string as it is
    return s