# notebooks: Eksplorasi

Folder ini berisi tiga notebook eksplorasi. **Angka paper tidak diambil dari sini**, tetapi dari `run.py`.

> Gambaran proyek dan hasil model ada di [README utama](../README.md).

## Isi Folder

| Notebook | Isi | Dibuat oleh | Lama run di Kaggle |
|---|---|---|---|
| [`01_eda.ipynb`](01_eda.ipynb) | Cek integritas, sebaran stunting, perbedaan antarprovinsi, dan perbandingan 2022 sampai 2024 | Anggota kelompok, dibantu Claude | Tidak dicatat |
| [`02_modeling.ipynb`](02_modeling.ipynb) | Sepuluh model, validasi acak dan antarprovinsi, uji kebocoran, dan uji ulang 2022 | Anggota kelompok, dibantu Claude | Sekitar 63 menit |
| [`03_robustness.ipynb`](03_robustness.ipynb) | Uji plasebo, kurva keterlihatan provinsi, label acak, kestabilan seed, dan analisis galat | Anggota kelompok, dibantu Claude | Sekitar 54 menit |

Ketiganya berdiri sendiri dan bisa dijalankan dalam urutan apa pun.

## Nomor RQ Berbeda dari Protokol

Notebook dibuat sebelum protokol, jadi masih memakai nomor lama.

| Di notebook | Di protokol dan paper |
|---|---|
| RQ2 | RQ1 |
| RQ3 | RQ2 |
| RQ1 | RQ3 |
| Uji plasebo | RQ4 |
| RQ4 (positive deviance) | Eksploratif |

## Data dan Output

Notebook membaca dataset dari `data/raw/`. Kalau belum ada, dataset disusun otomatis.

| Notebook | Folder output |
|---|---|
| 01 | `eda_outputs/` |
| 02 | `outputs_v3/` |
| 03 | `B_outputs/` |

Folder output tidak diunggah ke GitHub. Tabel dan gambarnya tetap terlihat di dalam notebook.

## Menjalankan

**Di komputer,** dari folder utama repositori:

```bash
python -m notebook notebooks/
```

**Di Kaggle,** nyalakan **Internet**. Impor dibatasi 1 MB, jadi hapus dulu output notebook 01 dan 02:

```bash
python -m jupyter nbconvert --clear-output --to notebook --output 02_kaggle notebooks/02_modeling.ipynb
```

Untuk mengecek kode saja, ubah `FAST_MODE` menjadi `True` di notebook 02 atau 03. Angkanya tidak boleh dipakai.

---

*Kembali ke [README utama](../README.md).*
