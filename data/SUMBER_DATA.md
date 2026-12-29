# Data Sources and Collection

Last updated on December 30, 2026 (translated into English; the content has not changed).

## How the Data Were Collected

**This is not web scraping.** The district-level predictors were downloaded as tables from the BPS website. The target and the province-level predictors were read from official PDF reports converted to text. They are secondary data, downloaded from BPS tables and extracted from official reports of the Ministry of Health and BPS.

| Data | Year | Source | Method | Check against the source |
|---|---|---|---|---|
| Stunting, wasting, underweight | 2022 | Buku Saku SSGI 2022, Ministry of Health | PDF text, charts by province | 490 of 490 districts outside NTT match |
| Stunting with 95% CI, wasting, underweight, weighted N | 2023 | SKI 2023 Dalam Angka (Revisi I), Tables 15.1–15.38, Ministry of Health | PDF text | 499 of 499 match, for each column |
| 5 district-level predictors | 2022 | BPS tables (below) | CSV download | 512 of 512 match, for each variable |
| 5 district-level predictors | 2023 | BPS tables (below) | CSV download | 499 of 499 match, for each variable |
| 5 district-level predictors | 2024 | BPS tables (below) | CSV download | 412 of 412 match, for each variable |
| 9 province-level predictors | 2022 and 2023 | IKPS Report 2022-2023, Appendices 2.1–2.34, BPS No. 04200.24024 | PDF text, "Estimasi" column | 306 of 306 values match, for each year |

All rows were checked with `scripts/collect_data.py` against the source files: the 2023 target on December 29, 2026, and the others on December 28, 2026. No values differed.

The team first accessed the data on December 5, 2026.

## Links

| Data | Link |
|---|---|
| Poverty rate | https://www.bps.go.id/id/statistics-table/2/NjIxIzI=/persentase-penduduk-miskin-p0-menurut-kabupaten-kota-persen.html |
| Mean years of schooling | https://www.bps.go.id/id/statistics-table/2/NDE1IzI=/-metode-baru--rata-rata-lama-sekolah.html |
| Expenditure per capita | https://www.bps.go.id/id/statistics-table/2/NDE2IzI=/-metode-baru--pengeluaran-per-kapita-disesuaikan.html |
| Improved drinking water | https://www.bps.go.id/id/statistics-table/2/MjgzMCMy/persentase-rumah-tangga-yang-memiliki-akses-terhadap-sumber-air-minum-layak-menurut-kabupaten-kota.html |
| Improved sanitation | https://www.bps.go.id/id/statistics-table/2/Mjc0OCMy/6-2-1-persentase-rumah-tangga-yang-memiliki-akses-terhadap-sanitasi-layak-menurut-kabupaten-kota-persen.html |
| IKPS 2022-2023 | https://www.bps.go.id/id/publication/2024/12/19/b87a8f73426081075be407fe/laporan-indeks-khusus-penanganan-stunting-ikps-2022-2023.html |
| SSGI 2022 | https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/4855/ |
| SKI 2023 | https://www.badankebijakan.kemkes.go.id/ski-2023-dalam-angka/ |

## How to Obtain the Data

The final dataset, `stunting_kabkota_gabungan_2022_2023_2024.csv`, is **built by the code** from the files in this repository:

```
python -m scripts.collect_data susun
```

`run.py` and the notebooks do this automatically if the dataset does not exist yet. The result must be identical to the dataset fixed in the protocol (MD5 `32e51e696a4fc488fc3c0685a380d6c6`). If it is not, the script stops.

```
data/
├── raw/
│   ├── BPS_2022/, BPS_2023/, BPS_2024/   original CSV files from the BPS website, 5 files per year
│   ├── teks_sumber/                      text of the official reports, not uploaded
│   └── stunting_kabkota_gabungan_2022_2023_2024.csv   built by the code, not uploaded
└── tabel/
    ├── ikps.csv      9 province-level predictors, 2022 and 2023
    └── y_2022.csv, y_2023.csv, y_2024.csv   stunting, wasting, underweight. The `asal` column names the source
```

### Which Parts the Code Can Read Directly from the Sources

| Part of the dataset | Read by the code from the original source? |
|---|---|
| 5 district-level predictors, 2022, 2023, 2024 | Yes, from the BPS CSV files |
| 9 province-level predictors, 2022 and 2023 | Yes, from the text of the IKPS report |
| Stunting, wasting, underweight 2022, 490 districts outside NTT | Yes, from the text of Buku Saku SSGI 2022 |
| Stunting, CI, wasting, underweight, N 2023 | Yes, from the text of SKI 2023. The text is not uploaded |
| NTT 2022, district-level insufficient food consumption, and all 2024 target values | **Not yet.** Copied from the team's dataset. Not used in the main analyses |

### Rechecking the Data against the Sources (Optional)

```
python -m scripts.collect_data              show which data exist, which are missing, and their links
python -m scripts.collect_data unduh        download the 5 predictors again from the BPS WebAPI
python -m scripts.collect_data ekstrak      read all available sources
python -m scripts.collect_data cocokkan     compare them with the final dataset
python -m scripts.collect_data catat        record the size and MD5 of the raw files
```

- `unduh` needs a free key from https://webapi.bps.go.id/developer/. BPS may revise its tables, so the numbers can differ. The paper always uses the final dataset.
- Place the report texts in `data/raw/teks_sumber/`. `SKI_2023.txt` was created with `pdftotext -layout <pdf> SKI_2023.txt`. The conversion tool for `Laporan_IKPS_2022_2023.txt` and `Buku_Saku_SSGI_2022.txt` was not recorded.

## Terms of Use

The data are not covered by the MIT license. The terms of BPS and the Ministry of Health are in [`LISENSI_DATA.md`](LISENSI_DATA.md).

## Data Limitations

- The 2022 values of the 22 districts in NTT (East Nusa Tenggara) are predictions, not survey results, so they are excluded from the 2022 analysis.
- Outside NTT, six regencies were not surveyed in SSGI 2022 for security reasons ([Ministry of Health presentation, February 3, 2023](https://journal.ummat.ac.id/journals/9/articles/17596/supp/17596-57363-1-SP.pdf), in Indonesian). Their names are not given, but Buku Saku still reports values for them. Therefore, 4 to 6 of the 490 values in 2022 may not be direct survey results.
- Puncak and Puncak Jaya are not included in 2022 because their chart labels are ambiguous.
- Fifteen districts have no 2023 target value, and 13 of them are in the Papua region. SKI reports them as N/A because their response rate was below 70%.
- SKI flags estimates with low precision (RSE above 25%): 3 districts for stunting, 36 for wasting, and 9 for underweight. All of them are still used.
- SSGI (2022) and SKI (2023) are different surveys. Changes between the years are not interpreted.
