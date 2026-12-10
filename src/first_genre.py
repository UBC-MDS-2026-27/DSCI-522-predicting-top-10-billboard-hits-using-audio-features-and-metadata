# first_genre.py
# Function used in scripts/clean_split_data.py to keep one genre per song.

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
    pass
