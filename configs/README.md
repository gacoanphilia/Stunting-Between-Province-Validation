# configs: Protokol dan Pengaturan

Folder ini berisi aturan analisis dan semua pengaturan yang dibaca `run.py`.

> Gambaran proyek dan hasil model ada di [README utama](../README.md).

## Isi Folder

| Berkas | Fungsi |
|---|---|
| [`protokol.md`](protokol.md) | Pertanyaan penelitian, data, validasi, model, aturan membaca hasil, dan catatan perubahan |
| [`config.toml`](config.toml) | Pengaturan yang dibaca kode: seed, daftar X, jumlah lipatan, dan jumlah percobaan tuning |
| [`urutan_2023.txt`](urutan_2023.txt) | Urutan baris data 2023, supaya lipatan validasi sama dengan notebook |
| [`acuan_notebook.csv`](acuan_notebook.csv) | 128 angka dari notebook yang harus dihasilkan ulang oleh `run.py` |

## Pengaturan Utama

| Parameter di `config.toml` | Nilai | Fungsi |
|---|---|---|
| `seed` | 42 | Pembagian data dan tuning |
| `validasi.lipatan`, `validasi.ulangan` | 5 dan 3 | Validasi acak |
| `data.grup` | `province_bps34` | Provinsi yang ditahan pada validasi antarprovinsi |
| `model.percobaan` | 8 | Percobaan tuning, sama untuk setiap model yang dituning |
| `model.seed_mlp` | 42 sampai 46 | Lima seed MLP |
| `uji.bootstrap` | 5.000 | Ulangan cluster bootstrap per provinsi |
| `uji.plasebo` | 20 | Ulangan angka acak per provinsi |

Ruang pencarian tuning ada di bagian 4 [protokol](protokol.md) dan di `scripts/train.py`.

## Aturan Mengubah

- **Jangan mengubah pengaturan setelah melihat hasil.** Kalau terpaksa, catat tanggal, alasan, dan yang menyetujui di bagian 10 protokol.
- Kalau `config.toml` berubah, prediksi lama tidak dipakai lagi dan `run.py` melatih ulang model.

---

*Kembali ke [README utama](../README.md).*
