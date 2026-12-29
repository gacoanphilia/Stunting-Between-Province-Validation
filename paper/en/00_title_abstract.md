# Title, Authors, and Abstract

> **Status:** English translation of [00_judul_abstrak.md](../00_judul_abstrak.md), read and checked by team members on December 30, 2026. Language editing is still in progress.

## Title

Between-Province Validation and Data Leakage in Evaluating Machine Learning Models for District-Level Stunting Prevalence Prediction in Indonesia

## Authors

Sharliz Mayalpen Zafirah, Athaya Salsabila Alhen, Nabila Chesaria Octavia Putri, Amelia Widiastuti, Dewa Putra Yuda, Marvelio Jonathan Wijaya

Bachelor’s Program in Data Science, Department of Statistics, Institut Teknologi Sepuluh Nopember, Surabaya, Indonesia

## Abstract

How a model is evaluated can differ from how it is used. For stunting prevalence, this mismatch arises when data are split randomly although the model targets provinces without data, or when predictors are measured together with stunting. This study examines how between-province validation and data leakage change the assessment of models that predict stunting prevalence in Indonesian districts. The main analysis uses 499 districts from the 2023 Indonesian Health Survey, and a repeated analysis uses 490 districts from the 2022 Indonesian Nutritional Status Survey, with 14 socioeconomic, health, and food indicators as predictors. Ridge and XGBoost are compared under random cross-validation and validation that holds out an entire province, with uncertainty from a cluster bootstrap by province. From random to between-province validation, the advantage of XGBoost over Ridge in root mean squared error shrinks by 0.75 percentage points in 2023 (95% confidence interval 0.36 to 1.14) and 0.81 points in 2022 (0.46 to 1.14). In new provinces, the main analysis gives no clear evidence that either model is better. Most models outperform guessing the mean there, but their coefficients of determination in 2023 are only 0.18 to 0.25. Adding wasting and underweight raises this value for Ridge from 0.22 to 0.65. Under random validation, the score with the actual province-level indicators does not exceed the highest score from 20 sets of random numbers held constant within provinces. The validation scheme should therefore match the model's intended use, and the use of anthropometric predictors should be reported and justified.

## Keywords

stunting, machine learning, between-province validation, data leakage, XGBoost, cluster bootstrap
