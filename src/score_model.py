from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)
def score_model(y_true, y_pred):
    """Calculate evaluation metrics for a binary classification model.

    Parameters
    ----------
    y_true : array-like
        Actual binary labels (0 or 1).
    y_pred : array-like
        Predicted binary labels (0 or 1).

    Returns
    -------
    dict
        Accuracy, Precision, Recall, and F1 scores.

    Raises
    ------
    ValueError
        If the inputs are empty, have different lengths,
        or contain labels other than 0 and 1.

    Examples
    --------
    >>> score_model([0, 1, 0, 1], [0, 1, 0, 1])
    {'Accuracy': 1.0, 'Precision': 1.0, 'Recall': 1.0, 'F1': 1.0}
    """
    if len(y_true) != len(y_pred):
        raise ValueError("Inputs must have the same length.")

    if len(y_true) == 0:
        raise ValueError("Inputs must not be empty.")

    if not set(y_true).issubset({0, 1}) or not set(y_pred).issubset({0, 1}):
        raise ValueError("Labels must be either 0 or 1.")

    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "F1": f1_score(y_true, y_pred, zero_division=0),
    }