# configs: Protocol and Settings

This folder contains the analysis rules and all settings read by `run.py`.

> An overview of the project and the model results is in the [main README](../README.md).

## Files

| File | Purpose |
|---|---|
| [`protokol.md`](protokol.md) | Analysis protocol: research questions, data, validation, models, decision rules, and change log (Indonesian, summarized below) |
| [`config.toml`](config.toml) | Settings read by the code: seed, predictor lists, number of folds, and number of tuning trials |
| [`urutan_2023.txt`](urutan_2023.txt) | Row order of the 2023 data, so that the validation folds match the notebooks |
| [`acuan_notebook.csv`](acuan_notebook.csv) | 128 reference numbers from the notebooks that `run.py` must reproduce |

The content and names of these four files stay in Indonesian. The protocol is a dated document, the code looks for the files by name, and the saved predictions are linked to the settings in `config.toml`. Renaming a setting would force a full retraining.

## Protocol Summary

The Indonesian file is the authoritative version. It was fixed on December 28, 2026, before the final run but after the exploratory results were seen, so it is not a preregistration.

| Section | Content |
|---|---|
| 1 | Title and research questions (RQ1 to RQ4) |
| 2 | Data: 499 districts in 2023 (main) and 490 districts in 2022 (repeated analysis). Wasting and underweight are used only for RQ2 |
| 3 | Validation: random (5 folds, 3 repeats) and between-province (one province held out), with 5 inner folds for tuning |
| 4 | Ten models and their search spaces, with 8 random trials for every tuned model |
| 5 | RMSE as the primary metric, and 95% CIs from a cluster bootstrap by province with 5,000 resamples |
| 6 | Decision rules, shown below |
| 7 | Sensitivity analyses |
| 8 | Software versions, and the rule that the results must match the notebooks |
| 9 | Points that the paper must disclose |
| 10 | Change log, with the date, the reason, and who approved each change |

Decision rules (section 6):

| RQ | Supported if |
|---|---|
| RQ1 | The CI of the change in difference (random minus between-province) is entirely above 0 |
| RQ2 | The CI of the decrease in between-province RMSE is entirely above 0 for both Ridge and XGBoost |
| RQ3 | The CI of the RMSE improvement over the mean is entirely above 0 |
| RQ4 | The R² of XGBoost with the actual province-level indicators does not exceed the highest R² of the 20 placebo sets |

## Main Settings

| Setting in `config.toml` | Value | Meaning |
|---|---|---|
| `seed` | 42 | Data splits and tuning |
| `data.grup` | `province_bps34` | Province held out in between-province validation |
| `data.x_kabkota`, `data.x_provinsi` | 5 and 9 | District-level and province-level predictors |
| `data.bocor` | 2 | Leaky variables, used only for RQ2 |
| `validasi.lipatan`, `validasi.ulangan` | 5 and 3 | Folds and repeats of random validation |
| `model.pasangan` | Ridge, XGBoost | Main model pair |
| `model.percobaan` | 8 | Tuning trials, the same for every tuned model |
| `model.seed_mlp` | 42 to 46 | Five MLP seeds |
| `uji.bootstrap` | 5,000 | Cluster bootstrap resamples by province |
| `uji.plasebo` | 20 | Sets of random numbers per province |
| `sensitivitas.percobaan_tuning` | 30 | Tuning trials in the sensitivity analysis |
| `sensitivitas.jumlah_seed` | 10 | Seeds in the sensitivity analysis |
| `sensitivitas.tetangga` | 0, 1, 2, 4, 8 | Districts from the test province used in training |
| `sensitivitas.min_kabkota` | 12 | Minimum number of districts for a province to enter that analysis |
| `eksploratif.alpha` | 0.10 | 90% prediction intervals, exploratory only |

The tuning search spaces are in section 4 of the [protocol](protokol.md) and in `scripts/train.py`.

## Rules for Changes

- **Do not change the settings after seeing the results.** If a change cannot be avoided, record the date, the reason, and who approved it in section 10 of the protocol.
- If a setting in `config.toml` changes, the saved predictions are no longer used and `run.py` retrains the models.

---

*Back to the [main README](../README.md).*
