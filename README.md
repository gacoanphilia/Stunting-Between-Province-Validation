# Validasi Antarprovinsi dan Kebocoran Data dalam Evaluasi Model Machine Learning untuk Prediksi Prevalensi Stunting Kabupaten/Kota di Indonesia

Proyek ini menguji apakah penilaian model machine learning untuk prevalensi stunting berubah ketika model diuji di provinsi yang belum pernah dilihatnya, dan ketika ada variabel bocor di dalam data. Hasilnya ditujukan untuk peneliti dan pembuat kebijakan yang memakai prediksi stunting tingkat kabupaten/kota.

> Judul masih menunggu persetujuan dosen.

**FINAL PROJECT SUPERVISED MACHINE LEARNING**  
**Program Studi**: S-1 Sains Data  
**Semester**: Gasal 2026/2027

**Dosen Pengampu**: Novri Suhermi, S.Si., M.Sc.

**Anggota Kelompok**

| No | Nama |
|---|---|
| 1 | Sharliz Mayalpen Zafirah |
| 2 | Athaya Salsabila Alhen |
| 3 | Nabila Chesaria Octavia Putri |
| 4 | Amelia Widiastuti |
| 5 | Dewa Putra Yuda |
| 6 | Marvelio Jonathan Wijaya |

## Tujuan Proyek

Model prediksi biasanya dinilai dengan membagi data secara acak. Untuk data daerah, cara ini bisa terlalu optimistis: kabupaten/kota dari provinsi yang sama muncul di data latih dan data uji sekaligus. Penilaian juga bisa terlalu bagus kalau prediktornya diukur dari anak yang sama dengan stunting, misalnya wasting dan underweight.

Kami membandingkan **validasi acak** dengan **validasi antarprovinsi** (satu provinsi penuh disembunyikan saat model dilatih). Analisis utama memakai 499 kabupaten/kota tahun 2023, lalu diulang pada 490 kabupaten/kota tahun 2022.

Pertanyaan yang dijawab:

1. **RQ1:** Apakah selisih performa Ridge dan XGBoost berubah antara validasi acak dan antarprovinsi?
2. **RQ2:** Seberapa besar performa naik kalau wasting dan underweight dimasukkan?
3. **RQ3:** Seberapa baik indikator BPS memprediksi stunting dibanding tebakan rata-rata?
4. **RQ4:** Pada validasi acak, apakah indikator provinsi asli lebih berguna daripada angka acak per provinsi?

### Temuan Utama

RMSE dalam poin persen. Angka dalam kurung adalah interval kepercayaan (CI) 95%.

1. **Keunggulan XGBoost menyusut di provinsi baru.** Pada 2023, RMSE XGBoost lebih rendah 0,56 (0,10 sampai 1,19) daripada Ridge di validasi acak. Di validasi antarprovinsi selisihnya tidak jelas lagi: -0,19 (-0,76 sampai 0,44). Perubahannya 0,75 (0,36 sampai 1,14) pada 2023 dan 0,81 (0,46 sampai 1,14) pada 2022.
2. **Variabel bocor membuat model tampak jauh lebih baik.** Setelah wasting dan underweight dimasukkan, R² Ridge antarprovinsi naik dari 0,22 menjadi 0,65 pada 2023, dan dari 0,34 menjadi 0,65 pada 2022.
3. **Kemampuan prediksi antarprovinsi terbatas.** Pada 2023, 7 dari 8 model jelas lebih baik daripada tebakan rata-rata, tetapi R²-nya hanya 0,19 sampai 0,25. XGBoost belum jelas lebih baik.
4. **Pada validasi acak, isi indikator provinsi belum dapat dibedakan dengan jelas dari identitas provinsi.** R² XGBoost dengan indikator asli 0,453, sedangkan dengan angka acak per provinsi mencapai 0,460 (tertinggi dari 20 ulangan). Pada 2022 polanya sama: 0,515 dan 0,529. Indikator asli masih mengungguli 15 dan 16 dari 20 ulangan, jadi hasil ini tidak membuktikan bahwa keduanya sama.

### Hasil Model

Data 2023, 499 kabupaten/kota. RMSE lebih rendah berarti lebih baik.

| Model | RMSE acak | RMSE antarprovinsi | R² acak | R² antarprovinsi |
|---|---|---|---|---|
| Mean (tebakan rata-rata) | 8,43 | 8,59 | 0,00 | -0,04 |
| Province mean | 6,53 | 8,57 | 0,40 | -0,03 |
| Linear | 6,83 | 7,53 | 0,34 | 0,20 |
| Mixed-effects | 6,14 | 7,55 | 0,47 | 0,20 |
| Ridge | 6,84 | 7,45 | 0,34 | 0,22 |
| Lasso | 6,83 | 7,39 | 0,34 | 0,23 |
| SVR | 6,78 | 7,28 | 0,35 | 0,25 |
| Random Forest | 6,23 | 7,37 | 0,45 | 0,23 |
| XGBoost | 6,27 | 7,64 | 0,45 | 0,18 |
| MLP (rata-rata 5 seed) | 6,63 | 7,59 | 0,38 | 0,19 |

