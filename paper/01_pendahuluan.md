# I. Pendahuluan

> **Status:** Diperiksa. Naskah bahasa Indonesia, sebelum diterjemahkan ke bahasa Inggris. Kunci sitasi seperti `[Jaya 2026]` merujuk ke [06_daftar_pustaka.md](06_daftar_pustaka.md).

Prevalensi *stunting* di Indonesia sangat berbeda antardaerah. Pada Survei Kesehatan Indonesia (SKI) 2023, median prevalensi kabupaten/kota adalah 22,6%, sedangkan nilai tertingginya 50,2% [SKI 2023]. Angka setingkat kabupaten/kota dibutuhkan untuk melihat daerah yang tertinggal, tetapi tidak selalu tersedia. Pada 2023, sebanyak 15 kabupaten/kota tidak memiliki estimasi, dan pada 2022 seluruh Provinsi Nusa Tenggara Timur (NTT) tidak disurvei [Kemenkes NTT]. Dalam keadaan seperti itu, prediksi dari indikator yang sudah dipublikasikan dapat menjadi informasi pelengkap asalkan kinerjanya dinilai dengan cara yang sesuai.

*Machine learning* sudah banyak dipakai untuk *stunting* di Indonesia. Sebuah tinjauan atas 20 artikel dari Indonesia atau konteks yang sebanding menemukan bahwa *random forest*, *support vector machine*, dan jaringan saraf tiruan paling sering dipakai, dengan akurasi 72% sampai 99,92%. Tinjauan yang sama menyarankan validasi lintas wilayah untuk penelitian berikutnya [Indrisari 2025].

Dua hal dapat membuat kinerja seperti itu terlihat lebih baik daripada kegunaannya. Hal pertama adalah cara pembagian data. Kabupaten/kota dalam satu provinsi berbagi banyak kondisi sehingga pembagian acak menempatkan daerah yang mirip di data latih dan data uji. Galat dari validasi acak dapat terlalu optimistis jika model akan dipakai di luar struktur data latihnya [Roberts 2017]. Skor yang dihasilkan menjawab pertanyaan tentang daerah baru di provinsi yang sudah dikenal, bukan tentang provinsi yang belum memiliki data. Dari enam studi prediksi *stunting* Indonesia yang kami bandingkan pada Tabel I, kami tidak menemukan yang menguji model pada provinsi yang sama sekali tidak ada di data latih. Lima di antaranya memakai pembagian data latih dan uji, validasi silang lima lipatan, *leave-one-out*, atau tahun uji yang berbeda, sedangkan satu tidak melaporkan cara validasinya. Kode replikasi sebuah studi lain pada 514 kabupaten/kota sudah membentuk lipatan validasi menurut provinsi, tetapi hanya untuk *random forest* [Thamrin 2026]. Hal kedua adalah pilihan prediktor. *Wasting* dan *underweight* diukur pada balita dan survei yang sama dengan *stunting*, tetapi pernah dipakai sebagai prediktor [Pasaribu 2026]. Variabel seperti ini tidak tersedia di daerah yang belum disurvei. Fitur yang menjadi proksi target dan tidak tersedia saat prediksi termasuk kebocoran data [Kapoor 2023].

Perbandingan validasi acak dan antarprovinsi untuk indikator kabupaten/kota di Indonesia sudah dilakukan, dan hasilnya menunjukkan bahwa keunggulan *boosting* atas Ridge hilang di provinsi baru [Caraka 2026]. Namun, *stunting* tidak termasuk targetnya, dan kami tidak menemukan uji atas perubahan selisih kedua model pada tabel tersebut. Oleh karena itu, belum jelas apakah pola yang sama berlaku untuk *stunting*, seberapa besar ketidakpastiannya, dan seberapa besar pengaruh prediktor antropometri terhadap skor pada tingkat kabupaten/kota. Pada tingkat anak, skor model sudah dilaporkan turun ketika prediktor seperti itu dikeluarkan [Kirana 2026]. Penelitian ini menilai prosedur model yang sama pada daerah yang sama dengan dua cara validasi, serta dengan dan tanpa variabel bocor, sehingga perubahan skornya dapat dibandingkan langsung. Tabel I menempatkan penelitian ini di antara penelitian terdahulu yang paling dekat.

**Tabel I.** Perbandingan penelitian terdahulu dan penelitian ini

