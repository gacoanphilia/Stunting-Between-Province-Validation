# Asal dan cara pengambilan data

Catatan ini untuk bagian Data di paper. Terakhir diperbarui 29-12-2026.

## Cara data diambil

**Ini bukan web scraping.** X kab/kota diunduh sebagai tabel dari situs BPS. Y dan X provinsi dibaca dari PDF resmi yang diubah menjadi teks. Tulis di paper: "data sekunder yang diunduh dari tabel BPS dan diekstrak dari laporan resmi Kemenkes dan BPS".

| Data | Tahun | Sumber | Cara | Hasil pencocokan dengan sumber |
|---|---|---|---|---|
| Y stunting, wasting, underweight | 2022 | Buku Saku SSGI 2022, Kemenkes | Teks PDF, grafik per provinsi | 490 dari 490 daerah non-NTT sama |
| Y stunting dan CI 95%, wasting, underweight, N tertimbang | 2023 | SKI 2023 Dalam Angka (Revisi I), Tabel 15.1-15.38, Kemenkes | Teks PDF | 499 dari 499 sama, tiap kolom |
| 5 X kab/kota | 2022 | Tabel BPS (di bawah) | Unduh CSV | 512 dari 512 sama, tiap variabel |
| 5 X kab/kota | 2023 | Tabel BPS (di bawah) | Unduh CSV | 499 dari 499 sama, tiap variabel |
| 5 X kab/kota | 2024 | Tabel BPS (di bawah) | Unduh CSV | 412 dari 412 sama, tiap variabel |
| 9 X provinsi | 2022 dan 2023 | Laporan IKPS 2022-2023, Lampiran 2.1-2.34, BPS No. 04200.24024 | Teks PDF, kolom Estimasi | 306 dari 306 nilai sama, tiap tahun |

Semua baris dicocokkan dengan `scripts/collect_data.py` memakai file sumber: Y 2023 pada 29 Desember 2026, yang lain pada 28 Desember 2026. Tidak ada nilai yang berbeda.

Data pertama kali diakses kelompok pada 5 Desember 2026.

## Tautan

| Data | Tautan |
|---|---|
| Penduduk miskin | https://www.bps.go.id/id/statistics-table/2/NjIxIzI=/persentase-penduduk-miskin-p0-menurut-kabupaten-kota-persen.html |
| Rata-rata lama sekolah | https://www.bps.go.id/id/statistics-table/2/NDE1IzI=/-metode-baru--rata-rata-lama-sekolah.html |
| Pengeluaran per kapita | https://www.bps.go.id/id/statistics-table/2/NDE2IzI=/-metode-baru--pengeluaran-per-kapita-disesuaikan.html |
| Air minum layak | https://www.bps.go.id/id/statistics-table/2/MjgzMCMy/persentase-rumah-tangga-yang-memiliki-akses-terhadap-sumber-air-minum-layak-menurut-kabupaten-kota.html |
| Sanitasi layak | https://www.bps.go.id/id/statistics-table/2/Mjc0OCMy/6-2-1-persentase-rumah-tangga-yang-memiliki-akses-terhadap-sanitasi-layak-menurut-kabupaten-kota-persen.html |
| IKPS 2022-2023 | https://www.bps.go.id/id/publication/2024/12/19/b87a8f73426081075be407fe/laporan-indeks-khusus-penanganan-stunting-ikps-2022-2023.html |
| SSGI 2022 | https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/4855/ |
| SKI 2023 | https://www.badankebijakan.kemkes.go.id/ski-2023-dalam-angka/ |

## Cara mendapatkan data

Dataset akhir `stunting_kabkota_gabungan_2022_2023_2024.csv` **disusun oleh kode** dari file yang ada di repo ini:

```
python -m scripts.collect_data susun
```

`run.py` dan notebook menjalankannya sendiri kalau dataset belum ada. Hasilnya harus sama persis dengan dataset yang dikunci di protokol (MD5 `32e51e696a4fc488fc3c0685a380d6c6`). Kalau tidak sama, script berhenti.

