# eda.py
# Reads the training data and saves the exploratory data analysis outputs:
# Table 2 (average audio features by Top 10 status) as a .csv file, and
# Figure 1 (class balance) and Figure 2 (danceability by Top 10 status) as .png files.
#
# Usage:
# python scripts/eda.py --training-data data/processed/df_final_train.csv --output-dir results

from pathlib import Path

import altair as alt
import click
import pandas as pd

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
    top_10_labels = train_df["top_10"].map({0: "Not Top 10", 1: "Top 10"})

    # Table 2: average audio feature values for Top 10 vs. non-Top 10 songs
    table_2 = (
        train_df.groupby("top_10")[
            ["danceability", "energy", "valence", "loudness", "tempo"]
        ]
        .mean()
        .round(2)
    )
    table_2.insert(0, "Number of songs", train_df["top_10"].value_counts().sort_index())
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
