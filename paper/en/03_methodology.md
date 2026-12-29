# III. Methodology

> **Status:** English version of [03_metodologi.md](../03_metodologi.md). The translation was read by team members on December 30, 2026. Citation numbers refer to [06_references.md](06_references.md).

This is a predictive study. It assesses the error for districts that were not used in training, not causal relationships. Fig. 1 summarizes the analysis pipeline.

### A. Data and Unit of Analysis

The unit of analysis is the district (*kabupaten/kota*). The data are cross-sectional, and each year is analyzed separately because the targets come from different surveys. Each district appears only once per year. Table II summarizes the two datasets.

The main analysis uses 499 districts with targets from SKI 2023 [1]. This survey measured 314,161 children under five and was designed to be representative at the national, province, and district levels. Districts with a response rate below 70% are not given an estimate [20]. Of the 514 districts, 15 have no target value, and 13 of these are in the Papua region. The results are therefore less generalizable to that region.

The repeated analysis uses 490 districts from the 2022 Indonesian Nutritional Status Survey (SSGI) [21]. NTT is excluded because it was not surveyed in 2022 [2] and its province-level figure was obtained by prediction [22]. The regencies of Puncak and Puncak Jaya are also excluded because their labels cannot be distinguished in the source chart. Apart from NTT, six regencies were not enumerated in SSGI 2022 for security reasons [23], yet the SSGI report still lists values for them. Because their names are not given, 4 to 6 of the 490 target values for 2022 may not be direct survey results. A total of 477 districts appear in both years, so the repeated analysis checks whether the pattern is stable in another survey and is not an independent confirmation.

Data for 2024 are not analyzed because we did not find province-level indicators for that year and direct estimates are available for only 412 districts [24].

Provinces are grouped according to the 34 provinces that existed before Papua was divided into new provinces. The province-level indicators are available only for this grouping, so the new provinces have the same values as their parent provinces. If 38 provinces were used, the indicator values of a held-out province would still appear in the training data.

![Analysis pipeline](../gambar/pipeline_en.png)

**Fig. 1.** Analysis pipeline. The data table shows 32 districts from five provinces in 2023; darker colors mean higher values, and province-level indicators have the same value within a province. Each year is analyzed separately (blue). The same districts are evaluated under random and between-province validation (orange). Imputation, standardization, tuning, and training use only the training data (green and the dashed box). Out-of-fold predictions are used in four evaluations (teal), and their uncertainty is calculated by resampling provinces (purple). The intervals in the purple panel and the random numbers in the placebo box are examples only, not results.

**Table II.** Summary of the datasets

| Aspect | 2023 | 2022 |
|---|---|---|
| Role | Main analysis | Repeated analysis |
| Target source | SKI 2023 | SSGI 2022 |
| Districts | 499 | 490 (without NTT) |
| Provinces | 34 | 33 |
| Stunting prevalence, mean (standard deviation) | 23.0 (8.4) | 23.7 (8.4) |
| Stunting prevalence, median [minimum, maximum] | 22.6 [1.6, 50.2] | 23.4 [4.8, 54.5] |
| Predictors | 14 | 14 |
| Missing predictor cells | 1 (sanitation) | 4 (3 sanitation, 1 drinking water) |

### B. Variables

The target is the prevalence of stunting in children under five, in percent. A child is classified as stunted if height-for-age is more than 2 standard deviations below the median of the WHO Child Growth Standards [25]. The predictors are five district-level indicators from Statistics Indonesia (BPS) [26]–[30] and nine province-level indicators from the report on the Special Index for Stunting Management (IKPS) [31], as listed in Table III. The predictors and the target refer to the same year.

A province-level indicator has the same value for all districts in a province, so each indicator has at most 34 distinct values. This structure is the basis of the placebo test in Section III-E.

**Table III.** Predictors

| Variable | Definition and unit |
|---|---|
| *District level* |  |
| Poverty | Population living in poverty, P0 (%) |
| Schooling | Mean years of schooling (years) |
| Expenditure | Adjusted expenditure per capita (thousand rupiah/person/year) |
| Improved drinking water | Households with access to an improved drinking water source (%) |
| Improved sanitation | Households with access to improved sanitation (%) |
| *Province level* |  |
| Early childhood education | Gross enrollment rate in early childhood education, ages 3–6 years |
| Exclusive breastfeeding | Infants under 6 months who are exclusively breastfed (%) |
| Basic immunization | Children aged 12–23 months with complete basic immunization (%) |
| Modern contraception | Women aged 15–49 years, or their partners, who are sexually active, want to delay or have no more children, and use modern contraception (%) |
| Health insurance | Population covered by JKN/Jamkesda (%) |
| Insufficient food | Population with insufficient food consumption (%) |
| Complementary feeding | Children aged 6–23 months who receive complementary feeding (%) |
| Food assistance | Households in the bottom 40% that receive KPS/KKS or food assistance (%) |
| Skilled birth attendance | Ever-married women aged 15–49 years whose last delivery was assisted by trained health workers in a health facility (%) |

