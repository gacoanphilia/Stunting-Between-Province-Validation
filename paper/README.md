# paper: Manuscript

This folder contains the manuscript in two languages and the pipeline figure. The final paper is based on the English version in [`en/`](en). The report itself is a Word document that is submitted separately and is not in this repository. Its text follows `en/`.

> An overview of the project and the model results is in the [main README](../README.md).

## Files

| English (`en/`) | Indonesian | Content |
|---|---|---|
| [`00_title_abstract.md`](en/00_title_abstract.md) | [`00_judul_abstrak.md`](00_judul_abstrak.md) | Title, authors, abstract, keywords |
| [`01_introduction.md`](en/01_introduction.md) | [`01_pendahuluan.md`](01_pendahuluan.md) | I. Introduction, with the comparison of previous studies (Table I) |
| [`02_related_work.md`](en/02_related_work.md) | [`02_tinjauan_pustaka.md`](02_tinjauan_pustaka.md) | II. Related work |
| [`03_methodology.md`](en/03_methodology.md) | [`03_metodologi.md`](03_metodologi.md) | III. Methodology |
| [`04_results_discussion.md`](en/04_results_discussion.md) | [`04_hasil_pembahasan.md`](04_hasil_pembahasan.md) | IV. Results and discussion, with limitations |
| [`05_conclusion.md`](en/05_conclusion.md) | [`05_kesimpulan.md`](05_kesimpulan.md) | V. Conclusion |
| [`06_references.md`](en/06_references.md) | [`06_daftar_pustaka.md`](06_daftar_pustaka.md) | AI use statement and 40 references |
| [`gambar/pipeline_en.png`](gambar/pipeline_en.png) | [`gambar/pipeline.png`](gambar/pipeline.png) | Analysis pipeline (Fig. 1), drawn from the protocol and the code |

- **Indonesian version:** checked and approved by team members on December 29, 2026. Two descriptions of previous studies (Section I with Table I, and Section II-B) were corrected on December 30, 2026, in both languages, after a second check of the sources.
- **English version:** translated from the Indonesian version and read by team members on December 30, 2026. The abstract, the contributions, the discussion (Section IV-E), and the conclusion were then rewritten from the team's own text, with corrections and language polishing by Claude. If the two versions differ, the English version prevails.
- **Citations:** the Indonesian files use keys such as `[Jaya 2026]`. The English files use the numbers of the reference list.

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
