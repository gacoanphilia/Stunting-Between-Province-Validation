# Judul, Penulis, dan Abstrak

> **Status:** Diperiksa. Naskah bahasa Indonesia, sebelum diterjemahkan ke bahasa Inggris.

## Judul

Validasi Antarprovinsi dan Kebocoran Data dalam Evaluasi Model *Machine Learning* untuk Prediksi Prevalensi *Stunting* Kabupaten/Kota di Indonesia

## Penulis

Sharliz Mayalpen Zafirah, Athaya Salsabila Alhen, Nabila Chesaria Octavia Putri, Amelia Widiastuti, Dewa Putra Yuda, Marvelio Jonathan Wijaya

Program Studi S-1 Sains Data, Departemen Statistika, Institut Teknologi Sepuluh Nopember, Surabaya, Indonesia

## Abstrak

Cara sebuah model dinilai dapat berbeda dari cara model itu akan dipakai. Pada prediksi prevalensi *stunting*, perbedaan ini muncul ketika data dibagi secara acak padahal model ditujukan untuk provinsi tanpa data, atau ketika prediktor diukur bersama *stunting* itu sendiri. Penelitian ini menguji bagaimana validasi antarprovinsi dan kebocoran data mengubah penilaian model prediksi prevalensi *stunting* kabupaten/kota di Indonesia. Analisis utama memakai 499 kabupaten/kota dari Survei Kesehatan Indonesia 2023, dan uji ulang memakai 490 kabupaten/kota dari Survei Status Gizi Indonesia 2022. Prediktornya adalah 14 indikator sosial ekonomi, kesehatan, dan pangan. Ridge dan XGBoost dibandingkan pada validasi silang acak dan pada validasi yang menahan satu provinsi penuh, dengan ketidakpastian dari *cluster bootstrap* per provinsi. Dari validasi acak ke antarprovinsi, keunggulan XGBoost atas Ridge dalam *root mean squared error* menyusut 0,75 poin persentase pada 2023 (interval kepercayaan 95% 0,36 sampai 1,14) dan 0,81 poin pada 2022 (0,46 sampai 1,14). Di provinsi baru, analisis utama tidak memberi bukti jelas bahwa salah satu model lebih baik. Sebagian besar model masih mengungguli tebakan rata-rata di sana, tetapi koefisien determinasinya pada 2023 hanya 0,18 sampai 0,25. Penambahan *wasting* dan *underweight* menaikkan koefisien determinasi Ridge antarprovinsi pada 2023 dari 0,22 menjadi 0,65. Pada validasi acak, skor dengan indikator provinsi yang asli tidak melebihi skor tertinggi dari 20 set angka acak yang konstan di setiap provinsi. Hasil ini menunjukkan bahwa cara validasi perlu disesuaikan dengan pemakaian model, dan bahwa pemakaian prediktor antropometri perlu dilaporkan dan diberi alasan.

## Kata kunci

*stunting*, *machine learning*, validasi antarprovinsi, kebocoran data, XGBoost, *cluster bootstrap*
