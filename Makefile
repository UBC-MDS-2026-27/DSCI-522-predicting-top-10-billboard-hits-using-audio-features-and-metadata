# Makefile
#   docker compose run --rm analysis-env make all     # build everything
#   docker compose run --rm analysis-env make clean   # delete what make all made

.PHONY: all publish clean

# Every figure and table the report shows
FIGURES = results/figures/eda_class_balance.png \
	results/figures/eda_danceability_density.png \
	results/figures/confusion_matrix.png
TABLES = results/tables/model_cv_scores.csv \
	results/tables/eda_audio_feature_means.csv \
	results/tables/test_scores.csv

# Run the whole analysis, including publishing the report
all: publish

data/raw/Hot\ Stuff.csv data/raw/Hot\ 100\ Audio\ Features.csv &: scripts/download_data.py
	uv run python scripts/download_data.py \
		--dataset thedevastator/billboard-hot-100-audio-features \
		--write-to data/raw

# 2. Clean and merge the raw data, then split it into training and test sets
data/processed/df_final_cleaned.csv \
data/processed/df_final_train.csv \
data/processed/df_final_test.csv &: data/raw/Hot\ Stuff.csv \
		data/raw/Hot\ 100\ Audio\ Features.csv scripts/clean_split_data.py \
		src/check_correlations.py
	uv run python scripts/clean_split_data.py \
		--input-dir data/raw \
		--output-dir data/processed \
		--seed 552

# 3. Exploratory data analysis: Table 2, Figure 1 and Figure 2
results/tables/eda_audio_feature_means.csv \
results/figures/eda_class_balance.png \
results/figures/eda_danceability_density.png &: data/processed/df_final_train.csv scripts/eda.py \
		src/summarize_features_by_class.py
	uv run python scripts/eda.py \
		--training-data data/processed/df_final_train.csv \
		--output-dir results

# 4. Fit the baseline and tune the logistic regression: Table 1 and both models
results/tables/model_cv_scores.csv \
results/models/dummy_pipeline.pickle \
results/models/logreg_pipeline.pickle &: data/processed/df_final_train.csv scripts/fit_model.py
	uv run python scripts/fit_model.py \
		--training-data data/processed/df_final_train.csv \
		--output-dir results \
		--seed 522

# 5. Score both models on the test set: Table 3 and Figure 3
results/tables/test_scores.csv \
results/figures/confusion_matrix.png &: data/processed/df_final_test.csv \
		results/models/dummy_pipeline.pickle \
		results/models/logreg_pipeline.pickle \
		scripts/evaluate_model.py \
		src/score_model.py
	uv run python scripts/evaluate_model.py \
		--test-data data/processed/df_final_test.csv \
		--dummy-model results/models/dummy_pipeline.pickle \
		--best-model results/models/logreg_pipeline.pickle \
		--write-to results

# 6. Render the report. It rebuilds whenever the .qmd, a figure or a table changes.
analysis/billboard-top-10-prediction.html: analysis/billboard-top-10-prediction.qmd analysis/references.bib \
		$(FIGURES) $(TABLES)
	uv run quarto render analysis/billboard-top-10-prediction.qmd

# 7. Publish: copy the rendered report to docs/index.html for GitHub Pages
publish: docs/index.html

docs/index.html: analysis/billboard-top-10-prediction.html
	mkdir -p docs
	cp analysis/billboard-top-10-prediction.html docs/index.html
	touch docs/.nojekyll

clean:
	rm -rf data/raw/* data/processed/*
	rm -rf results/figures/* results/tables/* results/models/*
	rm -rf .quarto analysis/*.html analysis/*_files analysis/*.quarto_ipynb