- **Metrik utama** RMSE, karena satuannya sama dengan prevalensi stunting (poin persen). MAE dan R² sebagai pendamping.
- **Bukan peringkat model.** Banyak selisih antarmodel kecil dan CI-nya saling tumpang tindih.
- **Asal angka:** run penuh `run.py` di Kaggle, selesai 29 Desember 2026. Tabel lengkap ada di [`reports/tables/`](reports/tables).

### Keterbatasan

- Fokus validasi dan kebocoran dipilih setelah hasil 2023 terlihat. [Protokol](configs/protokol.md) mengunci aturan sebelum run final, tetapi bukan praregistrasi.
- Data 2022 bukan konfirmasi independen, karena daerahnya hampir sama dengan 2023.
- Provinsinya hanya 33 sampai 34, jadi CI bisa sedikit terlalu sempit.
- Dengan 5 indikator kabupaten/kota saja, perubahan pada RQ1 belum jelas untuk 2023: 0,24 (-0,03 sampai 0,57).
- 15 kabupaten/kota tidak punya data 2023 karena tingkat respons surveinya di bawah 70%, dan 13 di antaranya di wilayah Papua.
- Hasilnya adalah hubungan antardaerah, bukan sebab-akibat, dan tidak berlaku untuk anak per individu.
- Daftar daerah dengan stunting lebih rendah dari prediksi hanya eksploratif, bukan temuan.

## Alur Kerja

```
data/raw/BPS_* + data/tabel/
      │  collect_data.py
      ▼
dataset akhir
      │  preprocess.py, validation.py, train.py
      ▼
prediksi (validasi acak dan antarprovinsi)
      │  evaluate.py
      ▼
reports/  (tabel dan gambar)
```

`run.py` menjalankan semua langkah itu. Aturannya dikunci di `configs/`. Imputasi, scaling, dan tuning selalu dilakukan di dalam data latih.

Rincian tiap bagian: [`configs/`](configs/README.md) · [`data/`](data/README.md) · [`notebooks/`](notebooks/README.md) · [`reports/`](reports/README.md) · [`scripts/`](scripts/README.md)

## Sumber Data

