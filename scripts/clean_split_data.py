# Reads, validates, cleans and merges the raw Billboard datasets.
# Saves the cleaned, training and testing datasets.

from pathlib import Path

import ast
import click
import numpy as np
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# Existing genre function from Milestone 2.
# Reviewed and designed by Claude. Anthropic. (2026).
# Claude (Opus 5.5 version) [Large language model].
# https://claude.ai


def first_genre(val):
    # if the column is empty/null/none, it returns NaN
    if pd.isna(val):
        return np.nan
    # real list/tuple already
    if isinstance(val, (list, tuple)):
        return val[0] if len(val) else np.nan
    # try to parse string like "['dance pop','pop']" or '["dance pop","pop"]'
    s = str(val).strip()
    try:
        parsed = ast.literal_eval(s)
        if isinstance(parsed, (list, tuple)) and parsed:
            return parsed[0]
    except Exception:
        pass
    # if it's a comma-separated string, take the first part
    if "," in s:
        return s.split(",")[0].strip().strip("'").strip('"')
    # otherwise just return as-is
    return s


@click.command()
@click.option(
    "--input-dir",
    type=click.Path(exists=True, file_okay=False),
    required=True,
    help="Folder containing the raw data files.",
)
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the processed data files.",
)
@click.option(
    "--seed",
    type=int,
    default=552,
    show_default=True,
    help="Random seed for the train-test split.",
)
def main(input_dir, output_dir, seed):
    """Clean and split the Billboard datasets."""

    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Check 1: Raw data files exist, are CSV files and are readable
    file1 = input_dir / "Hot Stuff.csv"
    file2 = input_dir / "Hot 100 Audio Features.csv"

    for file in [file1, file2]:
        if not file.is_file():
            raise FileNotFoundError(f"Missing file: {file}")

        if file.suffix.lower() != ".csv":
            raise ValueError(f"Not a CSV file: {file}")

    df1 = pd.read_csv(
        file1, compression="zip", encoding="latin1", skip_blank_lines=False
    )

    df2 = pd.read_csv(
        file2, compression="zip", encoding="latin1", skip_blank_lines=False
    )

    print("Check 1 passed: CSV files are readable.")

    # Check 2: Required column names are correct
    required_df1 = [
        "index",
        "url",
        "SongID",
        "Song",
        "Performer",
        "WeekID",
        "Week Position",
        "Peak Position",
        "Previous Week Position",
        "Weeks on Chart",
        "Instance",
    ]

    required_df2 = [
        "index",
        "SongID",
        "Song",
        "Performer",
        "spotify_track_id",
        "spotify_track_preview_url",
        "spotify_track_album",
        "spotify_genre",
        "spotify_track_explicit",
        "spotify_track_duration_ms",
        "spotify_track_popularity",
        "mode",
        "key",
        "time_signature",
        "danceability",
        "energy",
        "valence",
        "loudness",
        "tempo",
        "acousticness",
        "speechiness",
        "instrumentalness",
        "liveness",
    ]

    schema1 = pa.DataFrameSchema(
        {col: pa.Column(nullable=True) for col in required_df1}
    )

    schema2 = pa.DataFrameSchema(
        {col: pa.Column(nullable=True) for col in required_df2}
    )

    schema1.validate(df1, lazy=True)
    schema2.validate(df2, lazy=True)

    print("Check 2 passed: required column names are correct.")

    # Check 3: No completely empty rows
    for df in [df1, df2]:
        if df.empty:
            raise ValueError("The dataset is empty.")

        if df.isna().all(axis=1).any():
            raise ValueError("The dataset contains empty rows.")

    print("Check 3 passed: no completely empty rows.")

    # Drop unused data and process data
    df1 = df1.drop(columns=["url", "SongID"])

    df2 = df2.drop(
        columns=[
            "SongID",
            "spotify_track_id",
            "spotify_track_preview_url",
            "spotify_track_album",
            "mode",
        ]
    )

    df_final = pd.merge(
        df1,
        df2,
        left_on=["Song", "Performer"],
        right_on=["Song", "Performer"],
        how="inner",
    )

    # Drop unused columns in df_final
    df_final.info()
    df_final = df_final.drop(columns=["index_x", "Instance", "index_y"])

    df_final = (
        df_final[df_final["Week Position"] == df_final["Peak Position"]]
        .sort_values("WeekID")
        .drop_duplicates(subset=["Song", "Performer"], keep="last")
    )

    # Make sure none of the song/performer results are duplicated
    dupe_counts = (
        df_final.groupby(["Song", "Performer"])
        .size()
        .reset_index(name="count")
        .query("count > 1")
        .sort_values("count", ascending=False)
    )

    print(dupe_counts)

    # Keep one genre per song
    df_final["primary_genre"] = df_final["spotify_genre"].apply(first_genre)

    # Drop unused columns
    df_final = df_final.drop(columns=["Previous Week Position", "spotify_genre"])

    # Drop rows with missing values
    df_final = df_final.dropna()

    # Create the target variable
    df_final["top_10"] = (df_final["Peak Position"] <= 10).astype(int)

    # Release era: year of the song's peak chart week
    df_final["year"] = pd.to_datetime(df_final["WeekID"]).dt.year

    # Check 6: No duplicate songs (the same song + performer appears only once)
    duplicate_schema = pa.DataFrameSchema(unique=["Song", "Performer"])
    duplicate_schema.validate(df_final)
    print("Check 6 passed: no duplicate songs.")

    # Save the processed dataset
    df_final.to_csv(output_dir / "df_final_cleaned.csv", index=False)

    # Split into train and test sets
    train_df, test_df = train_test_split(df_final, test_size=0.3, random_state=seed)

    # Checks 10 and 11 use the training data only, so no test data leaks in
    numeric_features = [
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

    # Check 10: No feature has a correlation above 0.9 with the target
    def no_strong_target_correlation(df):
        correlations = df[numeric_features].corrwith(df["top_10"]).abs()
        return correlations.max() < 0.9

    target_corr_schema = pa.DataFrameSchema(
        checks=[
            pa.Check(
                no_strong_target_correlation,
                error="A feature has a correlation above 0.9 with top_10",
            )
        ]
    )
    target_corr_schema.validate(train_df)
    print("Check 10 passed: no feature is too strongly correlated with top_10.")

    # Check 11: No two features have a correlation above 0.9 with each other
    def no_strong_feature_correlation(df):
        correlations = df[numeric_features].corr().abs().to_numpy(copy=True)
        np.fill_diagonal(correlations, 0)
        return correlations.max() < 0.9

    feature_corr_schema = pa.DataFrameSchema(
        checks=[
            pa.Check(
                no_strong_feature_correlation,
                error="Two features have a correlation above 0.9",
            )
        ]
    )
    feature_corr_schema.validate(train_df)
    print("Check 11 passed: no two features are too strongly correlated.")

    # Save training and testing datasets
    train_df.to_csv(output_dir / "df_final_train.csv", index=False)

    test_df.to_csv(output_dir / "df_final_test.csv", index=False)

    print("Data cleaning and splitting completed successfully.")
    print(f"Cleaned dataset: {len(df_final)} rows")
    print(f"Training dataset: {len(train_df)} rows")
    print(f"Testing dataset: {len(test_df)} rows")


if __name__ == "__main__":
    main()