| Studi | Data dan unit | Metode | Desain validasi | Hasil utama | Posisi terhadap penelitian ini |
|---|---|---|---|---|---|
| Indrisari dkk. [Indrisari 2025] | 20 artikel *stunting*, konteks Indonesia atau yang sebanding, 2020—2024 | Tinjauan sistematis | Tidak berlaku | Akurasi 72% sampai 99,92% | Menyarankan validasi lintas wilayah, yang dijalankan di sini |
| Kurniawan dkk. [Kurniawan 2025] | SKI 2023; 514 kab/kota, 15 tanpa data | Korelasi dan regresi linear | Tidak dilaporkan (studi asosiasi) | R² 0,16 untuk keluarga berisiko | Mempelajari asosiasi, bukan galat prediksi di luar data latih |
| Jaya dkk. [Jaya 2026] | *Dashboard* Kemendagri 2022—2024; 514 kab/kota | Bayesian spasial dengan XGBoost, RF, dan Elastic Net | Latih 2022—2023, uji 2024 | RMSE 0,0637 sampai 0,0666 (skala proporsi) | Menguji tahun baru, bukan provinsi baru |
| Dewi dkk. [Dewi 2026] | Potensi Desa 2024; 119 kab/kota di Jawa | CART, RF, XGBoost | 5 lipatan; pembentukannya tidak dilaporkan | XGBoost, RMSE 5,38 | Satu cara validasi; pembanding naif tidak dilaporkan |
| Amelia dkk. [Amelia 2026] | Jawa Tengah 2023; 35 kab/kota | LASSO, lalu XGBoost, CatBoost, LightGBM | *Leave-one-out* | CatBoost, RMSE 2,82; R² 0,62 | Satu provinsi; pembanding naif tidak dilaporkan |
| Pasaribu dkk. [Pasaribu 2026] | SKI 2023 dan BPS; kab/kota di Sumatra | Logistik, pohon keputusan, RF, SVM | Tidak dilaporkan | RF, akurasi 0,90 | Memakai *wasting* dan *underweight* sebagai prediktor; pengaruhnya diukur di sini |
| Faruk dkk. [Faruk 2026] | SKI 2023; 2.940 anak, Sumatera Selatan | Logistik, *gradient boosting* | 80/20 antarklaster survei | AUROC 0,592 dan 0,581 | Memakai pembanding naif; yang ditahan klaster survei, bukan provinsi |
| Kirana dkk. [Kirana 2026] | Posyandu Bangka Belitung 2024; 92.236 catatan anak | KNN, pohon keputusan, RF | Satu pembagian acak berstrata 80/20 | RF awal, F1 0,657 dengan dan 0,076 tanpa ukuran antropometri | Mengukur pengaruh prediktor antropometri pada tingkat anak di satu provinsi |
| Caraka dkk. [Caraka 2026] | 514 kab/kota, 34 target tanpa *stunting* | Ridge, *boosting*, IDW | Acak dan antarprovinsi | R² acak: Ridge 0,376, *boosting* 0,395. Antarprovinsi: keduanya 0,295 | Rancangan paling dekat; targetnya bukan *stunting*, dan uji atas perubahan selisih tidak ditemukan |
| Montilla dkk. [Montilla 2025] | 2.946 *county* di AS, kehilangan gigi | Ridge, *gradient boosting* | Acak, blok spasial, antarnegara bagian | R² blok spasial: Ridge 0,34, *boosting* 0,53 | Topik lain; arah hasilnya berlawanan |
| **Penelitian ini** | SKI 2023, 499 kab/kota; SSGI 2022, 490 kab/kota | 10 model; pasangan utama Ridge dan XGBoost | Acak (5 lipatan, 3 ulangan) dan antarprovinsi (34 dan 33 provinsi) | Keunggulan XGBoost menyusut 0,75 poin RMSE pada 2023 dan 0,81 pada 2022 | Perubahan selisih diuji dengan CI, disertai pembanding naif, uji plasebo, dan uji variabel bocor. R² antarprovinsi rendah |

"Tidak dilaporkan" berarti tidak ada di naskah. "Tidak ditemukan" berarti tidak ada di bagian yang kami baca. Angka kinerja antarstudi tidak dapat dibandingkan langsung karena data, target, dan protokolnya berbeda.

Penelitian ini bertujuan menguji bagaimana validasi antarprovinsi dan kebocoran data mengubah penilaian model prediksi prevalensi *stunting* kabupaten/kota di Indonesia. Pertanyaan penelitiannya adalah sebagai berikut.

- **RQ1.** Apakah selisih performa Ridge dan XGBoost berubah antara validasi acak dan antarprovinsi?
- **RQ2.** Seberapa besar performa naik jika *wasting* dan *underweight* dimasukkan sebagai prediktor?
- **RQ3.** Seberapa baik indikator publik memprediksi *stunting* dibandingkan dengan tebakan rata-rata?
- **RQ4.** Pada validasi acak, apakah indikator provinsi yang asli lebih berguna daripada angka acak per provinsi?

Kontribusi penelitian ini adalah sebagai berikut.

1. Menguji perubahan selisih Ridge dan XGBoost dari validasi acak ke antarprovinsi beserta interval kepercayaannya, lalu mengulangnya pada data survei lain (Tabel VII).
2. Memisahkan isi indikator provinsi dari identitas provinsi melalui uji plasebo (Tabel VIII).
3. Mengukur kenaikan skor akibat *wasting* dan *underweight* pada kedua cara validasi (Tabel IX).

Hasilnya ditujukan bagi peneliti yang membangun model serupa dan bagi pengguna hasil prediksi. Peneliti dapat memilih cara validasi menurut pemakaian modelnya, sedangkan pengguna dapat memeriksa apakah skor suatu model diperoleh dari provinsi baru sebelum memakainya untuk daerah tanpa survei. Bagian II membahas penelitian terdahulu lebih rinci, Bagian III menjelaskan data dan metode, Bagian IV menyajikan hasil dan pembahasan, dan Bagian V menyimpulkan.
