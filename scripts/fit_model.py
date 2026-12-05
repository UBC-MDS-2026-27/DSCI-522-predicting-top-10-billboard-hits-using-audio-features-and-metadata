# fit_model.py
# Reads the training data, checks it (checks 4, 5 and 8), and fits two
# models: a baseline DummyClassifier and a logistic regression tuned with
# GridSearchCV. Saves Table 1 (cross-validation scores) as a .csv file and
# both fitted models as .pickle files.
#
# Usage:
# python scripts/fit_model.py --training-data data/processed/df_final_train.csv --output-dir results --seed 522

import pickle
from pathlib import Path

import click
import numpy as np
import pandas as pd
import pandera.pandas as pa
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC_FEATURES = [
    "danceability",
    "energy",
    "valence",
    "loudness",
    "tempo",
    "acousticness",
    "speechiness",
    "instrumentalness",
    "liveness",
    "spotify_track_duration_ms",
    "year",
]
CATEGORICAL_FEATURES = ["primary_genre"]
BINARY_FEATURES = ["spotify_track_explicit"]
TARGET = "top_10"
SCORING = ["accuracy", "precision", "recall", "f1"]


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data CSV, e.g. data/processed/df_final_train.csv",
)
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save Table 1 and the fitted models in, e.g. results",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the logistic regression.",
)
def main(training_data, output_dir, seed):
    """Check the training data, fit the models and save Table 1."""
    output_dir = Path(output_dir)
    table_dir = output_dir / "tables"
    model_dir = output_dir / "models"
    table_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(training_data)

    # Check 4: no missing values in any column the model uses
    # Check 5: each column has the correct data type
    # Check 8: correct category levels (top_10 is only 0 or 1, explicit is
    # only True or False, and primary_genre is not a single-value column)
    # The script stops if any check fails.
    schema = pa.DataFrameSchema(
        {
            **{
                col: pa.Column(float, nullable=False)
                for col in NUMERIC_FEATURES
                if col != "year"
            },
            "year": pa.Column(int, nullable=False),
            "primary_genre": pa.Column(
                str,
                pa.Check(lambda s: s.nunique() > 1, element_wise=False),
                nullable=False,
            ),
            "spotify_track_explicit": pa.Column(
                bool, pa.Check.isin([True, False]), nullable=False
            ),
            TARGET: pa.Column(int, pa.Check.isin([0, 1]), nullable=False),
        }
    )
    schema.validate(train_df, lazy=True)
    print("Checks 4, 5 and 8 passed.")

    X_train = train_df.drop(columns=[TARGET])
    y_train = train_df[TARGET]

    preprocessor = make_column_transformer(
        (
            make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
            NUMERIC_FEATURES,
        ),
        (
            make_pipeline(
                SimpleImputer(strategy="most_frequent"),
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
            CATEGORICAL_FEATURES,
        ),
        (OneHotEncoder(drop="if_binary", sparse_output=False), BINARY_FEATURES),
    )

    # Baseline: always predicts the most common class (Not Top 10)
    dummy_pipe = make_pipeline(
        preprocessor, DummyClassifier(strategy="most_frequent")
    )
    cv_dummy = cross_validate(
        dummy_pipe, X_train, y_train, cv=5, scoring=SCORING, return_train_score=True
    )
    results = {"Dummy (most frequent)": pd.DataFrame(cv_dummy).mean()}
    dummy_pipe.fit(X_train, y_train)

    # Logistic regression tuned on C and class_weight, refit on F1
    lr_pipe = make_pipeline(
        preprocessor, LogisticRegression(max_iter=1000, random_state=seed)
    )
    param_grid = {
        "logisticregression__C": np.logspace(-3, 3, 7),
        "logisticregression__class_weight": [None, "balanced"],
    }
    search = GridSearchCV(
        lr_pipe,
        param_grid,
        cv=5,
        scoring=SCORING,
        refit="f1",
        return_train_score=True,
        n_jobs=1,
    )
    search.fit(X_train, y_train)
    print("Best parameters:", search.best_params_)

    best = pd.DataFrame(search.cv_results_).iloc[search.best_index_]
    results["Logistic regression (tuned)"] = pd.Series(
        {f"test_{m}": best[f"mean_test_{m}"] for m in SCORING}
    )

    # Table 1: mean 5-fold cross-validation scores
    table1 = pd.DataFrame(results).T.loc[:, [f"test_{m}" for m in SCORING]].round(3)
    table1.columns = ["Accuracy", "Precision", "Recall", "F1"]
    table1.to_csv(table_dir / "model_cv_scores.csv")

    with open(model_dir / "dummy_pipeline.pickle", "wb") as f:
        pickle.dump(dummy_pipe, f)
    with open(model_dir / "logreg_pipeline.pickle", "wb") as f:
        pickle.dump(search.best_estimator_, f)

    print(table1)
    print(f"Saved Table 1 to {table_dir / 'model_cv_scores.csv'}")
    print(f"Saved the fitted models to {model_dir}")


if __name__ == "__main__":
    main()