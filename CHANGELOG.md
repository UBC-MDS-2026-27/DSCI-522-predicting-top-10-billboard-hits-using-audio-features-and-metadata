# Changelog

## Fixes from earlier feedback (Milestone 4)

- **TA, Milestone 2:** Branches and pull requests were too large, making changes difficult to review. Divided Milestone 4 tasks into smaller, focused branches and pull requests to improve reviewability.([#143](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/143)), [#131](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/131)),

- **TA, Milestone 1:** The README did not have a References section. Added a References section to the README that cites the two datasets and the two papers used in the report. ([#137](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/137))

- **TA, Milestone 1:** The report did not explain what accuracy and precision mean. Explained both in plain words in the test set results, including why the baseline has a higher accuracy, and replaced the typed values with inline code. ([#139](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/139))

- **Peer review (reviewer: @delaneywoods):** Code (`import pandas as pd`) was visible at the top of the published report, and the heading said "Author" instead of "Authors". Listed each author separately with their affiliation so the heading shows "Authors", and re-rendered the published report so no code is shown. ([#154](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/154), [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/26#issuecomment-7564351525))

- **TA, Milestone 1:** The narration of the methods and metric choices was not clear, and the metrics were not explained in plain words. Added clearer explanation of precision, recall and the F1 score, with an example to the Modelling Methods section of the report and explained why we chose the model by F1 score instead of accuracy.([#150](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/issues/150))

- **Peer review (reviewer: @leonwiki25-web):** The report listed only the authors' names, without their affiliations. Added each author's affiliation (UBC Master of Data Science) to the report's title block, which now shows the label "Authors". ([#163](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/issues/163))

- **Peer review (reviewer: @leonwiki25-web):** Several subsections under Methods overlapped in describing the data cleaning process. Combined the six cleaning and splitting subsections into one "Data cleaning and splitting" subsection that describes merging, deduplication, genre selection, target creation and the 70/30 train/test split once, in order.([#162](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/issues/162))

- **TA, Milestone 1 and Peer review (reviewer: @delaneywoods):** The Code of Conduct had no contact information under "Reporting Violations". Added a named contact person with an email address for private reports, and an alternative contact in case the report involves that person. ([#155](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/155), [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/26#issuecomment-7564351525))

- **Peer review (reviewer: @delaneywoods):** The random seed was not consistent: data splitting used `--seed 552`, but model training used `--seed 522`. Changed the model training seed to 552 in the `Makefile` and in `scripts/fit_model.py`, so the whole pipeline uses the same seed. ([#155](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/155), [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/26#issuecomment-7564351525))

- **Peer review (reviewer: @leonwiki25-web):** Table 1 appeared before the Modelling Methods section, and AI disclosures were repeated throughout the report. Moved Table 1 after the Modelling Methods section and consolidated the AI disclosures into a single Generative AI Usage section before References. ([#169](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/169))

- **TA, Milestone 1:** The AI usage statement lacked specific details and example prompts. Expanded the Generative AI Usage section in the README to describe how ChatGPT and Claude assisted with the project and included example prompts for both tools.([#171](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/171))

- **TA, Milestone 1:** The link to the report in the README was broken. Updated it to point to the report on GitHub Pages. ([#79](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/pull/79), [#177](https://github.com/UBC-MDS-2026-27/DSCI-522-predicting-top-10-billboard-hits-using-audio-features-and-metadata/issues/177))
