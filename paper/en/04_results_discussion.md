# IV. Results and Discussion

> **Status:** English translation of [04_hasil_pembahasan.md](../04_hasil_pembahasan.md), read and checked by team members on December 30, 2026. Language editing is still in progress. Citation numbers refer to [06_references.md](06_references.md).

We first compare the models with a guess of the mean (RQ3), because a difference between two models matters only if the models beat a simple guess. We then examine how the difference changes between validation schemes (RQ1), the placebo test that helps interpret this change (RQ4), and the effect of leaky variables (RQ2). Section IV-E opens with a summary of the answers to all four questions.

### A. Comparison with Guessing the Mean (RQ3)

In new provinces, most models are still better than guessing the mean, but their predictive ability is limited. Table VI shows the results for all models. Under random validation in 2023, the mixed-effects model has the lowest RMSE (6.14), followed by Random Forest (6.23) and XGBoost (6.27). The province mean, which uses no predictors at all, already reaches an R² of 0.40. Most of the score under random validation can therefore be obtained simply by knowing the province.

The picture changes under between-province validation. The province mean falls back to the level of the overall mean (R² = −0.03), and the R² of the other eight models is only 0.18 to 0.25. Although these values are low, seven of the eight models still outperform the mean according to the bootstrap CI. The exception is XGBoost, with an improvement of 0.94 points and a CI of −0.01 to 1.95. The secondary Wilcoxon test with Holm correction is stricter and supports only Random Forest (p = 0.024). RQ3 is thus supported for seven models in 2023, but the evidence depends on the test used.

In 2022, both Ridge and XGBoost outperform the mean in new provinces, according to both the bootstrap and the secondary test (p below 0.01).

**Table VI.** Model performance under random and between-province validation

| Year | Model | RMSE, random ↓ | RMSE, between-province ↓ | MAE, random ↓ | MAE, between-province ↓ | R², random ↑ | R², between-province ↑ | RMSE improvement over the mean, between-province ↑ [95% CI] | Wilcoxon–Holm p |
|---|---|---|---|---|---|---|---|---|---|
| 2023 | Mean | 8.43 | 8.59 | 6.77 | 6.89 | 0.00 | −0.04 | reference | - |
| 2023 | Province mean | 6.53 | 8.57 | 5.13 | 6.86 | 0.40 | −0.03 | 0.02 [−0.06, 0.11] | - |
| 2023 | Linear regression | 6.83 | 7.53 | 5.35 | 5.88 | 0.34 | 0.20 | 1.05 [0.05, 2.02] | 0.285 |
| 2023 | Mixed-effects | **6.14** | 7.55 | 4.75 | 5.88 | 0.47 | 0.20 | 1.03 [0.22, 1.76] | 0.285 |
| 2023 | Ridge | 6.84 | 7.45 | 5.36 | 5.83 | 0.34 | 0.22 | 1.13 [0.22, 2.05] | 0.285 |
| 2023 | Lasso | 6.83 | 7.39 | 5.35 | 5.77 | 0.34 | 0.23 | 1.20 [0.43, 1.99] | 0.225 |
| 2023 | SVR | 6.78 | **7.28** | 5.24 | 5.64 | 0.35 | 0.25 | 1.31 [0.45, 2.17] | 0.219 |
| 2023 | Random Forest | 6.23 | 7.37 | 4.84 | 5.82 | 0.45 | 0.23 | 1.21 [0.52, 1.90] | 0.024 |
| 2023 | XGBoost | 6.27 | 7.64 | 4.90 | 6.07 | 0.45 | 0.18 | 0.94 [−0.01, 1.95] | 0.285 |
| 2023 | MLP | 6.63 | 7.59 | 5.16 | 5.96 | 0.38 | 0.19 | 0.99 [0.07, 1.93] | 0.285 |
| 2022 | Mean | 8.36 | 8.49 | 6.57 | 6.66 | −0.01 | −0.04 | reference | - |
| 2022 | Province mean | 6.62 | 8.48 | 5.23 | 6.64 | 0.37 | −0.03 | 0.01 [−0.08, 0.12] | - |
| 2022 | Ridge | 6.32 | **6.77** | 5.02 | 5.35 | 0.43 | 0.34 | 1.71 [0.75, 2.87] | <0.001 |
| 2022 | XGBoost | **5.91** | 7.17 | 4.57 | 5.65 | 0.50 | 0.26 | 1.32 [0.45, 2.25] | 0.002 |

