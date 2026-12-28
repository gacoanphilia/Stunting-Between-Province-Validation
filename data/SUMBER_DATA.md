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

## Susunan file mentah

Taruh isi folder `4_data_mentah` dari arsip lama ke `data/raw/`. Folder ini tidak ikut ke GitHub.

```
data/raw/
├── stunting_kabkota_gabungan_2022_2023_2024.csv   dataset akhir, MD5 32e51e696a4fc488fc3c0685a380d6c6
├── BPS_2022/   5 file CSV
├── BPS_2023/   5 file CSV
└── teks_sumber/
    ├── Laporan_IKPS_2022_2023.txt
    ├── Buku_Saku_SSGI_2022.txt
    └── SKI_2023.txt      belum ada di arsip. Buat dari PDF: pdftotext -layout <pdf> SKI_2023.txt
```

Lalu jalankan:

```
python -m scripts.collect_data ekstrak
python -m scripts.collect_data cocokkan
python -m scripts.collect_data catat
```

Mengunduh ulang X dari BPS bersifat opsional. Perlu kunci gratis dari https://webapi.bps.go.id/developer/ yang disimpan di variabel lingkungan `BPS_API_KEY`:

```
python -m scripts.collect_data unduh --tahun 2022 2023
```

BPS bisa merevisi tabelnya, jadi hasil unduhan baru mungkin berbeda dari dataset akhir. Dataset akhir tetap yang dikunci di protokol.

## Yang harus dilengkapi kelompok

1. **Tanggal unduh dan nama pengunduh** tiap file: tidak tercatat. Isi di `data/manifest_mentah.csv`.
2. **Skrip pembuat tabel awal 2023** (`stunting_kabkota_merged_ready.csv`) tidak ada di arsip. Yang ada adalah skrip penggabung dan pemeriksanya.
3. **Wasting dan underweight 2023** serta **X provinsi 2023** belum punya catatan pencocokan. Untuk X provinsi, pakai perintah `cocokkan`. Wasting dan underweight dicek manual ke SKI karena belum dibaca script ini.
4. **Ketentuan penggunaan data** BPS dan Kemenkes belum dicek, jadi data belum diunggah ke repo public.

## Batasan data

- 22 daerah NTT pada 2022 adalah hasil prediksi, bukan survei, sehingga dikeluarkan dari analisis 2022.
- Puncak dan Puncak Jaya tidak masuk 2022 karena label grafiknya ganda.
- 15 daerah tidak punya Y 2023, dan 13 di antaranya di wilayah Papua.
- SSGI (2022) dan SKI (2023) adalah survei berbeda. Naik-turun antartahun tidak ditafsirkan.
