# eda.py
# Reads the training data and checks that the numeric columns are in a
# sensible range and that each class is at least 10% of the songs (the
# script stops if a check fails). Then it saves the EDA outputs:
# Table 2 (average audio features by Top 10 status) as a .csv file, and
# Figure 1 (class balance) and Figure 2 (danceability by Top 10 status) as .png files.
#
# Usage:
# python scripts/eda.py --training-data data/processed/df_final_train.csv --output-dir results
#
# Checks:
# the script checks value tanges and class balancs before creating an output

import os
import sys
from pathlib import Path

import altair as alt
import click
import pandas as pd
import pandera.pandas as pa

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.summarize_features_by_class import summarize_features_by_class

alt.data_transformers.disable_max_rows()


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
    help="Folder to save the table and figures in, e.g. results",
)
def main(training_data, output_dir):
    """Create Table 2 and Figures 1-2 from the training data."""
    output_dir = Path(output_dir)
    table_dir = output_dir / "tables"
    figure_dir = output_dir / "figures"
    table_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(training_data)

    # Check 7: no outlier or anomalous values in the numeric columns
    # Check 9: each class of top_10 is at least 10% of the songs
    between_0_and_1 = pa.Check.in_range(0, 1)
    schema = pa.DataFrameSchema(
        {
            "danceability": pa.Column(checks=between_0_and_1, nullable=True),
            "energy": pa.Column(checks=between_0_and_1, nullable=True),
            "valence": pa.Column(checks=between_0_and_1, nullable=True),
            "acousticness": pa.Column(checks=between_0_and_1, nullable=True),
            "speechiness": pa.Column(checks=between_0_and_1, nullable=True),
            "instrumentalness": pa.Column(checks=between_0_and_1, nullable=True),
            "liveness": pa.Column(checks=between_0_and_1, nullable=True),
            "tempo": pa.Column(checks=pa.Check.in_range(0, 250), nullable=True),
            "loudness": pa.Column(checks=pa.Check.in_range(-60, 5), nullable=True),
            "spotify_track_duration_ms": pa.Column(
                checks=pa.Check.gt(0), nullable=True
            ),
            "year": pa.Column(
                checks=pa.Check.in_range(1958, 2021), nullable=True, required=False
            ),
        },
        checks=[
            pa.Check(
                lambda df: df["top_10"]
                .value_counts(normalize=True)
                .reindex([0, 1], fill_value=0)
                .min()
                >= 0.1,
                error="Each class of top_10 must be at least 10% of the songs.",
            )
        ],
    )
    # lazy=True reports every failed check at once; the script stops on failure
    schema.validate(train_df, lazy=True)

    top_10_labels = train_df["top_10"].map({0: "Not Top 10", 1: "Top 10"})

    # Table 2: average audio feature values for Top 10 vs. non-Top 10 songs
    table_2 = summarize_features_by_class(
        train_df,
        target="top_10",
        features=["danceability", "energy", "valence", "loudness", "tempo"],
    )
    table_2.index = ["Not Top 10", "Top 10"]
    table_2.columns = [
        "Number of songs",
        "Danceability",
        "Energy",
        "Valence",
        "Loudness (dB)",
        "Tempo (BPM)",
    ]
    table_2.to_csv(
        table_dir / "eda_audio_feature_means.csv", index_label="Top 10 status"
    )

    # Figure 1: number of songs that did and did not reach the Top 10
    class_counts = top_10_labels.value_counts().reset_index()
    class_counts.columns = ["Top 10 status", "Number of songs"]

    figure_1 = (
        alt.Chart(class_counts)
        .mark_bar()
        .encode(
            x=alt.X(
                "Top 10 status", title="Top 10 status", axis=alt.Axis(labelAngle=0)
            ),
            y=alt.Y("Number of songs", title="Number of songs"),
            color=alt.Color("Top 10 status", legend=None),
        )
        .properties(
            width=300,
            height=300,
            title="Number of songs by Top 10 status (training data)",
        )
        .configure_axis(labelFontSize=13, titleFontSize=14)
        .configure_title(fontSize=16)
        .configure_legend(labelFontSize=13, titleFontSize=14)
    )
    figure_1.save(figure_dir / "eda_class_balance.png", scale_factor=2)

    # Figure 2: distribution of danceability by Top 10 status
    plot_df = train_df.assign(top_10_label=top_10_labels)[
        ["danceability", "top_10_label"]
    ]

    figure_2 = (
        alt.Chart(plot_df)
        .transform_density(
            "danceability",
            groupby=["top_10_label"],
            as_=["danceability", "density"],
        )
        .mark_area(opacity=0.5)
        .encode(
            x=alt.X(
                "danceability:Q",
                title="Danceability (0 = least, 1 = most danceable)",
            ),
            y=alt.Y("density:Q", title="Density", stack=None),
            color=alt.Color("top_10_label:N", title="Top 10 status"),
        )
        .properties(
            width=400,
            height=300,
            title="Distribution of danceability by Top 10 status (training data)",
        )
        .configure_axis(labelFontSize=13, titleFontSize=14)
        .configure_title(fontSize=16)
        .configure_legend(labelFontSize=13, titleFontSize=14)
    )
    figure_2.save(figure_dir / "eda_danceability_density.png", scale_factor=2)


if __name__ == "__main__":
    main()