↓ means that lower is better, and ↑ means that higher is better. Bold marks the lowest RMSE for each year and scheme; it is not evidence that the model is better than the others. RMSE and MAE are in percentage points. MLP results are the mean of five seeds; the standard deviation of its RMSE is 0.12 (random) and 0.29 (between-province). "-" means not tested.

### B. Random and Between-Province Validation (RQ1)

The advantage of XGBoost over Ridge shrinks when the test province is absent from the training data. Under random validation in 2023, the RMSE of XGBoost is 0.56 points lower than that of Ridge (CI 0.10 to 1.19). Under between-province validation, the difference becomes −0.19 (CI −0.76 to 0.44), so there is no clear evidence that either model is better. The change in the difference is 0.75 points (CI 0.36 to 1.14), entirely above zero. The same pattern appears in 2022, with a change of 0.81 points (CI 0.46 to 1.14). To put these values in perspective, they equal 10% and 12% of the between-province RMSE of Ridge in 2023 and 2022. RQ1 is supported in both years (Fig. 2). What the results show is a shrinking advantage of XGBoost, not an advantage of Ridge.

The advantage shrinks because the error of XGBoost increases more. From random to between-province validation in 2023, the RMSE of XGBoost rises by 21.8%, while that of Ridge rises by 9.1%. In 2022, the increases are 21.4% and 7.1%. In 2023, the XGBoost configuration selected most often differs between the schemes: a tree depth of 4 under random validation and 2 under between-province validation (Table IV). In 2022, the most frequent configuration is the same under both schemes (11 of 15 and 20 of 33 folds), yet the advantage still shrinks. Differences in tuning alone therefore do not seem sufficient to explain the pattern, although we did not test this directly.

![RMSE difference between Ridge and XGBoost](../../reports/figures/gambar2_rq1_selisih.png)

**Fig. 2.** RMSE difference between Ridge and XGBoost under both schemes, and the change in the difference, with 95% CIs. In the first two rows, positive values mean that XGBoost is better.

Table VII examines whether this conclusion depends on the analysis choices. Δ is positive in every row, and its CI is entirely above zero in nine of the ten rows. Across ten seeds on the 2023 data, Δ is also always positive, ranging from 0.68 to 0.87. Three points limit how these results should be read.

- *One result is not clear.* With district-level indicators only, Δ in 2023 is just 0.24 (CI −0.03 to 0.57). In contrast, the largest estimate in each year appears when the models use only province-level indicators.
- *XGBoost is not always clearly ahead under random validation.* The difference is unclear for the same 477 districts in 2023 (0.33; CI −0.04 to 0.90) and for district-level indicators only in 2023 (0.02; CI −0.25 to 0.37) and 2022 (−0.03; CI −0.17 to 0.13). In these three cases, a positive Δ means that the difference shifts toward Ridge, not that a clear advantage disappears.
- *Ridge is clearly better in new provinces in only two analyses:* the same 477 districts in 2023 (−0.57; CI −1.07 to −0.08) and district-level indicators only in 2022 (−0.46; CI −0.88 to −0.12). This result does not appear in the main analysis, so we do not use it to conclude that Ridge is superior.

**Table VII.** Change in the difference between Ridge and XGBoost in the main and sensitivity analyses

| Analysis | Year | D, random | D, between-province | Δ [95% CI] |
|---|---|---|---|---|
| Main | 2023 | 0.56 | −0.19 | 0.75 [0.36, 1.14] |
| Main | 2022 | 0.41 | −0.40 | 0.81 [0.46, 1.14] |
| 30 tuning trials | 2023 | 0.54 | −0.17 | 0.72 [0.30, 1.18] |
| 30 tuning trials | 2022 | 0.47 | −0.27 | 0.74 [0.40, 1.10] |
| Same 477 districts | 2023 | 0.33 | −0.57 | 0.90 [0.49, 1.34] |
| Same 477 districts | 2022 | 0.49 | −0.26 | 0.75 [0.33, 1.18] |
| District-level indicators only | 2023 | 0.02 | −0.22 | 0.24 [−0.03, 0.57] |
| District-level indicators only | 2022 | −0.03 | −0.46 | 0.43 [0.13, 0.81] |
| Province-level indicators only | 2023 | 0.81 | −0.36 | 1.16 [0.60, 1.72] |
| Province-level indicators only | 2022 | 0.78 | −0.11 | 0.89 [0.37, 1.51] |

