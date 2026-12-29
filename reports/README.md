# reports: Hasil Akhir

Semua tabel dan gambar paper ada di sini. Isinya dibuat oleh `run.py`, jadi **jangan diedit dengan tangan**.

> Gambaran proyek dan hasil model ada di [README utama](../README.md).

## Mulai dari Sini

| Berkas | Isi |
|---|---|
| [`ringkasan_hasil.md`](ringkasan_hasil.md) | Keputusan tiap RQ menurut aturan protokol, dan hasil cek terhadap notebook |
| [`lingkungan.json`](lingkungan.json) | Waktu run, versi Python dan library, serta MD5 dataset |

## Tabel Utama (`tables/`)

| Berkas | Untuk | Isi |
|---|---|---|
| `tabel1_hasil_model.csv` | RQ3 | RMSE, MAE, dan R² semua model, serta perbaikan atas tebakan rata-rata |
| `tabel2_rq1_selisih_ridge_xgboost.csv` | RQ1 | Selisih RMSE Ridge dan XGBoost di dua cara validasi |
| `tabel3_rq2_kebocoran.csv` | RQ2 | Performa tanpa dan dengan wasting serta underweight |
| `tabel4_rq4_plasebo.csv` | RQ4 | Indikator provinsi asli dibanding angka acak |

## Uji Sensitivitas dan Lampiran (`tables/`)

| Berkas | Isi |
|---|---|
| `s1_tuning_30_percobaan.csv` | RQ1 dengan 30 percobaan tuning |
| `s2_sepuluh_seed.csv` | Ridge dan XGBoost dengan 10 seed |
| `s3_level_prediktor_selisih.csv`, `s3_level_prediktor_skor.csv` | X kab/kota saja, X provinsi saja, dan gabungan |
| `s4_daerah_sama_477.csv` | RQ1 pada 477 daerah yang ada di kedua tahun |
| `s5_keterlihatan_provinsi.csv` | Galat ketika 0 sampai 8 kab/kota dari provinsi uji ikut dilatih |
| `lampiran_hiperparameter_terpilih.csv` | Kombinasi hiperparameter yang paling sering dipilih tuning, berapa kali dipilih, dan rentang nilai terpilihnya |
| `lampiran_plasebo_semua_ulangan.csv` | R² dari setiap ulangan plasebo |
| `lampiran_eksploratif_daerah.csv` | Stunting dan prediksi per daerah. **Eksploratif, bukan daftar temuan** |
| `cek_terhadap_notebook.csv` | Perbandingan 128 angka dengan notebook |

## Gambar (`figures/`)

Setiap gambar tersedia dalam PNG (untuk dilihat cepat) dan PDF (untuk paper).

| Berkas | Isi |
|---|---|
| `gambar1_rmse_model` | RMSE semua model di dua cara validasi, 2023 |
| `gambar2_rq1_selisih` | Selisih Ridge dan XGBoost, 2023 dan 2022 |
| `gambar3_rq4_plasebo` | Hasil uji plasebo |
| `gambar4_keterlihatan_provinsi` | Galat menurut jumlah kab/kota dari provinsi uji yang ikut dilatih |

## Cara Membaca Kolom

| Kolom | Arti |
|---|---|
| `skema` | `acak` atau `antarprovinsi` |
| `ci_lo`, `ci_hi` | Batas CI 95% dari cluster bootstrap per provinsi |
| `selisih` atau `estimasi` RQ1 | RMSE Ridge dikurangi RMSE XGBoost. Positif berarti XGBoost lebih baik |
| `RMSE_sd_seed` | Simpangan baku antarseed, hanya untuk MLP |

## Membuat Ulang

```bash
python run.py                  # melatih semua model, lalu membuat tabel dan gambar
python run.py --hanya-tabel    # hanya tabel dan gambar, dari prediksi yang tersimpan
```

`--hanya-tabel` memerlukan prediksi di `data/processed/oof/`. Folder itu tidak ada di GitHub, jadi jalankan `run.py` penuh dulu.

---

*Kembali ke [README utama](../README.md).*
