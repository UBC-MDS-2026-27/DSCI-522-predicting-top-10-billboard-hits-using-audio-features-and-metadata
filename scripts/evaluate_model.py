# evaluate_model.py
# Evaluates the baseline and tuned logistic regression models on the test set.
# Saves a table of test scores (Table 3) and a confusion matrix (Figure 3).

import os
import pickle

import click
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)


@click.command()
@click.option(
    "--test-data",
    type=str,
    required=True,
    help="Path to the test data CSV, for example data/processed/df_final_test.csv.",
)
@click.option(
    "--dummy-model",
    type=str,
    required=True,
    help="Path to the saved baseline model, for example results/models/dummy_pipeline.pickle.",
)
@click.option(
    "--best-model",
    type=str,
    required=True,
    help="Path to the saved tuned model, for example results/models/logreg_pipeline.pickle.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save the results in, for example results.",
)
def main(test_data, dummy_model, best_model, write_to):
    """Evaluate both models on the test set and save Table 3 and Figure 3."""
    test_df = pd.read_csv(test_data)
    X_test = test_df.drop(columns=["top_10"])
    y_test = test_df["top_10"]

    with open(dummy_model, "rb") as f:
        dummy_pipe = pickle.load(f)
    with open(best_model, "rb") as f:
        best_pipe = pickle.load(f)

    # Table 3: test set scores for both models
    models = {
        "Dummy (most frequent)": dummy_pipe,
        "Logistic regression (tuned)": best_pipe,
    }
    rows = {}
    for name, model in models.items():
        y_pred = model.predict(X_test)
        rows[name] = {
            "Accuracy": accuracy_score(y_test, y_pred),
            "Precision": precision_score(y_test, y_pred, zero_division=0),
            "Recall": recall_score(y_test, y_pred),
            "F1": f1_score(y_test, y_pred),
        }
    table3 = pd.DataFrame(rows).T.round(3)

    os.makedirs(os.path.join(write_to, "tables"), exist_ok=True)
    table3.to_csv(os.path.join(write_to, "tables", "test_scores.csv"))

    # Figure 3: confusion matrix for the tuned model
    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_estimator(
        best_pipe,
        X_test,
        y_test,
        display_labels=["Not Top 10", "Top 10"],
        cmap="Blues",
        ax=ax,
    )
    ax.set_xlabel("Predicted outcome")
    ax.set_ylabel("Actual outcome")
    plt.tight_layout()

    os.makedirs(os.path.join(write_to, "figures"), exist_ok=True)
    fig.savefig(os.path.join(write_to, "figures", "confusion_matrix.png"), dpi=200)


if __name__ == "__main__":
    main()
