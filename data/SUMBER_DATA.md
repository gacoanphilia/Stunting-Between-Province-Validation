# Asal dan cara pengambilan data

Catatan ini untuk bagian Data di paper. Terakhir diperbarui 28-12-2026.

## Cara data diambil

**Ini bukan web scraping.** X kab/kota diunduh sebagai tabel dari situs BPS. Y dan X provinsi dibaca dari PDF resmi yang diubah menjadi teks. Tulis di paper: "data sekunder yang diunduh dari tabel BPS dan diekstrak dari laporan resmi Kemenkes dan BPS".

| Data | Tahun | Sumber | Cara | Hasil pencocokan dengan sumber (28-12-2026) |
|---|---|---|---|---|
| Y stunting, wasting, underweight | 2022 | Buku Saku SSGI 2022, Kemenkes | Teks PDF, grafik per provinsi | 490 dari 490 daerah non-NTT sama |
| Y stunting dan CI 95% | 2023 | SKI 2023 Dalam Angka, Tabel 15.1-15.38, Kemenkes | Teks PDF | 499 dari 499 sama |
| 5 X kab/kota | 2022 | Tabel BPS (di bawah) | Unduh CSV | 512 dari 512 sama, tiap variabel |
| 5 X kab/kota | 2023 | Tabel BPS (di bawah) | Unduh CSV | 499 dari 499 sama, tiap variabel |
| 9 X provinsi | 2022 dan 2023 | Laporan IKPS 2022-2023, Lampiran 2.1-2.34, BPS No. 04200.24024 | Teks PDF, kolom Estimasi | 2022: 306 nilai dicek. 2023: hasil pencocokan **tidak tercatat** |

Pencocokan di atas memakai skrip lama di arsip, bukan `scripts/collect_data.py`.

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

Jalankan ini dulu. Script menampilkan data yang sudah ada, yang kurang, di mana menaruhnya, dan tautannya:

```
python -m scripts.collect_data
```

### Untuk menjalankan analisis: cukup satu file
`run.py` dan ketiga notebook hanya membutuhkan dataset akhir `stunting_kabkota_gabungan_2022_2023_2024.csv` (MD5 `32e51e696a4fc488fc3c0685a380d6c6`).

- **Tautan unduh:** belum tersedia, sedang disiapkan di Kaggle. Sementara ini, minta lewat [Issues](https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi/issues).
- **Di komputer:** simpan di `data/raw/`. **Di Kaggle:** pasang lewat Add Input.
- Jangan buka lalu simpan ulang di Excel, karena isinya bisa berubah dan `run.py` akan menolaknya.

### Untuk memeriksa asal data (tidak wajib)
Data sumber memeriksa isi dataset akhir. **Script ini tidak menyusun ulang dataset akhir dari nol**, karena skrip penyusun awalnya tidak tersimpan.

```
data/raw/
├── stunting_kabkota_gabungan_2022_2023_2024.csv
├── BPS_2022/      5 CSV dari situs BPS
├── BPS_2023/      5 CSV dari situs BPS
└── teks_sumber/   3 file teks dari PDF resmi
```

| Data | Cara mendapatkannya |
|---|---|
| Tabel BPS, lewat browser | Buka tautan di atas, pilih tahun, unduh CSV. Jangan mengganti isinya |
| Tabel BPS, lewat script | `python -m scripts.collect_data unduh`. Perlu kunci gratis dari https://webapi.bps.go.id/developer/ |
| `SKI_2023.txt` | Unduh PDF, lalu `pdftotext -layout <pdf> SKI_2023.txt` |
| `Laporan_IKPS_2022_2023.txt` dan `Buku_Saku_SSGI_2022.txt` | Teks PDF yang dipakai kelompok. Alat konversinya tidak tercatat. `pdftotext` boleh dicoba, tetapi belum diuji untuk dua file ini |

Setelah file ada:

```
python -m scripts.collect_data ekstrak      baca semua sumber yang ada
python -m scripts.collect_data cocokkan     bandingkan dengan dataset akhir
python -m scripts.collect_data catat        catat ukuran dan MD5 file mentah
```

BPS bisa merevisi tabelnya, jadi unduhan baru mungkin berbeda dari dataset akhir. Yang dipakai di paper tetap dataset akhir.

## Yang harus dilengkapi kelompok

1. **Tanggal unduh dan nama pengunduh** tiap file: tidak tercatat. Isi di `data/manifest_mentah.csv`.
2. **Skrip pembuat tabel awal 2023** (`stunting_kabkota_merged_ready.csv`) tidak ada di arsip. Yang ada adalah skrip penggabung dan pemeriksanya.
3. **Wasting dan underweight 2023** serta **X provinsi 2023** belum punya catatan pencocokan. Untuk X provinsi, pakai perintah `cocokkan`. Wasting dan underweight dicek manual ke SKI karena belum dibaca script ini.
4. **Ketentuan penggunaan data** BPS dan Kemenkes belum dicek, jadi data belum diunggah ke repo public.

## Batasan data

- 22 daerah NTT pada 2022 adalah hasil prediksi, bukan survei, sehingga dikeluarkan dari analisis 2022.
- Selain NTT, 6 kabupaten tidak didata pada SSGI 2022 karena alasan keamanan ([paparan Kemenkes, 3 Februari 2023](https://journal.ummat.ac.id/journals/9/articles/17596/supp/17596-57363-1-SP.pdf)). Namanya tidak disebut, sedangkan Buku Saku tetap memuat angkanya. Jadi 4 sampai 6 dari 490 daerah pada 2022 mungkin bukan hasil survei langsung.
- Puncak dan Puncak Jaya tidak masuk 2022 karena label grafiknya ganda.
- 15 daerah tidak punya Y 2023, dan 13 di antaranya di wilayah Papua.
- SSGI (2022) dan SKI (2023) adalah survei berbeda. Naik-turun antartahun tidak ditafsirkan.