D = RMSE of Ridge minus RMSE of XGBoost, in percentage points. Δ = D under random validation minus D under between-province validation, calculated before rounding.

Fig. 3 shows the transition between the two schemes for the 18 provinces that have at least 12 districts. When the training data contain no district from the test province, Ridge has a lower RMSE (7.36) than XGBoost (7.61). After eight districts are added, the RMSE of XGBoost falls to 6.58, while that of Ridge falls only to 7.05. The mixed-effects model makes the best use of these data and reaches 6.20. These values are point estimates and are not used to rank the models.

![Province visibility](../../reports/figures/gambar4_keterlihatan_provinsi.png)

**Fig. 3.** RMSE by the number of districts from the test province used in training, for 18 provinces, 2023 data.

### C. Placebo Test (RQ4)

Under random validation, the contribution of the content of the province-level indicators cannot yet be clearly separated from province identity. Adding the province-level indicators raises the R² of XGBoost in 2023 from 0.274 to 0.453 (Table VIII). However, random numbers that are constant within each province produce almost the same increase, with a mean of 0.447 and a maximum of 0.460. The 2022 results are similar: 0.515 with the actual indicators and 0.529 for the highest placebo. Under the rule in Table V, RQ4 is supported in both years because the actual indicators do not exceed the highest placebo. The same holds for Ridge. This rule is lenient, however. The actual indicators still beat 15 of the 20 placebos for XGBoost in 2023 and 16 of 20 in 2022, and 19 and 17 of 20 for Ridge. The result therefore does not prove that the content of the indicators and province identity are equivalent.

**Table VIII.** R² in the placebo test under random validation

| Year | Model | District level only | Placebo, mean [min, max] | Actual indicators |
|---|---|---|---|---|
| 2023 | Ridge | 0.270 | 0.325 [0.261, 0.368] | 0.354 |
| 2023 | XGBoost | 0.274 | 0.447 [0.427, 0.460] | 0.453 |
| 2022 | Ridge | 0.356 | 0.408 [0.369, 0.440] | 0.432 |
| 2022 | XGBoost | 0.339 | 0.507 [0.486, 0.529] | 0.515 |

One repeat of random validation, 20 placebo sets.

### D. Effect of Leaky Variables (RQ2)

Wasting and underweight make both models look much better, even under between-province validation. Adding them lowers the RMSE of both models under both schemes and in both years, with every CI above zero (Table IX). Under between-province validation in 2023, the RMSE of Ridge falls by 2.50 points and that of XGBoost by 2.14 points, so R² rises from 0.22 to 0.65 and from 0.18 to 0.57. RQ2 is supported and replicated in 2022.

This increase is much larger than the differences between models. Under between-province validation in 2023, the RMSE gap between the best and the worst model, excluding the two mean baselines, is only 0.36 points. Between-province validation also does not remove the effect of the leaky variables, so the two problems need to be checked separately.

**Table IX.** Effect of wasting and underweight

| Year | Model | Validation | R² without | R² with | Decrease in RMSE [95% CI] |
|---|---|---|---|---|---|
| 2023 | Ridge | Random | 0.34 | 0.70 | 2.21 [1.54, 2.93] |
| 2023 | Ridge | Between-province | 0.22 | 0.65 | 2.50 [1.47, 3.53] |
| 2023 | XGBoost | Random | 0.45 | 0.69 | 1.59 [1.08, 2.10] |
| 2023 | XGBoost | Between-province | 0.18 | 0.57 | 2.14 [1.30, 2.92] |
| 2022 | Ridge | Random | 0.43 | 0.76 | 2.20 [1.75, 2.71] |
| 2022 | Ridge | Between-province | 0.34 | 0.65 | 1.84 [0.82, 2.80] |
| 2022 | XGBoost | Random | 0.50 | 0.76 | 1.86 [1.47, 2.31] |
| 2022 | XGBoost | Between-province | 0.26 | 0.67 | 2.38 [1.58, 3.23] |

### E. Discussion

Table X summarizes the answers to the four research questions and their limits.

