# Data sources and how the data were obtained

Notes for the Data section of the paper. Last updated 29 December 2026.

## How the data were obtained

**This is not web scraping.** The district predictors were downloaded as tables from the BPS website. Y and the province predictors were read from official PDFs converted to text. For the paper: "secondary data downloaded from BPS tables and extracted from official reports of the Ministry of Health and BPS".

| Data | Year | Source | Method | Match with the source (checked 28 December 2026) |
|---|---|---|---|---|
| Stunting, wasting, underweight | 2022 | Buku Saku SSGI 2022, Ministry of Health | PDF text, one chart per province | 490 of 490 districts outside NTT are equal |
| Stunting and 95% CI | 2023 | SKI 2023 Dalam Angka, Tables 15.1-15.38, Ministry of Health | PDF text | 499 of 499 equal |
| 5 district predictors | 2022 | BPS tables (below) | CSV download | 512 of 512 equal, every variable |
| 5 district predictors | 2023 | BPS tables (below) | CSV download | 499 of 499 equal, every variable |
| 5 district predictors | 2024 | BPS tables (below) | CSV download | 412 of 412 equal, every variable |
| 9 province predictors | 2022 and 2023 | IKPS report 2022-2023, Appendix 2.1-2.34, BPS No. 04200.24024 | PDF text, Estimate column | 306 of 306 values equal, every year |

All rows except Y 2023 were checked again with `scripts/collect_data.py` on the raw files of the group, without any difference. The check of Y 2023 used an older script in the archive.

## Links

| Data | Link |
|---|---|
| Poverty rate | https://www.bps.go.id/id/statistics-table/2/NjIxIzI=/persentase-penduduk-miskin-p0-menurut-kabupaten-kota-persen.html |
| Mean years of schooling | https://www.bps.go.id/id/statistics-table/2/NDE1IzI=/-metode-baru--rata-rata-lama-sekolah.html |
| Per capita expenditure | https://www.bps.go.id/id/statistics-table/2/NDE2IzI=/-metode-baru--pengeluaran-per-kapita-disesuaikan.html |
| Improved drinking water | https://www.bps.go.id/id/statistics-table/2/MjgzMCMy/persentase-rumah-tangga-yang-memiliki-akses-terhadap-sumber-air-minum-layak-menurut-kabupaten-kota.html |
| Improved sanitation | https://www.bps.go.id/id/statistics-table/2/Mjc0OCMy/6-2-1-persentase-rumah-tangga-yang-memiliki-akses-terhadap-sanitasi-layak-menurut-kabupaten-kota-persen.html |
| IKPS 2022-2023 | https://www.bps.go.id/id/publication/2024/12/19/b87a8f73426081075be407fe/laporan-indeks-khusus-penanganan-stunting-ikps-2022-2023.html |
| SSGI 2022 | https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/4855/ |
| SKI 2023 | https://www.badankebijakan.kemkes.go.id/ski-2023-dalam-angka/ |

## Building the dataset

The final dataset `stunting_kabkota_gabungan_2022_2023_2024.csv` is **built by the code** from files in this repository:

```
python -m scripts.collect_data build
```

`run.py` and the notebooks do this by themselves if the dataset does not exist yet. The result must be identical to the dataset locked in the protocol (MD5 `32e51e696a4fc488fc3c0685a380d6c6`). If not, the script stops.

```
data/
├── raw/
│   ├── BPS_2022/, BPS_2023/, BPS_2024/   original CSV files from BPS, 5 per year
│   ├── teks_sumber/                      texts of the official reports, not uploaded
│   └── stunting_kabkota_gabungan_2022_2023_2024.csv   built by the code, not uploaded
└── tables/
    ├── ikps.csv      9 province predictors, 2022 and 2023
    └── y_2022.csv, y_2023.csv, y_2024.csv   stunting, wasting, underweight. The column `source` names the source
```

### How much can the code read directly from the sources?

| Part of the dataset | Read by the code from the original source? |
|---|---|
| 5 district predictors 2022, 2023, 2024 | Yes, from the BPS CSV files |
| 9 province predictors 2022 and 2023 | Yes, from the text of the IKPS report |
| Stunting, wasting, underweight 2022, 490 districts outside NTT | Yes, from the text of Buku Saku SSGI 2022 |
| Stunting, CI, wasting, underweight, N 2023 | **Not yet.** Copied from the dataset of the group. Stunting and its CI were compared with the SKI PDF earlier (499 of 499 equal), wasting and underweight were not |
| NTT 2022, district undernourishment, and all Y 2024 | **Not yet.** Copied from the dataset of the group. Not used in the main analysis |

### Checking against the original sources (optional)

```
python -m scripts.collect_data                        what is there, what is missing, and the links
python -m scripts.collect_data download --years 2023  get the 5 district predictors again from the BPS WebAPI
python -m scripts.collect_data extract                read all sources that are present
python -m scripts.collect_data compare                compare them with the final dataset
python -m scripts.collect_data manifest               record the size and MD5 of the raw files
```

- `download` needs a free key from https://webapi.bps.go.id/developer/. BPS can revise its tables, so the numbers may differ. The paper always uses the final dataset.
- Put the report texts in `data/raw/teks_sumber/`. `SKI_2023.txt` is made with `pdftotext -layout <pdf> SKI_2023.txt`. The tool used to convert `Laporan_IKPS_2022_2023.txt` and `Buku_Saku_SSGI_2022.txt` was not recorded.

## Terms of use

- **BPS:** the data may be copied and shared if BPS is named as the source with the title, access date and link ([terms of use](https://acehutarakab.bps.go.id/id/term-of-use), read on 28 December 2026 on the BPS Aceh Utara website because the national page could not be opened). The IKPS report forbids copying for commercial purposes without permission.
- **Ministry of Health:** no licence statement was found on the SSGI 2022 download page. The repository therefore only holds the numbers with their source, not the PDF or the text of the book.
- The `LICENSE` in this repository covers the code, not the data.

## To be completed by the group

1. **Access dates** of the BPS tables and who downloaded them: not recorded, although the BPS terms ask for the date. Fill them in in `data/raw_manifest.csv` (made by `manifest`).
2. **Text of SKI 2023**, so that the 2023 target is also read directly by the code.
3. **Wasting and underweight 2023** compared with SKI.

## Limitations of the data

- The 22 NTT districts in 2022 are predictions, not survey results, so they are left out of the 2022 analysis.
- Besides NTT, 6 districts were not surveyed in SSGI 2022 for security reasons ([Ministry of Health slides, 3 February 2023](https://journal.ummat.ac.id/journals/9/articles/17596/supp/17596-57363-1-SP.pdf)). They are not named, while Buku Saku still lists values. So 4 to 6 of the 490 districts in 2022 may not be direct survey results.
- Puncak and Puncak Jaya are not in the 2022 data because their chart labels are ambiguous.
- 15 districts have no Y in 2023, and 13 of them are in the Papua region.
- SSGI (2022) and SKI (2023) are different surveys. Changes between years are not interpreted.
