# Protokol Analisis

**Status: DISETUJUI 28-12-2026 10.52 WIB.** Disusun 28-12-2026 10.40 WIB.
Diverifikasi dan disetujui oleh: Dewa. Dikunci sejak commit pertama file ini di GitHub.

> **Bukan praregistrasi.** Hasil 2023 dan 2022 sudah terlihat sebelum protokol ini ditulis. Protokol ini mengunci aturan sebelum analisis dipindahkan ke `scripts/`. Setelah dikunci, setiap perubahan dicatat di bagian 10.

## 1. Judul dan pertanyaan
Judul (menunggu dosen): Validasi Antarprovinsi dan Kebocoran Data dalam Evaluasi Model Machine Learning untuk Prediksi Prevalensi Stunting Kabupaten/Kota di Indonesia

| RQ | Peran | Pertanyaan | Bukti di paper |
|---|---|---|---|
| RQ1 | Utama | Apakah selisih performa Ridge dan XGBoost berubah antara validasi acak dan antarprovinsi? | Tabel selisih RMSE dan CI |
| RQ2 | Utama | Seberapa besar performa naik kalau wasting dan underweight dimasukkan? | Tabel uji kebocoran |
| RQ3 | Pendukung | Seberapa baik indikator BPS memprediksi stunting dibanding tebakan rata-rata? | Tabel hasil semua model |
| RQ4 | Pendukung | Pada validasi acak, apakah indikator provinsi asli lebih berguna daripada angka acak per provinsi? | Tabel dan gambar plasebo |
| - | Eksploratif | Daerah mana yang stuntingnya lebih rendah dari prediksi? | Lampiran |

Nomor RQ di sini berbeda dari notebook lama: RQ1 = RQ2 lama, RQ2 = RQ3 lama, RQ3 = RQ1 lama.

## 2. Data
| | 2023 (utama) | 2022 (uji ulang) |
|---|---|---|
| Y | Prevalensi stunting balita, SKI 2023 | Prevalensi stunting balita, SSGI 2022 |
| n | 499 kab/kota, 34 provinsi | 490 kab/kota, 33 provinsi, tanpa NTT |

- File: `stunting_kabkota_gabungan_2022_2023_2024.csv`, MD5 `32e51e696a4fc488fc3c0685a380d6c6`.
- Tahun tidak digabung dalam satu model. Urutan baris 2023 mengikuti Notebook A.
- X kab/kota (5): penduduk miskin, rata-rata lama sekolah, pengeluaran per kapita, air minum layak, sanitasi layak.
- X provinsi (9): PAUD, ASI eksklusif, imunisasi dasar, KB modern, JKN, kurang pangan, MP-ASI, bansos pangan, persalinan nakes.
- **Bukan X:** wasting dan underweight, kecuali di RQ2.

## 3. Validasi
| Skema | Lipatan luar | Lipatan dalam (tuning) |
|---|---|---|
| Acak | 5 lipatan, 3 ulangan, seed 42 | KFold 5, diacak, seed 42 |
| Antarprovinsi | Satu provinsi ditahan (`province_bps34`) | GroupKFold 5 per provinsi |

Imputasi median, scaling, dan tuning hanya belajar dari data latih.

## 4. Model dan tuning
Semua model yang dituning mendapat **8 percobaan** acak, dengan skor RMSE dan seed 42.

| Model | Ruang pencarian |
|---|---|
| Mean, Province mean, Linear, Mixed-effects | Tanpa tuning |
| Ridge | alpha 0,01-1000 (log) |
| Lasso | alpha 0,001-3 (log) |
| SVR | C 0,1-100 (log); epsilon 0,1/0,5/1/2; gamma 0,001-1 (log) |
| Random Forest (300 pohon) | max_depth None/3/6/10; min_samples_leaf 1/3/5/10/20; max_features 0,33/0,66/1,0 |
| XGBoost (subsample dan colsample 0,8) | n_estimators 100/200/400/600; max_depth 1-4; learning_rate 0,01-0,2 (log); reg_lambda 0,1-30 (log) |
| MLP | hidden (16)/(32,16)/(64,32); weight_decay 1e-5 sampai 1e-1 (log); lr 3e-4 sampai 1e-2 (log) |

- **MLP:** 5 seed (42, 43, 44, 45, 46). Laporkan rata-rata dan simpangan baku, bukan seed terbaik.
- Pasangan utama: Ridge dan XGBoost.

## 5. Metrik dan ketidakpastian
- Metrik utama RMSE. Pendamping: MAE dan R2.
- CI 95%: cluster bootstrap per provinsi, 5.000 ulangan, persentil, seed 42.
- Pembanding terhadap Mean: bootstrap (utama), Wilcoxon-Holm (sekunder). Uji utama ini diganti setelah Run 1, jadi keduanya dilaporkan.
- Batasan: klaster hanya 33-34, dan bootstrap tidak melatih ulang model.

## 6. Aturan membaca hasil
Selisih = RMSE Ridge - RMSE XGBoost. Positif berarti XGBoost lebih baik.

