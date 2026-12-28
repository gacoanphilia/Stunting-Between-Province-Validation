# Validasi Antarprovinsi dan Kebocoran Data pada Prediksi Stunting Kabupaten/Kota

Final project Supervised Machine Learning. Judul masih menunggu persetujuan dosen.

**Tujuan:** menguji bagaimana validasi antarprovinsi dan kebocoran data mengubah penilaian model prediksi prevalensi stunting kabupaten/kota di Indonesia. Aturan analisis dikunci di [`configs/protokol.md`](configs/protokol.md).

## Mengulang hasil

Setiap langkah yang gagal menampilkan pesan `BERHENTI:` berisi apa yang kurang dan cara melengkapinya.

### 1. Clone repo
```
git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
cd Stunting-Validasi-Antarprovinsi
```

### 2. Pasang library (lewati kalau di Kaggle)
Pakai Python 3.13 (minimal 3.11):
```
python -m venv .venv
.venv\Scripts\activate            (Windows)
source .venv/bin/activate         (Mac atau Linux)
python -m pip install -r requirements.txt
```

### 3. Siapkan data
Tidak ada yang perlu diunduh manual. Data sumbernya ada di repo, dan dataset akhir disusun oleh kode:
```
python -m scripts.collect_data susun      susun dataset akhir
python -m scripts.collect_data            lihat semua data dan tautan resminya
```
Langkah ini boleh dilewati, karena `run.py` dan notebook menyusunnya sendiri kalau dataset belum ada. Asal data dan ketentuannya: [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

### 4a. Jalankan di komputer sendiri
```
python run.py --cepat      cek kode dulu, hasilnya tidak boleh dipakai
python run.py              run penuh
```

### 4b. Atau di Kaggle (lingkungan yang dipakai kelompok, Python 3.13.18)
Buat notebook baru, nyalakan **Internet**, pilih **Accelerator None**, lalu isi satu sel:
```
!git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
%cd Stunting-Validasi-Antarprovinsi
!python run.py
!zip -qr /kaggle/working/hasil.zip reports data/processed/oof
```
Jalankan dengan **Save Version > Save & Run All**, lalu unduh `hasil.zip`.

### 5. Cek hasilnya
`reports/ringkasan_hasil.md` harus memuat **128 dari 128 angka sama** dengan notebook.

### Notebook (opsional, hanya eksplorasi)
Setiap notebook berdiri sendiri. Kalau dataset belum ada, notebook menyusunnya lewat repo ini (di Kaggle, nyalakan **Internet**). Di komputer: `python -m notebook notebooks/`. Di Kaggle, impor file dibatasi 1 MB, jadi hapus dulu output `01` dan `02` sebelum mengimpor:
```
python -m jupyter nbconvert --clear-output --to notebook --output 02_kaggle notebooks/02_modeling.ipynb
```

## Perintah run.py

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
| `scripts/collect_data.py` | Menyusun dataset akhir, dan memeriksa asal datanya. Terpisah dari analisis |
| `data/raw/BPS_*/` | CSV asli dari situs BPS, tidak diedit |
| `data/tabel/` | Angka dari laporan Kemenkes dan IKPS |
| `data/sumber.toml` | Daftar semua data, lokasi, dan tautannya |
| `scripts/periksa.py` | Pesan kalau file, library, atau data kurang |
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
