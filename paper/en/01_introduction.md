# I. Introduction

> **Status:** English version of [01_pendahuluan.md](../01_pendahuluan.md). The translation was read by team members on December 30, 2026. The list of contributions was rewritten from the team's own text, with corrections and language polishing by Claude. Citation numbers refer to [06_references.md](06_references.md).

Stunting prevalence in Indonesia varies widely between districts. In the 2023 Indonesian Health Survey (SKI), the median district prevalence was 22.6%, while the highest value was 50.2% [1]. District-level figures are needed to identify areas that are falling behind, but they are not always available. In 2023, 15 districts had no estimate, and in 2022 the entire province of East Nusa Tenggara (NTT) was not surveyed [2]. In such cases, predictions from published indicators can provide supplementary information, as long as their performance is assessed in an appropriate way.

Machine learning has been widely applied to stunting in Indonesia. A review of 20 articles found that random forests, support vector machines, and artificial neural networks were used most often, with accuracies from 72% to 99.92%. The same review recommended validation across regions for future research [3].

Two issues can make such performance look better than its practical usefulness justifies. The first is how the data are split. Districts in the same province share many conditions, so a random split places similar districts in both the training and the test data. Errors from random validation can be too optimistic if the model will be used outside the structure of its training data [4]. The resulting score answers a question about new districts in provinces that are already known, not about provinces without data. Among the six Indonesian stunting prediction studies compared in Table I, we found none that tested a model on a province entirely absent from the training data. Five of them used a train-test split, five-fold cross-validation, leave-one-out validation, or a different test year, and one did not report its validation method. The replication code of another study on 514 districts already forms validation folds by province, but only for a random forest [5]. The second issue is the choice of predictors. Wasting and underweight are measured in the same children and the same survey as stunting, yet they have been used as predictors [6]. Such variables are not available for districts that have not been surveyed. Features that are proxies for the target and are unavailable at prediction time are a form of data leakage [7].

Random and between-province validation have already been compared for other district-level indicators in Indonesia, and the advantage of boosting over Ridge disappeared in new provinces [8]. However, stunting was not among the targets, and we did not find a test of the change in the difference between the two models in the corresponding table. It is therefore unclear whether the same pattern holds for stunting, how uncertain it is, and how strongly anthropometric predictors affect the score at the district level. At the child level, model scores have been reported to drop when such predictors are removed [9]. This study assesses the same modeling procedures on the same districts under two validation schemes, and with and without leaky variables, so that the changes in score can be compared directly. Table I places this study among the most closely related previous work.

**Table I.** Comparison of previous studies and this study

| Study | Data and unit | Methods | Validation design | Main result | Relation to this study |
|---|---|---|---|---|---|
| Indrisari et al. [3] | 20 articles on stunting in Indonesia, 2020–2024 | Systematic review | Not applicable | Accuracy of 72% to 99.92% | Recommends validation across regions, which is carried out here |
| Kurniawan et al. [10] | SKI 2023; 514 districts, 15 without data | Correlation and linear regression | Not reported (association study) | R² of 0.16 for at-risk families | Studies associations, not prediction error outside the training data |
| Jaya et al. [11] | Ministry of Home Affairs dashboard, 2022–2024; 514 districts | Bayesian spatial model with XGBoost, RF, and Elastic Net | Trained on 2022–2023, tested on 2024 | RMSE of 0.0637 to 0.0666 (proportion scale) | Tests a new year, not new provinces |
| Dewi et al. [12] | Village Potential data (Potensi Desa) 2024; 119 districts in Java | CART, RF, XGBoost | 5 folds; how they were formed is not reported | XGBoost, RMSE 5.38 | One validation scheme; no naive baseline reported |
| Amelia et al. [13] | Central Java 2023; 35 districts | LASSO, then XGBoost, CatBoost, LightGBM | Leave-one-out | CatBoost, RMSE 2.82; R² 0.62 | One province; no naive baseline reported |
| Pasaribu et al. [6] | SKI 2023 and BPS; districts in Sumatra | Logistic regression, decision tree, RF, SVM | Not reported | RF, accuracy 0.90 | Uses wasting and underweight as predictors; their effect is measured here |
| Faruk et al. [14] | SKI 2023; 2,940 children, South Sumatra | Logistic regression, gradient boosting | 80/20 split between survey clusters | AUROC of 0.592 and 0.581 | Uses a naive baseline; holds out survey clusters, not provinces |
| Kirana et al. [9] | Community health posts (posyandu), Bangka Belitung 2024; 92,236 child records | KNN, decision tree, RF | One stratified random 80/20 split | Initial RF, F1 of 0.657 with and 0.076 without anthropometric measures | Measures the effect of anthropometric predictors at the child level in one province |
| Caraka et al. [8] | 514 districts, 34 targets, stunting not included | Ridge, boosting, IDW | Random and between-province | R², random: Ridge 0.376, boosting 0.395. Between-province: both 0.295 | Closest design; stunting is not a target, and no test of the change in the difference was found |
| Montilla et al. [15] | 2,946 US counties, tooth loss | Ridge, gradient boosting | Random, spatial blocks, between states | R², spatial blocks: Ridge 0.34, boosting 0.53 | Different topic; the result points the other way |
| **This study** | SKI 2023, 499 districts; SSGI 2022, 490 districts | 8 models and 2 mean baselines; main pair Ridge and XGBoost | Random (5 folds, 3 repeats) and between-province (34 and 33 provinces) | The advantage of XGBoost shrinks by 0.75 RMSE points in 2023 and 0.81 in 2022 | Tests the change in the difference with a CI, together with naive baselines, a placebo test, and a leaky-variable test. Between-province R² is low |

"Not reported" means that the information is absent from the article. "Not found" means that it is absent from the parts we read. Performance values cannot be compared directly across studies because the data, targets, and protocols differ.

This study aims to examine how between-province validation and data leakage change the assessment of models that predict stunting prevalence in Indonesian districts. The research questions are as follows.

- **RQ1.** Does the performance difference between Ridge and XGBoost change between random and between-province validation?
- **RQ2.** How much does performance increase when wasting and underweight are included as predictors?
- **RQ3.** How well do public indicators predict stunting compared with guessing the mean?
- **RQ4.** Under random validation, are the actual province-level indicators more useful than random numbers assigned by province?

The contributions of this study are as follows.

1. *Change in the difference.* We test, with a confidence interval, whether the performance difference between Ridge and XGBoost shifts from random to between-province validation, and repeat that check on a second survey (Table VII).
2. *Placebo test.* We use a placebo test to examine whether the actual province-level indicators add information beyond province identity alone (Table VIII).
3. *Leaky variables.* We measure how much adding wasting and underweight raises the scores under both validation schemes (Table IX).

The results are intended for researchers who build similar models and for users of their predictions. Researchers can choose a validation scheme that matches how their model will be used. Users can check whether a model's score was obtained in new provinces before applying it to districts without a survey. Section II discusses previous work in more detail, Section III describes the data and methods, Section IV presents and discusses the results, and Section V concludes.
