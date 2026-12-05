# download_data.py
# Downloads the two Billboard Hot 100 data files from Kaggle
# and saves them to a folder (for example, data/raw).

import os
import shutil

import click
import kagglehub


@click.command()
@click.option(
    "--dataset",
    type=str,
    required=True,
    help="Kaggle dataset to download, written as owner/dataset-name.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save the raw data files in, for example data/raw.",
)
def main(dataset, write_to):
    """Download the Billboard Hot 100 data files from Kaggle."""
    files = ["Hot Stuff.csv", "Hot 100 Audio Features.csv"]

    os.makedirs(write_to, exist_ok=True)

    for name in files:
        downloaded = kagglehub.dataset_download(dataset, name)
        shutil.copyfile(downloaded, os.path.join(write_to, name))


if __name__ == "__main__":
    main()
