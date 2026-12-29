# paper: Manuscript

This folder contains the manuscript and the pipeline figure. The final paper will be in English.

> An overview of the project and the model results is in the [main README](../README.md).

## Files

| File | Content | Status |
|---|---|---|
| [`00_judul_abstrak.md`](00_judul_abstrak.md) | Title, authors, abstract, keywords | Indonesian, checked |
| [`01_pendahuluan.md`](01_pendahuluan.md) | I. Introduction, with the comparison of previous studies (Table I) | Indonesian, checked |
| [`02_tinjauan_pustaka.md`](02_tinjauan_pustaka.md) | II. Related work | Indonesian, checked |
| [`03_metodologi.md`](03_metodologi.md) | III. Methodology | Indonesian, checked |
| [`04_hasil_pembahasan.md`](04_hasil_pembahasan.md) | IV. Results and discussion, with limitations | Indonesian, checked |
| [`05_kesimpulan.md`](05_kesimpulan.md) | V. Conclusion | Indonesian, checked |
| [`06_daftar_pustaka.md`](06_daftar_pustaka.md) | AI use statement and 40 references | Indonesian, checked |
| [`gambar/pipeline.png`](gambar/pipeline.png) | Analysis pipeline (Fig. 1) | Drawn from the protocol and the code |

"Checked" means that team members have read and approved the file. Citation keys such as `[Jaya 2026]` refer to `06_daftar_pustaka.md` and become numbers in the final paper.

## Where the Numbers Come From

The table numbers in the paper differ from the file names in [`reports/tables/`](../reports/tables). Every result can be traced as follows.

| Paper | Source |
|---|---|
| Table I | The cited studies |
| Table II | Final dataset, built by `scripts/collect_data.py` |
| Table III | BPS tables and the IKPS report, linked in [`data/SUMBER_DATA.md`](../data/SUMBER_DATA.md) |
| Table IV | [`configs/protokol.md`](../configs/protokol.md), section 4 (ranges) and `lampiran_hiperparameter_terpilih.csv` (selected values) |
| Table V | [`configs/protokol.md`](../configs/protokol.md) |
| Table VI (RQ3) | `tabel1_hasil_model.csv` |
| Table VII (RQ1) | `tabel2_rq1_selisih_ridge_xgboost.csv`, `s1_tuning_30_percobaan.csv`, `s4_daerah_sama_477.csv`, `s3_level_prediktor_selisih.csv` |
| Table VIII (RQ4) | `tabel4_rq4_plasebo.csv` and `lampiran_plasebo_semua_ulangan.csv` |
| Table IX (RQ2) | `tabel3_rq2_kebocoran.csv` |
| Table X | Summary of Tables VI to IX |
| Fig. 2 | [`gambar2_rq1_selisih.png`](../reports/figures/gambar2_rq1_selisih.png) |
| Fig. 3 | [`gambar4_keterlihatan_provinsi.png`](../reports/figures/gambar4_keterlihatan_provinsi.png), from `s5_keterlihatan_provinsi.csv` |

The numbers in the paper are rounded from the unrounded results: two decimals for RMSE, MAE, their differences, and R²; three decimals for the placebo R² and p-values. `gambar1_rmse_model` and `gambar3_rq4_plasebo` are not used in the paper because Tables VI and VIII show the same results.

---

*Back to the [main README](../README.md).*