JKN: National Health Insurance; Jamkesda: regional health insurance; KPS: Social Protection Card; KKS: Family Welfare Card.

Wasting and underweight are not predictors in the main models. Both are calculated from anthropometric measurements in the same survey as the target, so they would not be available for districts that have not been surveyed and can act as proxies for the target. Features that are proxies for the target and are unavailable at prediction time are one type of data leakage [7]. We use them only in the leakage test.

### C. Validation Design

We compare two validation schemes because they answer different questions.

- *Random validation.* Districts are randomly divided into five folds, and the division is repeated three times. This scheme measures the error for new districts in provinces that are usually already represented in the training data.
- *Between-province validation.* All districts in one province are held out as test data, and the model is trained on the other provinces (*leave-one-province-out*). The procedure is repeated until every province has been held out. This scheme measures the error for a province without target data.

Splitting by group is recommended when the data have a spatial or hierarchical structure and the goal is to predict for new groups [4]. Dependence between the training and test data is also a form of data leakage, unless the claim concerns a distribution with the same dependence structure [7]. Random validation is therefore not wrong here for new districts in known provinces, but it does not suit claims about new provinces. Conversely, spatial validation can be too pessimistic if the goal is to assess accuracy within an area that the sample already represents [16]. We therefore interpret the between-province results as the ability to transfer to new provinces, not as the true accuracy of the model.

The two schemes also differ in the size of the training data. For 2023, random validation trains the models on about 80% of the data, while between-province validation uses 92% to 99%, depending on the province held out. Holding out a province can also force a model to extrapolate [4]. The difference between the schemes therefore cannot be attributed entirely to leakage.

Hyperparameters are tuned in inner folds that are separate from the test data (*nested cross-validation*), because using the same data to select and assess a model gives errors that are too optimistic [32]. There are five inner folds. They are formed at random under random validation and by province under between-province validation. Median imputation and standardization of the predictors are also recalculated from the training data in every fold.

### D. Models and Tuning

The eight models and two mean baselines in Table IV are evaluated on the same outer folds. They range from the simplest guess to flexible models, so that the benefit of each added level of complexity can be assessed. The main pair is Ridge, which represents penalized linear models, and XGBoost, which represents tree ensembles. This pair was used in the 2023 analysis and then fixed before the 2022 analysis was run. The RQ1 conclusion applies only to this pair, not to all linear models and all tree-based models.

Ridge [33] minimizes the sum of squared errors with a penalty on the size of the coefficients,

$$
\min_{\beta_0,\,\boldsymbol\beta}\ \sum_{i=1}^{n}\left(y_i-\beta_0-\mathbf{x}_i^{\top}\boldsymbol\beta\right)^2+\lambda_R\lVert\boldsymbol\beta\rVert_2^2 \tag{1}
$$

where $y_i$ is the stunting prevalence of district *i*, $\mathbf{x}_i$ is the vector of standardized predictors, and $\lambda_R$ is the strength of the penalty. XGBoost [34] builds its prediction as a sum of $M$ regression trees that are added step by step. With the configuration used here, the objective function is

$$
\sum_{i=1}^{n}\frac{1}{2}\left(y_i-\hat{y}_i\right)^2+\frac{\lambda_X}{2}\sum_{m=1}^{M}\lVert\mathbf{w}_m\rVert_2^2 \tag{2}
$$

where $\mathbf{w}_m$ is the vector of leaf values in tree *m* and $\lambda_X$ is the leaf penalty.

Two comparison models use province information. The mixed-effects model [35] has the form

$$
y_{ip}=\beta_0+\mathbf{x}_{ip}^{\top}\boldsymbol\beta+u_p+\varepsilon_{ip},\quad u_p\sim N(0,\tau^2) \tag{3}
$$

where $u_p$ is the random effect of province *p*. The variance ratio is estimated by restricted maximum likelihood. The province mean is the same model without predictors. Under between-province validation, the effect of the held-out province cannot be estimated, so $u_p = 0$.

**Table IV.** Models, search spaces, and the combinations selected most often for the 2023 data

