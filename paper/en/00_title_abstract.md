# Title, Authors, and Abstract

> **Status:** English version of [00_judul_abstrak.md](../00_judul_abstrak.md). The translation was read by team members on December 30, 2026. The abstract was rewritten from the team's own text, with corrections and language polishing by Claude.

## Title

Between-Province Validation and Data Leakage in Evaluating Machine Learning Models for District-Level Stunting Prevalence Prediction in Indonesia

## Authors

Sharliz Mayalpen Zafirah, Athaya Salsabila Alhen, Nabila Chesaria Octavia Putri, Amelia Widiastuti, Dewa Putra Yuda, Marvelio Jonathan Wijaya

Bachelor’s Program in Data Science, Department of Statistics, Institut Teknologi Sepuluh Nopember, Surabaya, Indonesia

## Abstract

The way a predictive model is evaluated can differ from how it is used in practice. For stunting prevalence in Indonesia, random data splits do not represent unseen provinces, and predictors measured at the same time as stunting can cause leakage. This study tests how between-province validation and data leakage change the assessment of prediction models, mainly Ridge and XGBoost, using 14 socioeconomic, health, and food indicators across 499 districts (2023 Indonesian Health Survey) and 490 districts (2022 Indonesian Nutritional Status Survey). It compares random cross-validation with validation that holds out an entire province, using a cluster bootstrap by province for uncertainty. Shifting from random to between-province validation shrinks XGBoost's root mean squared error advantage over Ridge by 0.75 percentage points in 2023 (95% confidence interval 0.36 to 1.14) and 0.81 points in 2022 (0.46 to 1.14). In new provinces, the main analysis gives no clear evidence that either model is better. Most models beat guessing the mean there, but their coefficients of determination in 2023 are only 0.18 to 0.25. Adding wasting and underweight raises the value for Ridge from 0.22 to 0.65. Under random validation, the score with the actual province-level indicators does not exceed the highest score from 20 sets of random numbers held constant within provinces. Validation should therefore match the model's intended use, and researchers should report and justify the use of anthropometric predictors.

## Keywords

stunting, machine learning, between-province validation, data leakage, XGBoost, cluster bootstrap

## Code and data

https://github.com/gacoanphilia/Stunting-Between-Province-Validation
