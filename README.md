# Validasi Antarprovinsi dan Kebocoran Data pada Prediksi Stunting Kabupaten/Kota

Final project Supervised Machine Learning. Judul masih menunggu persetujuan dosen.

**Tujuan:** menguji bagaimana validasi antarprovinsi dan kebocoran data mengubah penilaian model prediksi prevalensi stunting kabupaten/kota di Indonesia. Aturan analisis dikunci di [`configs/protokol.md`](configs/protokol.md).

## Mengulang hasil

Dataset tidak ada di repo ini. Asal dan cara mendapatkannya ada di [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

### Di Kaggle (lingkungan utama, Python 3.13.18)
Buat notebook baru, pasang dataset sebagai Input, nyalakan Internet, pilih Accelerator None, lalu isi satu sel:

```
!git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
%cd Stunting-Validasi-Antarprovinsi
!python run.py
!zip -qr /kaggle/working/hasil.zip reports data/processed/oof
```

Jalankan dengan **Save Version > Save & Run All**, lalu unduh `hasil.zip`.

### Di komputer sendiri
Taruh dataset di `data/raw/`, lalu:

```
pip install -r requirements.txt
python run.py
```

| Perintah | Kegunaan |
|---|---|
| `python run.py` | Semua tabel dan gambar |
| `python run.py --cepat` | Mengecek kode saja, hasilnya tidak boleh dipakai |
| `python run.py --tahap utama bocor` | Melatih tahap tertentu |
| `python run.py --hanya-tabel` | Membuat ulang tabel dan gambar dari hasil latih yang tersimpan |

Tugas yang sudah selesai disimpan, jadi run yang terputus bisa dilanjutkan di folder yang sama.

## Isi repo

| Lokasi | Isi |
|---|---|
| `run.py` | Satu perintah untuk semua hasil paper |
| `scripts/collect_data.py` | Pengambilan dan pencocokan data sumber. Terpisah, tidak dipanggil `run.py` |
| `scripts/preprocess.py` | Membaca dan memeriksa dataset |
| `scripts/validation.py` | Lipatan validasi dan cluster bootstrap provinsi |
| `scripts/train.py` | Model, tuning, dan prediksi di luar data latih |
| `scripts/evaluate.py` | Tabel, gambar, dan keputusan tiap RQ |
| `configs/` | Protokol, pengaturan, urutan baris 2023, dan angka acuan notebook |
| `notebooks/` | Eksplorasi. Angka paper tidak diambil dari sini |
| `reports/` | Tabel, gambar, dan `ringkasan_hasil.md` |

## Hasil yang dibuat

| File di `reports/tables/` | Untuk |
|---|---|
| `tabel1_hasil_model.csv` | RQ3, semua model dibanding rata-rata |
| `tabel2_rq1_selisih_ridge_xgboost.csv` | RQ1 |
| `tabel3_rq2_kebocoran.csv` | RQ2 |
| `tabel4_rq4_plasebo.csv` | RQ4 |
| `s1` sampai `s5` | Sensitivitas |
| `cek_terhadap_notebook.csv` | Pemeriksaan bagian 8 protokol |
| `lampiran_*` | Lampiran, termasuk analisis daerah yang eksploratif |