| Model | Hyperparameters and ranges | Selected, random validation | Selected, between-province validation |
|---|---|---|---|
| Mean | No tuning | - | - |
| Province mean | No tuning | - | - |
| Linear regression | No tuning | - | - |
| Mixed-effects [35] | No tuning | - | - |
| Ridge\* [33] | alpha 0.01–1,000 (log) | 9.85 (10/15) | 45.7 (25/34) |
| Lasso | alpha 0.001–3 (log) | 0.020 (9/15) | 0.351 (27/34) |
| SVR | C 0.1–100 (log); epsilon {0.1, 0.5, 1, 2}; gamma 0.001–1 (log) | C 65.4; epsilon 0.5; gamma 0.0035 (12/15) | C 21.8; epsilon 0.1; gamma 0.0029 (34/34) |
| Random Forest | 300 trees; depth {unlimited, 3, 6, 10}; minimum leaf size {1, 3, 5, 10, 20}; feature fraction {0.33, 0.66, 1} | Depth 10; minimum leaf size 1; feature fraction 0.33 (8/15) | Depth 10; minimum leaf size 1; feature fraction 0.33 (9/34) |
| XGBoost\* [34] | Number of trees {100, 200, 400, 600}; depth 1–4; learning rate 0.01–0.2 (log); lambda 0.1–30 (log); row and column subsampling 0.8 | 200 trees; depth 4; learning rate 0.017; lambda 1.99 (11/15) | 100 trees; depth 2; learning rate 0.083; lambda 25.3 (25/34) |
| MLP | Layers {(16), (32, 16), (64, 32)}; weight decay 10⁻⁵ to 10⁻¹ (log); learning rate 3×10⁻⁴ to 10⁻² (log) | (64, 32); weight decay 0.029; learning rate 3.7×10⁻⁴ (17/75) | (64, 32); weight decay 0.076; learning rate 3.2×10⁻⁴ (141/170) |

\* Main pair. (log) = sampled at random on a logarithmic scale. "-" means not tuned. SVR: support vector regression; MLP: multilayer perceptron. The numbers in parentheses in the last two columns show how often the combination was selected across all outer folds; for the MLP, across all folds and five seeds. The combinations selected for 2022 and the ranges of the selected values are in the repository.

Every tuned model receives the same number of trials: eight combinations from a random search [36], scored by the RMSE in the inner folds. The multilayer perceptron (MLP) is trained with Adam and squared error, a batch size of 64, and at most 400 epochs. Training stops when the error on a held-out 15% of the training data does not improve for 30 epochs. Because MLP results depend on initialization, the MLP is run with five seeds (42 to 46) and reported as a mean and standard deviation. The seed changes only the initialization and the data held out for stopping, while the folds and the hyperparameter combinations tried stay the same.

Because tuning is repeated in every outer fold, no model has a single final set of values. Table IV reports the combination selected most often. For some models this combination is not dominant, such as Random Forest under between-province validation (9 of 34 folds). What is compared between schemes is therefore the entire procedure, including tuning, not one model with the same hyperparameters. Under between-province validation in 2023, the number of trees selected most often for XGBoost lies at the lower limit of its range, so we widened the range in a sensitivity analysis (Section III-G).

### E. Leakage Test and Placebo Test

*Leakage test.* Ridge and XGBoost are retrained with the 14 main predictors plus wasting and underweight. The outer folds and the tuning procedure are the same. The decrease in RMSE shows how much these two variables improve the scores and is not interpreted as a sign of a better model.

*Placebo test.* This test checks whether, under random validation, the province-level indicators are more useful than a mere marker of the province. The nine province-level indicators are replaced with nine random numbers from an $N(0,1)$ distribution that are the same for all districts in a province. The replacement is repeated 20 times. The models with the actual indicators and with the placebos are evaluated on one repeat of random validation with the same folds, so the values can differ slightly from those in the main results table. The idea follows the finding that random predictors can appear predictive in spatial data [19]. An equivalent placebo result does not prove that the indicators are unimportant for stunting. It means only that random validation cannot distinguish the content of the indicators from province identity.

### F. Evaluation and Statistical Inference

The primary metric is the root mean squared error (RMSE) of the out-of-fold predictions,

$$
\mathrm{RMSE}_s=\sqrt{\frac{1}{n}\sum_{i=1}^{n}\left(y_i-\hat{y}_i^{(s)}\right)^2} \tag{4}
$$

where $\hat{y}_i^{(s)}$ is the prediction for district *i* under scheme $s$ from a model that was not trained on that district. We chose RMSE because large errors are more harmful and because it has the same unit as the target, percentage points. The mean absolute error (MAE) and R² are calculated as supplementary metrics. Under random validation, all three metrics are averaged over the three repeats. The numbers in this paper are rounded from the original values. RMSE, MAE, their differences, and R² are given to two decimals, except R² in the placebo test, which is given to three decimals because the differences there can be smaller than 0.01.