**Table X.** Summary of the answers to the research questions

| RQ | Answer | Main evidence | Limits |
|---|---|---|---|
| RQ1 | Yes. The advantage of XGBoost over Ridge shrinks in new provinces | Δ 0.75 [0.36, 1.14] in 2023 and 0.81 [0.46, 1.14] in 2022 (Table VII) | With district-level indicators only, Δ in 2023 is not clear. In the main analysis, Ridge is not shown to be better |
| RQ2 | Scores rise substantially, also under between-province validation | Between-province RMSE in 2023 falls by 2.50 [1.47, 3.53] for Ridge and 2.14 [1.30, 2.92] for XGBoost (Table IX) | This increase does not show an ability to predict districts without a survey |
| RQ3 | Most models are better than guessing the mean, but their ability is limited | Seven of the eight models in 2023, with a between-province R² of 0.18 to 0.25 across all eight (Table VI) | XGBoost in 2023 is not clearly better. The secondary test in 2023 supports only Random Forest |
| RQ4 | Not clear. The contribution of the content of the province-level indicators cannot yet be separated from province identity | R² of XGBoost in 2023: 0.453 with the actual indicators, 0.460 for the highest placebo (Table VIII) | The actual indicators still beat 15 and 16 of the 20 placebos for XGBoost (2023 and 2022) |

*Random and between-province scores answer different questions.* The direction of the RQ1 result agrees with Caraka et al., who found that the advantage of boosting over Ridge disappeared between provinces for 34 other indicators in Indonesia [8], and with evidence from ecology that flexible models can lead under random validation but transfer less well [17]. Our study adds a measure of uncertainty for this change in the case of stunting. The result of Montilla et al. points the other way, because boosting was more robust than Ridge on spatial blocks [15]. This contrast may arise because nine of our 14 predictors are measured at the province level. We have not tested this explanation on their data.

*Province identity explains part of the pattern.* Three results point to the same explanation: the province mean scores well under random validation, the placebo gives XGBoost almost the same score as the actual indicators, and the largest change in the difference appears with province-level indicators only. Nine of our 14 predictors have the same value for every district in a province. Under random validation, a tree-based model may use these values to recognize the province and then lose that information in a new province. This is consistent with the warning that a high score does not prove that the predictors are meaningful [19]. The explanation is incomplete, however, because in 2022 the difference also shifts toward Ridge with district-level indicators only. Differences in training size and extrapolation may also play a role.

*Anthropometric variables change the meaning of the score.* An R² of 0.65 cannot be read as an ability to predict districts without a survey, because wasting and underweight are known only after the children have been measured, and by then stunting can also be calculated. The direction agrees with findings at the child level, where scores dropped sharply when anthropometric measures were removed [9]. The size of the effect cannot be compared, because that study predicts individual children and ours predicts districts, and the metrics also differ. Studies that use both variables [6] can still be useful for describing how nutrition problems are related, but their scores answer a different question.

*Implications for model users.* When some districts in a province have already been surveyed, random validation can be used because it is closer to how the model will be applied, and models that use province information are reasonable. When an entire province has not been surveyed, as with NTT in 2022, between-province validation is more appropriate, and an advantage that a complex model shows under random validation should not be relied on. These results are not meant to replace the small area estimates produced by official institutions, because what we assess here is how models are evaluated.

### F. Limitations

1. The research focus, the placebo test, and the repeated analysis on 2022 were chosen after the 2023 results had been seen. The 2022 data also cover mostly the same districts, so they are not an independent confirmation.
2. The between-province R² is low. These models are not yet suitable for filling in values for districts without a survey.
3. There are only 33 to 34 clusters, and the models are not retrained on each bootstrap sample, so the CIs may be too narrow. Even in simulations with 30 clusters, cluster bootstrap standard errors for individual-level predictors were still slightly too small [37].
4. The target is a survey estimate with sampling error. SKI 2023 flags low-precision estimates in 3 districts for stunting, 36 for wasting, and 9 for underweight [1]. All of them are still used.
5. In 2022, 4 to 6 target values may not be direct survey results, and 13 of the 15 districts without 2023 data are in Papua.
6. The RQ1 conclusion applies only to Ridge and XGBoost, and provinces that border the test province remain in the training data.
7. This analysis does not test causal relationships.
