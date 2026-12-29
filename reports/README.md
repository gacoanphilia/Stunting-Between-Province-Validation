# reports: Final Results

All tables and figures of the paper are here. They are produced by `run.py`, so **do not edit them by hand**.

> An overview of the project and the model results is in the [main README](../README.md). The [`paper/` README](../paper/README.md) shows which file belongs to which table in the paper.

## Start Here

| File | Content |
|---|---|
| [`ringkasan_hasil.md`](ringkasan_hasil.md) | Decision for each research question under the protocol rules, and the check against the notebooks (Indonesian) |
| [`lingkungan.json`](lingkungan.json) | Run time, Python and library versions, and the MD5 of the dataset |

The figure labels are in English. The file names, column names, and `ringkasan_hasil.md` stay in Indonesian, as in the official run, so the tables can be compared line by line with a new run. The columns are explained [below](#how-to-read-the-columns).

`ringkasan_hasil.md` reports the following decisions. "Didukung" means supported.

| RQ | 2023 | 2022 |
|---|---|---|
| RQ1, change in the Ridge–XGBoost difference | 0.75 [0.36, 1.14], supported | 0.81 [0.46, 1.14], supported |
| RQ2, decrease in between-province RMSE, Ridge | 2.50 [1.47, 3.53], supported | 1.84 [0.82, 2.80], supported |
| RQ2, decrease in between-province RMSE, XGBoost | 2.14 [1.30, 2.92], supported | 2.38 [1.58, 3.23], supported |
| RQ3, clearly better than the mean between provinces | All models except XGBoost | Ridge and XGBoost |
| RQ4, R² of XGBoost: actual indicators vs. highest placebo | 0.453 vs. 0.460, supported | 0.515 vs. 0.529, supported |
| Sensitivity to 30 tuning trials | RQ1 holds | RQ1 holds |

## Main Tables (`tables/`)

| File | For | Content |
|---|---|---|
| `tabel1_hasil_model.csv` | RQ3 | RMSE, MAE, and R² of all models, and the improvement over the mean |
| `tabel2_rq1_selisih_ridge_xgboost.csv` | RQ1 | RMSE difference between Ridge and XGBoost under both validation schemes |
| `tabel3_rq2_kebocoran.csv` | RQ2 | Performance without and with wasting and underweight |
| `tabel4_rq4_plasebo.csv` | RQ4 | Actual province-level indicators compared with random numbers |

## Sensitivity Analyses and Appendices (`tables/`)

| File | Content |
|---|---|
| `s1_tuning_30_percobaan.csv` | RQ1 with 30 tuning trials |
| `s2_sepuluh_seed.csv` | Ridge and XGBoost with 10 seeds |
| `s3_level_prediktor_selisih.csv`, `s3_level_prediktor_skor.csv` | District-level predictors only, province-level predictors only, and combined |
| `s4_daerah_sama_477.csv` | RQ1 on the 477 districts available in both years |
| `s5_keterlihatan_provinsi.csv` | Error when 0 to 8 districts from the test province are used in training |
| `lampiran_hiperparameter_terpilih.csv` | Hyperparameter combination selected most often, how often it was selected, and the range of selected values |
| `lampiran_plasebo_semua_ulangan.csv` | R² of every placebo set |
| `lampiran_eksploratif_daerah.csv` | Stunting and prediction for each district. **Exploratory, not a list of findings** |
| `cek_terhadap_notebook.csv` | Comparison of 128 numbers with the notebooks |

## Figures (`figures/`)

Each figure is available as PNG (for quick viewing) and PDF (for the paper).

| File | Content | In the paper |
|---|---|---|
| `gambar1_rmse_model` | RMSE of all models under both validation schemes, 2023 | Not used |
| `gambar2_rq1_selisih` | Difference between Ridge and XGBoost, 2023 and 2022 | Fig. 2 |
| `gambar3_rq4_plasebo` | Results of the placebo test | Not used |
| `gambar4_keterlihatan_provinsi` | Error by number of districts from the test province used in training | Fig. 3 |

## How to Read the Columns

| Column | Meaning |
|---|---|
| `tahun`, `model`, `skema` | Year, model, and validation scheme: `acak` (random) or `antarprovinsi` (between-province) |
| `fitur` | Predictor set: `kabkota` (district level), `provinsi` (province level), `gabungan` (combined) |
| `ukuran` | Quantity: `Selisih, validasi acak` (difference, random), `Selisih, validasi antarprovinsi` (difference, between-province), or `Perubahan selisih` (change in difference) |
| `estimasi`, `ci_lo`, `ci_hi` | Estimate and limits of the 95% CI from the cluster bootstrap by province. For RQ1, the difference is the RMSE of Ridge minus the RMSE of XGBoost, so a positive difference means that XGBoost is better |
| `perbaikan_*` | RMSE improvement over the mean: estimate and CI limits |
| `p_wilcoxon`, `p_wilcoxon_holm` | Wilcoxon p-value, before and after the Holm correction |
| `RMSE_sd_seed` | Standard deviation across seeds, MLP only |
| `R2_tanpa_bocor`, `R2_dengan_bocor` | R² without and with the leaky variables |
| `penurunan_RMSE_*` | Decrease in RMSE after adding the leaky variables: estimate and CI limits |
| `R2_kabkota_saja`, `R2_plasebo_*`, `R2_X_provinsi_asli` | R² with district-level predictors only, with placebo indicators (mean, minimum, maximum), and with the actual province-level indicators |
| `asli_tidak_melebihi_plasebo` | True if the actual indicators do not exceed the highest placebo |
| `kabkota_terlihat`, `jumlah_provinsi` | Number of districts from the test province used in training, and number of provinces |
| `nilai_kombinasi_tersering`, `kali_dipilih`, `jumlah_tuning`, `kombinasi_berbeda` | Value in the most frequent combination, times selected, number of tuning runs, and number of different combinations |
| `nilai_min`, `nilai_maks` | Smallest and largest selected value |
| `ulangan` | Repeat or placebo set |
| `prediksi`, `batas_bawah`, `batas_atas`, `selisih`, `status` | Exploratory appendix: prediction, limits of the 90% prediction interval, observed minus predicted value, and status: `sesuai prediksi` (as predicted), `lebih rendah` (lower), or `lebih tinggi` (higher) |
| `stunting_pct`, `stunting_ci_lo`, `stunting_ci_hi` | Observed stunting prevalence (%) and its survey 95% CI |
| `R2 ... acak`, `R2 ... antarprovinsi`, `perubahan_selisih` | Ten-seed table: R² under random and between-province validation, and change in difference |
| `metrik`, `hiperparameter` | Metric and hyperparameter name |
| `nilai_notebook`, `nilai_script`, `desimal`, `sama` | Notebook value, `run.py` value, decimals in the notebook value, and whether the two match |

## Reproducing the Results

```bash
python run.py                  # train all models, then create the tables and figures
python run.py --hanya-tabel    # tables and figures only, from the saved predictions
```

`--hanya-tabel` needs the predictions in `data/processed/oof/`. That folder is not on GitHub, so run the full `run.py` first.

---

*Back to the [main README](../README.md).*