For RQ1, the difference between the two models under each scheme and the change in the difference are defined as

$$
D_s=\mathrm{RMSE}_s^{\mathrm{Ridge}}-\mathrm{RMSE}_s^{\mathrm{XGBoost}} \tag{5}
$$

$$
\Delta=D_{\mathrm{random}}-D_{\mathrm{between}} \tag{6}
$$

A positive $D_s$ means that XGBoost is better, and a positive $\Delta$ means that its advantage shrinks in new provinces. In this calculation, the squared error of each district is first averaged over the three repeats of random validation.

The 95% confidence intervals (CIs) are calculated with a cluster bootstrap [37]. Provinces are resampled with replacement 5,000 times, all districts in a selected province are included, and the CI limits are the 2.5th and 97.5th percentiles. The same province samples are used for all models and schemes, so the comparisons are paired. The resampling unit is the province, not the district. Districts in the same province share the values of the province-level indicators and, under between-province validation, are predicted by the same trained model. Their errors therefore cannot be treated as independent, and resampling entire provinces preserves this dependence. This resampling unit was already used in the exploratory analysis, before the protocol was fixed.

The corrected t-test for repeated data splits [38] is not used as the main test. It corrects for the correlation between results from several training and test splits within one scheme, whereas $\Delta$ compares two schemes with different fold structures on grouped data. Our bootstrap approach has two limitations. First, there are only 33 to 34 clusters. In simulations with 10 to 30 clusters, cluster bootstrap standard errors for individual-level predictors were smaller than they should be, and the bias decreased as the number of clusters grew [37]. The CIs here may therefore also be too narrow. Second, the models are not retrained on each bootstrap sample, so the uncertainty from training and tuning is not covered.

For RQ3, the RMSE improvement of each model over guessing the mean is tested with the same bootstrap. A Wilcoxon test on the RMSE per province with Holm correction [39] is reported as a secondary test. The decision rules in Table V were set before the final pipeline was run but after the exploratory results had been seen (Section III-H). A finding is described as replicated if the same rule is met in the 2022 data.

**Table V.** Decision rules

| RQ | Supported if | Otherwise |
|---|---|---|
| RQ1 | The CI of the change in the difference (Δ) is entirely above 0 | No clear evidence yet; not described as "the same" |
| RQ2 | The CI of the decrease in between-province RMSE is entirely above 0 for both Ridge and XGBoost | Reported for each model |
| RQ3 | The CI of the RMSE improvement over the mean is entirely above 0 | The model is not clearly better than the mean |
| RQ4 | The R² of XGBoost with the actual indicators does not exceed the highest R² of the 20 placebos | The actual indicators add information beyond the placebo |

### G. Sensitivity Analyses

Five additional analyses check whether the conclusions depend on particular choices. They do not replace the main results.

- *Tuning.* Ridge and XGBoost are retuned with 30 trials in both years, and the options for the number of XGBoost trees are widened to 25 to 600. RQ1 is described as robust if the CI of $\Delta$ remains entirely above 0 in both years.
- *Seeds.* Ridge and XGBoost are run with ten seeds on the 2023 data, each with one repeat of random validation.
- *Predictor level.* The main pair is run with district-level indicators only, province-level indicators only, and both combined.
- *Same districts.* The RQ1 analysis is repeated on the 477 districts available in both years.
- *Province visibility.* In provinces with at least 12 districts, 0, 1, 2, 4, or 8 districts from the test province are added to the training data, while the test data are kept fixed. The procedure is repeated ten times with the hyperparameters from between-province tuning.

### H. Reproducibility and Transparency

The analysis was run with Python 3.13.18, scikit-learn 1.6.1 [40], XGBoost 3.4.1, and PyTorch 2.11.0 in the Kaggle environment without a GPU, with 42 as the main seed. The folds can be recreated from the seed and the district order stored in the repository. The code, the dated protocol, and the library versions are available at https://github.com/gacoanphilia/Stunting-Between-Province-Validation.

The protocol is not a preregistration. When it was fixed, the exploratory results for 2023 and 2022 had already been seen. The original plan of the study was to identify positive deviance. The focus on validation and data leakage was chosen after the 2023 results had been seen, as were the placebo test and the repeated analysis on 2022. The decision rules for 2022 were fixed before the exploratory analysis of 2022 was run. The main test against guessing the mean was changed from Wilcoxon to the bootstrap after the first results had been seen, so we report both. The additional MLP seeds and the tuning sensitivity analysis were also decided on after the initial results had been seen. The agreement between the final pipeline and the exploratory results therefore shows that the analysis can be repeated; it is not an independent confirmation. The use of AI is disclosed in a statement at the end of this paper.
