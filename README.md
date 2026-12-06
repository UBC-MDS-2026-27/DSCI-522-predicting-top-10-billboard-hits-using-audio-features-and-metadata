------------------------------------------------------------------------

# DSCI-522-Group-25

## Predicting Top 10 Billboard Hits Using Audio Features and Metadata

Authors: Nitpreet Bamra, Eshadhi Bogoda, Jack Liu, James Wang

This project was developed by Group 25 as part of DSCI 522: Data Science Workflows in the University of British Columbia's MDS program (2026–2027).

## About

What makes a song reach the top of the Billboard charts? While music success is influenced by various factors, characteristics such as a song's audio features, genre, and release era may help explain differences in chart performance.

Our project investigates whether these characteristics can predict if a song appearing on the Billboard Hot 100 will reach the Top 10. Using historical Billboard chart data and song-level audio information from public datasets on Kaggle, we explore relationships between musical characteristics and chart success and develop a machine learning classification model to identify patterns associated with Top 10 songs.

Our primary research question is: **Can a song's audio features, genre, and release era predict whether a Billboard Hot 100 song reaches the Top 10?**

Our analysis used 24,074 songs, with only 2,081 out of 16,851 songs in the training set reaching the Top 10. Our tuned logistic regression model achieved an accuracy of 0.586, recall of 0.650, precision of 0.169, and F1-score of 0.268 on the held-out test set. Although the model correctly identified approximately 65% of songs that reached the Billboard Hot 100 Top 10, its low precision indicates a high number of false positives. These findings suggest that audio features, genre, and release era have limited predictive power for identifying Top 10 hits, and further improvements are needed before the model can reliably predict chart success.

### Dataset

Our project uses the Billboard Hot 100 Audio Features public dataset, published on Kaggle, which can be found at <https://www.kaggle.com/datasets/thedevastator/billboard-hot-100-audio-features>

Our analysis combines two files from this dataset:

- `Hot Stuff.csv`: Contains historical Billboard Hot 100 chart information, including song titles, performers, and chart performance.
- `Hot 100 Audio Features.csv`: Contains audio characteristics and metadata associated with songs appearing on the Billboard Hot 100.

The two files are merged using song titles and performers as matching identifiers. The combined dataset is then processed to investigate whether audio features, genre, and release era can predict Top 10 chart performance. The response variable is a binary indicator representing whether a song reached the Billboard Hot 100 Top 10.

The data is downloaded programmatically using the Python kagglehub package. Original data files are stored in data/raw/, while cleaned and processed data is stored in data/processed/.