| Data | Sumber | Dipakai sebagai |
|---|---|---|
| Prevalensi stunting 2023 | [SKI 2023 Dalam Angka](https://www.badankebijakan.kemkes.go.id/ski-2023-dalam-angka/), Kementerian Kesehatan | Y, analisis utama |
| Prevalensi stunting 2022 | [Buku Saku SSGI 2022](https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/4855/), Kementerian Kesehatan | Y, uji ulang |
| 5 indikator kabupaten/kota | Tabel BPS ([tautan tiap tabel](data/SUMBER_DATA.md#tautan)) | X |
| 9 indikator provinsi | [Laporan IKPS 2022-2023](https://www.bps.go.id/id/publication/2024/12/19/b87a8f73426081075be407fe/laporan-indeks-khusus-penanganan-stunting-ikps-2022-2023.html), BPS | X |

**Dataset akhir:** 1.423 baris dan 30 kolom (2022, 2023, dan 2024). Berkasnya tidak diunggah, karena disusun oleh kode dari data di repositori ini. Data 2024 hanya dipakai untuk eksplorasi.

## Notebook

Notebook hanya untuk eksplorasi. Angka paper diambil dari `reports/`.

| Notebook | Isi |
|---|---|
| [`01_eda.ipynb`](notebooks/01_eda.ipynb) | Pemeriksaan dan eksplorasi data |
| [`02_modeling.ipynb`](notebooks/02_modeling.ipynb) | Perbandingan model, dua cara validasi, uji kebocoran, uji ulang 2022 |
| [`03_robustness.ipynb`](notebooks/03_robustness.ipynb) | Uji plasebo, kestabilan seed, dan analisis galat |

## Cara Menjalankan

Prasyarat: Git dan **Python 3.13 atau 3.12**. Python 3.11 dan 3.14 tidak bisa dipakai, karena sebagian library di `requirements.txt` tidak tersedia untuk versi itu. Mac dengan prosesor Intel juga tidak didukung oleh versi torch yang dipakai, jadi gunakan Kaggle. Tidak perlu GPU. Kalau ada yang kurang, program berhenti dengan pesan `BERHENTI:` berisi penyebab dan cara memperbaikinya.

1. **Clone repositori:**
```bash
git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
cd Stunting-Validasi-Antarprovinsi
```

2. **Pasang library:**
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # Mac atau Linux
python -m pip install -r requirements.txt
```

3. **Data:** tidak ada yang perlu diunduh. Dataset disusun otomatis pada run pertama.

4. **Jalankan:**
```bash
python run.py --cepat      # mengecek kode saja, angkanya tidak boleh dipakai
python run.py              # run penuh, sekitar 2 jam di Kaggle
```

5. **Periksa hasil:** `reports/ringkasan_hasil.md` harus memuat **128 dari 128 angka sama** dengan notebook.

### Di Kaggle

Hasil resmi dibuat di Kaggle dengan Python 3.13.18. Buat notebook baru, nyalakan **Internet**, pilih **Accelerator None**, lalu isi satu sel:

```
!git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
%cd Stunting-Validasi-Antarprovinsi
!python run.py
!zip -qr /kaggle/working/hasil.zip reports data/processed/oof
```

Jalankan dengan **Save Version > Save & Run All**, lalu unduh `hasil.zip`. Kaggle memakai library bawaannya sendiri. Kalau versinya sudah berubah, angkanya bisa sedikit berbeda, dan `reports/ringkasan_hasil.md` akan menyebutkannya.

## Struktur Direktori

```
Stunting-Validasi-Antarprovinsi/
├── README.md             # file ini
├── LOG_AI.md             # ringkasan penggunaan AI
├── LICENSE               # lisensi MIT untuk kode
├── requirements.txt      # library dan versinya
├── run.py                # satu perintah untuk semua tabel dan gambar
├── configs/              # protokol dan pengaturan
├── data/
│   ├── LISENSI_DATA.md   # ketentuan penggunaan data
│   ├── raw/              # CSV asli BPS, tidak diedit
│   └── tabel/            # angka dari laporan Kemenkes dan IKPS
├── notebooks/            # eksplorasi
├── paper/                # gambar pipeline dan naskah paper
├── reports/              # tabel dan gambar hasil run.py
└── scripts/              # pipeline final
```

## Lisensi

- **Kode dan notebook:** [MIT](LICENSE).
- **Data:** tidak termasuk lisensi MIT. Ketentuannya mengikuti BPS dan Kementerian Kesehatan, lihat [`data/LISENSI_DATA.md`](data/LISENSI_DATA.md).
- **Tabel dan gambar di `reports/`:** belum diberi lisensi terpisah. Kalau mengutipnya, sebutkan proyek ini dan sumber datanya.

## Deklarasi Penggunaan AI

- **Alat AI:** Claude (Anthropic).
- **Peran pengguna:** seluruh pemakaian AI di proyek ini **diorkestrasi oleh anggota kelompok**. Anggota kelompok menyusun instruksi kerja, menentukan sumber yang wajib diikuti, dan memerintahkan setiap tahap, termasuk pembuatan log yang mencatat setiap interaksi. Format dan isi paper juga dikendalikan oleh anggota kelompok. Ringkasannya ada di [`LOG_AI.md`](LOG_AI.md), dan log lengkapnya disimpan oleh kelompok.
- **Peran AI:** mengerjakan instruksi dan memberi usulan. Usulan yang menyangkut analisis baru dipakai setelah disetujui pengguna, dan persetujuannya dicatat di log atau di bagian 10 protokol.

| Yang ditentukan atau dikerjakan pengguna | Yang dibantu Claude |
|---|---|
| Arah proyek: fokus ke paper, notebook hanya untuk eksplorasi, dan aturan pencatatan log | Menulis dan memperbarui log sesuai format yang diminta |
| Persetujuan protokol, uji plasebo sebagai RQ4, cluster bootstrap, 5 seed MLP, dan uji tuning 30 percobaan | Menyusun draf protokol dan menjelaskan pilihan serta kelemahannya |
| Keputusan bahwa data harus disusun sepenuhnya oleh kode dan repositori harus bisa dijalankan siapa pun | Menulis sebagian besar kode di `scripts/` dan `run.py`, serta membantu pembuatan ketiga notebook |
| Penyediaan data mentah, serta run notebook dan `run.py` di Kaggle | Mencocokkan data dengan sumber dan memeriksa hasil run |
| Pemilihan judul untuk diajukan ke dosen | Mengusulkan judul, mencari penelitian terdahulu, serta menulis draf README dan draf teks paper |

**Verifikasi:**

- **Otomatis:** 128 angka dari `run.py` dicocokkan dengan notebook, dan dataset diperiksa dengan MD5. Data untuk analisis utama (2022 dan 2023) juga dicocokkan dengan sumber aslinya, dan tidak ada nilai yang berbeda ([rincian](data/SUMBER_DATA.md)).
- **Oleh kelompok:** protokol dan perubahannya disetujui sebelum run final. Kode sudah diverifikasi anggota kelompok pada 28 Desember 2026.
- **Penelitian terdahulu:** sepuluh studi pembanding dibaca anggota kelompok di naskah aslinya, pada bagian yang dikutip.
- **Rujukan metode:** enam rujukan utama dan sembilan rujukan pendukung dibaca anggota kelompok pada bagian yang dikutip.

Kelompok bertanggung jawab penuh atas seluruh isi repositori ini.

---

*Repositori ini disusun untuk memenuhi final project mata kuliah Supervised Machine Learning.*