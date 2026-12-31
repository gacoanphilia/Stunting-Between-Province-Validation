# data: Source Data and Dataset

This folder contains the source data and the final dataset that the code builds from them, so there is nothing to download.

> Run all commands from the main folder of the repository.
> An overview of the project and the model results is in the [main README](../README.md).

## Contents

| File or folder | Content |
|---|---|
| [`SUMBER_DATA.md`](SUMBER_DATA.md) | Data sources: origin, links, checks against the sources, and limitations |
| [`LISENSI_DATA.md`](LISENSI_DATA.md) | Terms of use for the data |
| [`sumber.toml`](sumber.toml) | List of data, links, and MD5 values read by the code (Indonesian) |
| [`raw/stunting_kabkota_gabungan_2022_2023_2024.csv`](raw/stunting_kabkota_gabungan_2022_2023_2024.csv) | Final dataset used by the analysis (1,423 rows and 30 columns) |
| `raw/BPS_2022/`, `raw/BPS_2023/`, `raw/BPS_2024/` | Five BPS tables per year, original CSV files that have not been edited (Indonesian) |
| `tabel/ikps.csv` | 9 province-level indicators, 2022 and 2023 |
| `tabel/y_2022.csv`, `tabel/y_2023.csv`, `tabel/y_2024.csv` | Stunting, wasting, and underweight. The `asal` column names the source |

File names, column names, and `sumber.toml` stay in Indonesian because the code looks for them by name and the files are checked against their original versions.

The final dataset is built by the code, but it is kept in `raw/` because it is the fixed input of the analysis: `scripts/preprocess.py` and the notebooks read it from there, and its MD5 value is recorded in the protocol.

The following exist only on a computer that has run the code, not on GitHub:

| Location | Content |
|---|---|
| `raw/teks_sumber/` | Text of the official reports, used only to recheck the data against the sources |
| `processed/` | Predictions saved by `run.py` |

## Building the Dataset

```bash
python -m scripts.collect_data susun
```

The final dataset is already in this repository, so this step is optional. `run.py` and the notebooks do it automatically if the file is missing. The result must be identical to the dataset fixed in the protocol. If it differs, the program stops.

## Columns of the Final Dataset

One row is one district (*kabupaten/kota*) in one year. The key is `district_bps` and `tahun`.

| Column | Role | Meaning |
|---|---|---|
| `stunting_pct` | Target | Prevalence of stunting in children under five (%) |
| `penduduk_miskin` | District-level predictor | Population living in poverty (%) |
| `rata_lama_sekolah` | District-level predictor | Mean years of schooling |
| `pengeluaran_per_kapita` | District-level predictor | Adjusted expenditure per capita (thousand rupiah per person per year) |
| `air_minum_layak` | District-level predictor | Households with access to improved drinking water (%) |
| `sanitasi_layak` | District-level predictor | Households with access to improved sanitation (%) |
| `prov_apk_paud` | Province-level predictor | Gross enrollment rate in early childhood education, ages 3–6 |
| `prov_asi_eksklusif` | Province-level predictor | Infants under 6 months who are exclusively breastfed (%) |
| `prov_imunisasi_dasar_lengkap` | Province-level predictor | Children aged 12–23 months with complete basic immunization (%) |
| `prov_kb_modern` | Province-level predictor | Use of modern contraception (%) |
| `prov_kepemilikan_jkn` | Province-level predictor | Population with JKN/Jamkesda health insurance (%) |
| `prov_ketidakcukupan_pangan_pou` | Province-level predictor | Population with insufficient food consumption (%) |
| `prov_mp_asi` | Province-level predictor | Children aged 6–23 months who receive complementary feeding (%) |
| `prov_penerima_bansos_pangan` | Province-level predictor | Households in the bottom 40% that receive KPS/KKS or food assistance (%) |
| `prov_persalinan_nakes_faskes` | Province-level predictor | Births attended by health workers in a health facility (%) |
| `wasting_pct_DO_NOT_USE_AS_X`, `underweight_pct_DO_NOT_USE_AS_X` | Leakage test | Wasting and underweight (%). **Not predictors in the main models** |
| `tahun`, `district_bps`, `province`, `province_bps34` | Identifiers | Year, district, 38 provinces, and the 34 provinces used for validation |
| `sumber_y`, `y_prediksi`, `flag`, `stunting_ci_lo`, `stunting_ci_hi`, `n_weighted`, `n_balita`, `jumlah_tahun_ada_y` | Data quality | Source survey, flag for predicted values (NTT 2022), flag for low precision, 95% CI, number of children, and number of years with a target value |
| `ketidakcukupan_pangan_pou_kabkota` | Not used | Not available for 2023 |

## Troubleshooting

The program messages are in Indonesian.

| Message | Meaning and fix |
|---|---|
| `Isi dataset berbeda dari yang dikunci di protokol` | The dataset differs from the fixed version, usually because it was saved again in Excel. Run `python -m scripts.collect_data susun` |
| `Tabel BPS ... belum lengkap` | A BPS table is missing. Restore the original files with `git checkout -- data/raw` |

---

*Back to the [main README](../README.md).*