```
data/
├── raw/
│   ├── BPS_2022/, BPS_2023/, BPS_2024/   CSV asli dari situs BPS, 5 file per tahun
│   ├── teks_sumber/                      teks laporan resmi, tidak diunggah
│   └── stunting_kabkota_gabungan_2022_2023_2024.csv   hasil susun, tidak diunggah
└── tabel/
    ├── ikps.csv      9 X provinsi 2022 dan 2023
    └── y_2022.csv, y_2023.csv, y_2024.csv   stunting, wasting, underweight. Kolom `asal` menyebut sumbernya
```

### Seberapa jauh kode bisa membaca langsung dari sumbernya

| Bagian dataset | Dibaca kode dari sumber asli? |
|---|---|
| 5 X kab/kota 2022, 2023, 2024 | Ya, dari CSV BPS |
| 9 X provinsi 2022 dan 2023 | Ya, dari teks Laporan IKPS |
| Stunting, wasting, underweight 2022, 490 daerah non-NTT | Ya, dari teks Buku Saku SSGI 2022 |
| Stunting, CI, wasting, underweight, N 2023 | Ya, dari teks SKI 2023. Teksnya tidak diunggah |
| NTT 2022, ketidakcukupan pangan kab/kota, dan semua Y 2024 | **Belum.** Disalin dari dataset kelompok. Tidak dipakai di analisis utama |

### Memeriksa ulang ke sumber aslinya (tidak wajib)

```
python -m scripts.collect_data              yang ada, yang kurang, dan tautannya
python -m scripts.collect_data unduh        ambil ulang 5 X dari WebAPI BPS
python -m scripts.collect_data ekstrak      baca semua sumber yang ada
python -m scripts.collect_data cocokkan     bandingkan dengan dataset akhir
python -m scripts.collect_data catat        catat ukuran dan MD5 file mentah
```

- `unduh` perlu kunci gratis dari https://webapi.bps.go.id/developer/. BPS bisa merevisi tabelnya, jadi angkanya mungkin berbeda. Yang dipakai di paper tetap dataset akhir.
- Teks laporan ditaruh di `data/raw/teks_sumber/`. `SKI_2023.txt` dibuat dengan `pdftotext -layout <pdf> SKI_2023.txt`. Alat konversi untuk `Laporan_IKPS_2022_2023.txt` dan `Buku_Saku_SSGI_2022.txt` tidak tercatat.

## Ketentuan penggunaan

Data tidak termasuk lisensi MIT. Ketentuan BPS dan Kementerian Kesehatan ada di [`LISENSI_DATA.md`](LISENSI_DATA.md).

## Batasan data

- 22 daerah NTT pada 2022 adalah hasil prediksi, bukan survei, sehingga dikeluarkan dari analisis 2022.
- Selain NTT, 6 kabupaten tidak didata pada SSGI 2022 karena alasan keamanan ([paparan Kemenkes, 3 Februari 2023](https://journal.ummat.ac.id/journals/9/articles/17596/supp/17596-57363-1-SP.pdf)). Namanya tidak disebut, sedangkan Buku Saku tetap memuat angkanya. Jadi 4 sampai 6 dari 490 daerah pada 2022 mungkin bukan hasil survei langsung.
- Puncak dan Puncak Jaya tidak masuk 2022 karena label grafiknya ganda.
- 15 daerah tidak punya Y 2023, dan 13 di antaranya di wilayah Papua. SKI menulisnya N/A karena tingkat responsnya di bawah 70%.
- SKI menandai estimasi yang kurang presisi (RSE di atas 25%): 3 daerah untuk stunting, 36 untuk wasting, dan 9 untuk underweight. Semuanya tetap dipakai.
- SSGI (2022) dan SKI (2023) adalah survei berbeda. Naik-turun antartahun tidak ditafsirkan.
