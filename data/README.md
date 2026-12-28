# data: Data Sumber dan Dataset

Folder ini berisi data sumber. Dataset akhir disusun dari sini oleh kode, jadi tidak ada yang perlu diunduh.

> Semua perintah dijalankan dari folder utama repositori.
> Gambaran proyek dan hasil model ada di [README utama](../README.md).

## Isi Folder

| Berkas atau folder | Isi |
|---|---|
| [`SUMBER_DATA.md`](SUMBER_DATA.md) | Asal data, tautan, hasil pencocokan dengan sumber, dan batasannya |
| [`LISENSI_DATA.md`](LISENSI_DATA.md) | Ketentuan penggunaan data |
| [`sumber.toml`](sumber.toml) | Daftar data, tautan, dan MD5 yang dibaca kode |
| `raw/BPS_2022/`, `raw/BPS_2023/`, `raw/BPS_2024/` | Lima tabel BPS per tahun, CSV asli yang tidak diedit |
| `tabel/ikps.csv` | 9 indikator provinsi, 2022 dan 2023 |
| `tabel/y_2022.csv`, `tabel/y_2023.csv`, `tabel/y_2024.csv` | Stunting, wasting, dan underweight. Kolom `asal` menyebut sumbernya |

Tiga hal berikut hanya ada di komputer yang menjalankan kode, tidak di GitHub:

| Lokasi | Isi |
|---|---|
| `raw/stunting_kabkota_gabungan_2022_2023_2024.csv` | Dataset akhir, dibuat otomatis |
| `raw/teks_sumber/` | Teks laporan resmi, hanya untuk memeriksa ulang ke sumber |
| `processed/` | Prediksi yang disimpan `run.py` |

## Menyusun Dataset

```bash
python -m scripts.collect_data susun
```

`run.py` dan notebook menjalankannya sendiri kalau dataset belum ada. Hasilnya harus sama persis dengan dataset yang dikunci di protokol. Kalau berbeda, program berhenti.

## Kolom Dataset Akhir

Satu baris adalah satu kabupaten/kota pada satu tahun. Kuncinya `district_bps` dan `tahun`.

| Kolom | Peran | Arti |
|---|---|---|
| `stunting_pct` | Y | Prevalensi stunting balita (%) |
| `penduduk_miskin` | X kab/kota | Penduduk miskin (%) |
| `rata_lama_sekolah` | X kab/kota | Rata-rata lama sekolah (tahun) |
| `pengeluaran_per_kapita` | X kab/kota | Pengeluaran per kapita disesuaikan (ribu rupiah per orang per tahun) |
| `air_minum_layak` | X kab/kota | Rumah tangga dengan sumber air minum layak (%) |
| `sanitasi_layak` | X kab/kota | Rumah tangga dengan sanitasi layak (%) |
| `prov_apk_paud` | X provinsi | Angka partisipasi kasar PAUD usia 3-6 tahun |
| `prov_asi_eksklusif` | X provinsi | Bayi di bawah 6 bulan yang mendapat ASI eksklusif (%) |
| `prov_imunisasi_dasar_lengkap` | X provinsi | Anak 12-23 bulan dengan imunisasi dasar lengkap (%) |
| `prov_kb_modern` | X provinsi | Pemakaian kontrasepsi modern (%) |
| `prov_kepemilikan_jkn` | X provinsi | Penduduk yang memiliki JKN/Jamkesda (%) |
| `prov_ketidakcukupan_pangan_pou` | X provinsi | Penduduk dengan konsumsi pangan tidak cukup (%) |
| `prov_mp_asi` | X provinsi | Anak 6-23 bulan yang mendapat MP-ASI (%) |
| `prov_penerima_bansos_pangan` | X provinsi | Rumah tangga 40% terbawah penerima KPS/KKS atau bantuan pangan (%) |
| `prov_persalinan_nakes_faskes` | X provinsi | Persalinan ditolong tenaga kesehatan di fasilitas kesehatan (%) |
| `wasting_pct_DO_NOT_USE_AS_X`, `underweight_pct_DO_NOT_USE_AS_X` | Uji kebocoran | Wasting dan underweight (%). **Bukan X di model utama** |
| `tahun`, `district_bps`, `province`, `province_bps34` | Identitas | Tahun, daerah, 38 provinsi, dan 34 provinsi untuk validasi |
| `sumber_y`, `y_prediksi`, `flag`, `stunting_ci_lo`, `stunting_ci_hi`, `n_weighted`, `n_balita`, `jumlah_tahun_ada_y` | Mutu data | Asal survei, tanda angka prediksi (NTT 2022), tanda kurang presisi, CI 95%, dan jumlah balita |
| `ketidakcukupan_pangan_pou_kabkota` | Tidak dipakai | Tidak tersedia untuk 2023 |

## Troubleshooting

| Masalah | Solusi |
|---|---|
| `Isi dataset berbeda dari yang dikunci di protokol` | File biasanya tersimpan ulang di Excel. Jalankan `python -m scripts.collect_data susun` |
| `Tabel BPS ... belum lengkap` | Pulihkan file asli: `git checkout -- data/raw` |

---

*Kembali ke [README utama](../README.md).*