Dataset Source: [Billboard Hot 100 Audio Features](https://www.kaggle.com/datasets/thedevastator/billboard-hot-100-audio-features), published by `thedevastator` on Kaggle.

Dataset license: Dataset copyright by authors, as listed on the [Kaggle dataset page](https://www.kaggle.com/datasets/thedevastator/billboard-hot-100-audio-features). The data was originally compiled by Sean Miller; please credit the authors when reusing it.

### Report

The final report can be found [here](https://ubc-mds-2026-27.github.io/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/) (HTML).

## Usage

We run the analysis in a Docker container, so everyone uses the same software and package versions. The image is published on Docker Hub at [nitpreetb/dsci-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata](https://hub.docker.com/r/nitpreetb/dsci-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata).

#### 1: Prerequisites

Ensure that [Git](https://git-scm.com/downloads) and [Docker Desktop](https://www.docker.com/products/docker-desktop/) are installed on your computer.

Open Docker Desktop and ensure that it is running before proceeding with the following steps.

#### 2: Clone the Repository

Open a terminal (Git Bash on Windows) and run the following commands to clone the repository and navigate to the project directory:

``` bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata.git
cd DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata
```

#### 3: Generate an SSH Key

If you do not already have an SSH key named `id_ed25519`, generate one using the following command:

``` bash
ssh-keygen -t ed25519
```

Press Enter at each prompt to accept the default settings. Ensure that the public key exists at `~/.ssh/id_ed25519.pub` before proceeding.

#### 4: Download the Docker Image

From the root directory of the repository, download the pre-built Docker image using the following command:

``` bash
docker compose pull
```

This command downloads the version of the Docker image specified in `docker-compose.yml`, ensuring that users run the analysis in the same computational environment.

#### 5: Download the Data

From the root directory of the repository, run the following commands in your terminal in the specified order. Each command runs inside a temporary Docker container, which is automatically removed upon completion using the `--rm` flag.

Download the two Billboard Hot 100 datasets from Kaggle:

``` bash
docker compose run --rm analysis-env uv run python scripts/download_data.py --dataset thedevastator/billboard-hot-100-audio-features --write-to data/raw
```

The raw datasets will be saved in `data/raw/`.

#### 6: Clean and Split the Data

Run the data cleaning and splitting script:

``` bash
docker compose run --rm analysis-env uv run python scripts/clean_split_data.py --input-dir data/raw --output-dir data/processed --seed 552
```

This script validates, cleans, and merges the raw datasets, creates the response variable and year feature, and splits the data into training (70%) and testing (30%) sets.

The following files will be generated in `data/processed/`:

- `df_final_cleaned.csv`
- `df_final_train.csv`
- `df_final_test.csv`

#### 7: Perform Exploratory Data Analysis

Run the exploratory data analysis script:

``` bash
docker compose run --rm analysis-env uv run python scripts/eda.py --training-data data/processed/df_final_train.csv --output-dir results
```

This script validates the training data and generates summary tables and figures for exploratory data analysis.

The outputs are saved in `results/tables/` and `results/figures/`.

#### 8: Train and Tune the Models

Run the model fitting script:

``` bash
docker compose run --rm analysis-env uv run python scripts/fit_model.py --training-data data/processed/df_final_train.csv --output-dir results --seed 522
```

This script validates the training data, fits a baseline classifier, and trains and tunes a logistic regression model using five-fold cross-validation.

The cross-validation results are saved in `results/tables/`, and the fitted models are saved in `results/models/`.

#### 9: Evaluate the Models

Run the model evaluation script:

``` bash
docker compose run --rm analysis-env uv run python scripts/evaluate_model.py --test-data data/processed/df_final_test.csv --dummy-model results/models/dummy_pipeline.pickle --best-model results/models/logreg_pipeline.pickle --write-to results
```

This script loads the fitted baseline and logistic regression models and evaluates their performance on the held-out test dataset.

The test performance scores are saved in `results/tables/`, and the confusion matrix is saved in `results/figures/`.

#### 10: Render the Report

After running all analysis scripts, render the Quarto report:

``` bash
docker compose run --rm analysis-env uv run quarto render analysis/billboard-top-10-prediction.qmd
```

The report uses the saved tables, figures, and model evaluation results generated by the analysis scripts.

#### 11: View the Report

After rendering is complete, open the generated HTML report located at `analysis/billboard-top-10-prediction.html` in a web browser.

The temporary Docker containers are automatically removed after each command finishes. No additional commands are required to stop or remove them.

## Dependencies

Git and Docker Desktop are required to reproduce this analysis.

All other computational dependencies, including Python, uv, Quarto, and the required Python packages, are provided within the Docker environment.

The main Python libraries used in this project include:

- pandas and numpy for data manipulation and numerical operations.

- kagglehub for downloading the dataset.

- scikit-learn for preprocessing, classification, hyperparameter tuning, and model evaluation.

- click for command-line interfaces and script arguments.

- pandera for data validation and quality checks.

- altair and matplotlib for data visualization.

- vl-convert-python for exporting Altair visualizations as static images.

- black for consistent Python code formatting.

The complete list of Python package dependencies and their versions can be found in [pyproject.toml](pyproject.toml) and [uv.lock](uv.lock). The computational environment is defined in the [Dockerfile](Dockerfile) and [docker-compose.yml](docker-compose.yml).

## Contributing

If you would like to contribute to this project or make changes to the analysis, please refer to our [Contributing Guidelines](CONTRIBUTING.md) for instructions on setting up and working within the development environment.

## License

The following licenses are proposed for this project:

Code: MIT License

Report: Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)

The original Kaggle dataset: Dataset copyright by authors (see Dataset license above)

For the complete license terms, see LICENSE.md.

## Generative AI Usage

Generative AI tools were used to assist with various aspects of the project's documentation and code development.

- ChatGPT (OpenAI) was used to help draft and organize project documentation, including the README.

- Claude (Anthropic) was used to assist with reviewing and designing portions of the data download code and analysis code.