| RQ | Didukung jika | Kalau tidak |
|---|---|---|
| RQ1 | CI perubahan selisih (acak - antarprovinsi) seluruhnya di atas 0 | Tulis "belum ada bukti jelas", bukan "sama" |
| RQ2 | CI penurunan RMSE antarprovinsi seluruhnya di atas 0, untuk Ridge dan XGBoost | Laporkan per model |
| RQ3 | CI perbaikan RMSE atas Mean seluruhnya di atas 0 | Tulis model belum jelas lebih baik daripada rata-rata |
| RQ4 | R2 XGBoost dengan X provinsi asli tidak melebihi R2 tertinggi dari 20 plasebo, pada lipatan yang sama | Tulis X provinsi asli memberi tambahan di atas plasebo |

- "Terulang" berarti aturan yang sama terpenuhi pada 2022.
- RQ4 memakai satu ulangan split untuk kedua tahun, jadi R2-nya sedikit berbeda dari tabel utama.
- Jangan membuat peringkat model antarprovinsi kalau CI selisihnya memuat 0.

## 7. Analisis sensitivitas
| Uji | Isi | Status |
|---|---|---|
| Tuning | Ridge dan XGBoost, 30 percobaan, 2023 dan 2022, seed sama. Ruang sama, kecuali n_estimators XGBoost dilebarkan menjadi 25/50/100/200/400/600 | Belum dijalankan |
| Seed | 10 seed untuk Ridge dan XGBoost (2023) | Sudah ada di Notebook B |
| Level prediktor | Kab/kota saja, provinsi saja, gabungan | Sudah ada di Notebook A |
| Daerah sama | 477 daerah yang ada di kedua tahun | Sudah ada di Notebook A |
| Keterlihatan provinsi | 0, 1, 2, 4, 8 kab/kota dari provinsi uji ikut dilatih | Sudah ada di Notebook B |

Aturan tuning 30: RQ1 disebut **tahan** jika CI perubahan selisih tetap seluruhnya di atas 0 pada kedua tahun. Kalau tidak, klaim dilemahkan. Hasil 8 percobaan tetap menjadi analisis utama, apa pun hasilnya.

Alasan pelebaran: pada uji 10 seed, 41% pilihan n_estimators ada di batas bawah (100). Jumlah percobaan dan rentang berubah bersamaan, jadi kalau hasilnya berbeda, penyebabnya tidak bisa dipisahkan.

## 8. Versi dan reproduksi
- Python 3.13.18, numpy 2.1.3, pandas 2.3.3, scipy 1.16.3, scikit-learn 1.6.1, xgboost 3.4.1. torch 2.11.0+cpu (dicek pengguna di Kaggle 28-12-2026 dengan `import torch`).
- Hasil `scripts/` harus sama dengan notebook: selisih RMSE dan R2 maksimal 0,001. Kalau lebih, cari sebabnya sebelum angka dipakai.
- Pengecualian: MLP, karena jumlah seed berubah dari 1 menjadi 5.

## 9. Yang wajib diungkap di paper
1. Fokus validasi dan kebocoran dipilih setelah hasil 2023 terlihat.
2. Plasebo dan uji ulang 2022 dirancang setelah hasil 2023 terlihat. Aturan 2022 dikunci sebelum dijalankan.
3. 2022 bukan konfirmasi independen, karena daerahnya hampir sama.
4. Uji pembanding rata-rata diganti dari Wilcoxon ke bootstrap setelah Run 1.
5. 13 dari 15 daerah tanpa data 2023 berada di Papua.
6. MLP 5 seed dan uji sensitivitas tuning (30 percobaan, rentang n_estimators lebih lebar) ditambahkan setelah hasil terlihat.
7. Pemakaian AI.

## 10. Catatan perubahan
| Tanggal (WIB) | Yang berubah | Alasan | Disetujui oleh |
|---|---|---|---|
| 28-12-2026 11.04 | Versi torch: 2.14.0+cpu menjadi 2.11.0+cpu | 2.11.0+cpu adalah versi di Kaggle | Dewa |
| 28-12-2026 | Penjelasan 5 seed MLP: seed hanya mengubah inisialisasi dan data validasi MLP. Lipatan dan tuning tetap seed 42 | Belum dijelaskan di bagian 4 | Dewa |
| 28-12-2026 | Batas 0,001 di bagian 8 ditambah kelonggaran pembulatan angka acuan (setengah digit terakhir) | Sebagian angka acuan hanya punya 3 atau 4 desimal | Dewa |
| 29-12-2026 | Kode, konfigurasi, notebook, tabel, dan gambar diterjemahkan ke bahasa Inggris. Nama file berganti: `urutan_2023.txt` menjadi `row_order_2023.txt`, `acuan_notebook.csv` menjadi `notebook_reference.csv`, `periksa.py` menjadi `checks.py`, `data/tabel/` menjadi `data/tables/`, `sumber.toml` menjadi `sources.toml`. Output notebook disimpan di `notebooks/outputs/`. Data, X, model, seed, lipatan, tuning, dan aturan uji tidak berubah | Paper berbahasa Inggris. Run ulang di Kaggle hanya untuk memastikan hasilnya sama | |
| | | | |