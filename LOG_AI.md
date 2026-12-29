# Log Penggunaan AI

Ringkasan pemakaian AI di proyek ini. Alat yang dipakai: Claude (Anthropic). Semua instruksi disusun dan pengerjaannya dikendalikan oleh anggota kelompok. Log lengkap per interaksi disimpan oleh kelompok.

Deklarasi penggunaan AI ada di [README](README.md#ai-use-declaration).

| Tanggal | Tujuan | Yang dipakai atau diubah kelompok | Verifikasi |
|---|---|---|---|
| 28-12-2026 | Mencari penelitian terdahulu dan mengusulkan judul | Rujukan utama dibatasi pada stunting di Indonesia. Judul usulan dibawa ke dosen dan disetujui, 29-12-2026 | Sudah diverifikasi anggota kelompok, 29-12-2026: sembilan studi, pada bagian yang dikutip |
| 28-12-2026 | Menyusun draf protokol analisis | Disetujui dengan 4 keputusan: uji plasebo, cluster bootstrap, 5 seed MLP, dan uji tuning 30 percobaan | Sudah diverifikasi anggota kelompok, 28-12-2026 |
| 28-12-2026 | Membantu pembuatan tiga notebook dan mengoreksi cara membaca hasilnya | Notebook dijalankan ulang oleh kelompok di Kaggle | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 28-12-2026 | Menulis sebagian besar kode di `scripts/` dan `run.py` | Dipakai. Data disusun oleh kode, tanpa unduhan dari Kaggle | Sudah diverifikasi anggota kelompok, 28-12-2026 |
| 28-12-2026 | Menulis draf Bab III dan sketsa gambar pipeline | Belum final. Akan disunting kelompok | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 28-12-2026 | Menyusun draf deskripsi dataset untuk Kaggle | Tidak dipakai di repositori ini. Data disusun oleh kode | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Memeriksa hasil run penuh | 128 dari 128 angka sama dengan notebook | Pengecekan otomatis di `run.py` |
| 29-12-2026 | Menerjemahkan repositori ke bahasa Inggris | Ditolak. Repositori dikembalikan ke bahasa Indonesia | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Menulis draf README dan ketentuan data | Nama, pembuat notebook, dan pemeriksa kode diisi kelompok | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Mencocokkan data 2023 dengan PDF SKI 2023 dan menambah pembacanya di `collect_data.py` | 499 dari 499 daerah sama untuk semua kolom yang dipakai | Pengecekan otomatis di `collect_data.py`. Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Membuat gambar pipeline yang bisa diedit | Versi akhir dipilih kelompok. Isinya dari protokol dan kode, tanpa angka hasil | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Menyusun daftar baca, draf Tabel 1, dan draf daftar pustaka | Sembilan studi dipakai, satu studi dikeluarkan karena tidak bisa dibuka | Sudah diverifikasi anggota kelompok, 29-12-2026: sembilan studi, pada bagian yang dikutip |
| 29-12-2026 | Mengecek rujukan metode di sumbernya dan menyesuaikan klaim di draf | Klaim yang berbeda dari sumbernya diperbaiki. Dua rujukan diganti dan empat dikeluarkan | Sudah diverifikasi anggota kelompok, 29-12-2026: enam rujukan utama dan sembilan rujukan pendukung, pada bagian yang dikutip |
| 29-12-2026 | Menyusun kerangka dan draf lengkap tujuh bab paper, serta dokumen Word | Struktur dan tiga kontribusi disetujui kelompok. Naskah Inggrisnya nanti disunting kelompok | Sudah diverifikasi anggota kelompok, 29-12-2026: ketujuh bab versi bahasa Indonesia |
| 29-12-2026 | Menyaring hasil pencarian kelompok di Scopus (72 dokumen), Garuda, dan Google Scholar, lalu menyesuaikan gap di draf | Pencarian dijalankan kelompok. Dua rujukan ditambahkan dan klaim kebaruan dipersempit | Sudah diverifikasi anggota kelompok, 29-12-2026: dua rujukan tambahan, pada bagian yang dikutip. Saringan judul belum diperiksa |
| 29-12-2026 | Memeriksa repositori dan draf terhadap slide dosen, lalu menambah tabel hiperparameter terpilih di `scripts/evaluate.py` | Tabel disetujui kelompok. Model tidak dilatih ulang | Pengecekan otomatis: 13 tabel lama tidak berubah. Kode tambahan sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Memeriksa ejaan ketujuh bab dengan EYD V dan KBBI, serta menyeragamkan desimal | Dipakai di draf | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Memeriksa jawaban kelompok untuk pembahasan (Bab IV-E), kesimpulan (Bab V), dan gap (Bab I), lalu menyusunnya menjadi kalimat di draf | Kelompok memberi jawaban singkat. Claude mengoreksi isinya dan menyusun kalimatnya | Sudah diverifikasi anggota kelompok, 29-12-2026 |
| 29-12-2026 | Menulis README utama, `paper/README.md`, `configs/README.md`, `notebooks/README.md`, `scripts/README.md`, dan tiga dokumen di `data/` dalam bahasa Inggris, menerjemahkan label gambar di `scripts/evaluate.py`, dan mengganti tautan ke nama repositori yang baru | Cakupannya disetujui kelompok. Kode, protokol, dan notebook tetap berbahasa Indonesia | Pengecekan otomatis: semua tabel tidak berubah. Belum diperiksa anggota kelompok |

"Belum" berarti bagian itu belum diperiksa anggota kelompok.
