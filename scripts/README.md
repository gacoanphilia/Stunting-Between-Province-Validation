# scripts: Pipeline Final

Folder ini berisi kode yang menghasilkan semua angka paper. Semuanya dijalankan lewat `run.py`.

> Semua perintah dijalankan dari folder utama repositori.
> Gambaran proyek dan hasil model ada di [README utama](../README.md).

## Isi Folder

| Urutan | Berkas | Fungsi |
|---|---|---|
| 1 | `periksa.py` | Memeriksa file, library, dan data sebelum mulai |
| 2 | `collect_data.py` | Menyusun dataset akhir dan memeriksa asalnya. Terpisah dari analisis |
| 3 | `preprocess.py` | Membaca dan memeriksa dataset. Tidak ada yang dipelajari dari data di sini |
| 4 | `validation.py` | Lipatan acak dan antarprovinsi, serta cluster bootstrap per provinsi |
| 5 | `train.py` | Model, tuning, dan prediksi di luar data latih |
| 6 | `evaluate.py` | Tabel, gambar, dan keputusan tiap RQ |
| - | `__init__.py` | File kosong supaya folder ini dikenali sebagai paket Python |

## Keputusan Teknis

- **Semua yang belajar dari data ada di dalam data latih.** Imputasi, scaling, dan tuning diulang di setiap lipatan.
- **Prediksi disimpan.** Run yang terputus dilanjutkan dari tugas terakhir. Simpanan hanya dipakai kalau data, pengaturan, dan kode modelnya sama.
- **Analisis hanya membaca dataset akhir,** jadi pengambilan data bisa diperiksa terpisah.

## Perintah

| Perintah | Kegunaan |
|---|---|
| `python run.py` | Semua tahap, lalu tabel dan gambar |
| `python run.py --cepat` | Mengecek kode saja, hasilnya di `data/processed/cepat/` |
| `python run.py --tahap utama bocor` | Melatih tahap tertentu tanpa membuat tabel |
| `python run.py --hanya-tabel` | Membuat ulang tabel dan gambar dari prediksi yang tersimpan |
| `python -m scripts.collect_data` | Menampilkan data yang ada, yang kurang, dan tautannya |
| `python -m scripts.collect_data susun` | Menyusun dataset akhir |

| Tahap | Untuk |
|---|---|
| `utama` | RQ1 dan RQ3 |
| `bocor` | RQ2 |
| `plasebo` | RQ4 |
| `level`, `sama477`, `seed`, `tetangga`, `tuning` | Uji sensitivitas |
| `mlp` | MLP dengan 5 seed |

Perintah untuk memeriksa data ke sumber aslinya (`unduh`, `ekstrak`, `cocokkan`, `catat`) dijelaskan di [`data/SUMBER_DATA.md`](../data/SUMBER_DATA.md).

## Troubleshooting

| Pesan | Solusi |
|---|---|
| `Python ... terlalu lama` | Pasang Python 3.13 atau 3.12 |
| `pip` gagal memasang `numpy` atau `xgboost` | Versi Python tidak cocok. Pakai 3.13 atau 3.12, bukan 3.11 atau 3.14 |
| PowerShell menolak menjalankan `activate` | Lewati aktivasi dan panggil langsung `.venv\Scripts\python` sebagai pengganti `python` |
| `File repo tidak lengkap` | Clone seluruh repositori, jangan mengunduh file satu per satu |
| `Library Python belum lengkap` | `python -m pip install -r requirements.txt` |
| `Isi dataset berbeda dari yang dikunci di protokol` | `python -m scripts.collect_data susun` |
| `Hasil latih belum lengkap` | Jalankan `python run.py` tanpa `--hanya-tabel` |

---

*Kembali ke [README utama](../README.md).*
