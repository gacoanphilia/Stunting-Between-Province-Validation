# IV. Hasil dan Pembahasan

> **Status:** Diperiksa. Naskah bahasa Indonesia, sebelum diterjemahkan ke bahasa Inggris. Semua angka berasal dari `reports/tables/`. Kunci sitasi seperti `[Jaya 2026]` merujuk ke [06_daftar_pustaka.md](06_daftar_pustaka.md).

Hasil disajikan mulai dari perbandingan dengan tebakan rata-rata (RQ3) karena selisih antarmodel baru bermakna jika modelnya lebih baik daripada tebakan sederhana. Setelah itu dibahas perubahan antarskema (RQ1), uji plasebo yang membantu menafsirkannya (RQ4), dan pengaruh variabel bocor (RQ2). Jawaban keempat pertanyaan dirangkum di awal Bagian E.

### A. Perbandingan dengan Tebakan Rata-Rata (RQ3)

Di provinsi baru, sebagian besar model masih lebih baik daripada tebakan rata-rata, tetapi kemampuannya terbatas. Tabel VI memuat hasil semua model. Pada validasi acak 2023, model efek campuran memiliki RMSE terendah (6,14), diikuti Random Forest (6,23) dan XGBoost (6,27). Rata-rata provinsi, yang tidak memakai prediktor sama sekali, sudah mencapai R² 0,40. Jadi, sebagian besar skor pada validasi acak dapat diperoleh hanya dengan mengetahui provinsinya.

Gambaran itu berubah pada validasi antarprovinsi. Rata-rata provinsi kembali setara dengan tebakan rata-rata (R² −0,03), dan R² delapan model lainnya hanya 0,18 sampai 0,25. Meski rendah, tujuh dari delapan model tersebut masih lebih baik daripada tebakan rata-rata menurut CI *bootstrap*. Pengecualiannya XGBoost, dengan perbaikan 0,94 poin dan CI −0,01 sampai 1,95. Uji sekunder Wilcoxon dengan koreksi Holm lebih ketat dan hanya mendukung Random Forest (p = 0,024). Dengan demikian, RQ3 didukung untuk tujuh model pada 2023, tetapi buktinya bergantung pada uji yang dipakai.

Pada 2022, Ridge dan XGBoost sama-sama lebih baik daripada tebakan rata-rata di provinsi baru, baik menurut *bootstrap* maupun uji sekunder (p di bawah 0,01).

**Tabel VI.** Kinerja model pada validasi acak dan antarprovinsi

| Tahun | Model | RMSE acak ↓ | RMSE antarprovinsi ↓ | MAE acak ↓ | MAE antarprovinsi ↓ | R² acak ↑ | R² antarprovinsi ↑ | Perbaikan RMSE dari rata-rata, antarprovinsi ↑ [CI 95%] | p Wilcoxon-Holm |
|---|---|---|---|---|---|---|---|---|---|
| 2023 | Rata-rata | 8,43 | 8,59 | 6,77 | 6,89 | 0,00 | −0,04 | acuan | - |
| 2023 | Rata-rata provinsi | 6,53 | 8,57 | 5,13 | 6,86 | 0,40 | −0,03 | 0,02 [−0,06; 0,11] | - |
| 2023 | Regresi linear | 6,83 | 7,53 | 5,35 | 5,88 | 0,34 | 0,20 | 1,05 [0,05; 2,02] | 0,285 |
| 2023 | Efek campuran | **6,14** | 7,55 | 4,75 | 5,88 | 0,47 | 0,20 | 1,03 [0,22; 1,76] | 0,285 |
| 2023 | Ridge | 6,84 | 7,45 | 5,36 | 5,83 | 0,34 | 0,22 | 1,13 [0,22; 2,05] | 0,285 |
| 2023 | Lasso | 6,83 | 7,39 | 5,35 | 5,77 | 0,34 | 0,23 | 1,20 [0,43; 1,99] | 0,225 |
| 2023 | SVR | 6,78 | **7,28** | 5,24 | 5,64 | 0,35 | 0,25 | 1,31 [0,45; 2,17] | 0,219 |
| 2023 | Random Forest | 6,23 | 7,37 | 4,84 | 5,82 | 0,45 | 0,23 | 1,21 [0,52; 1,90] | 0,024 |
| 2023 | XGBoost | 6,27 | 7,64 | 4,90 | 6,07 | 0,45 | 0,18 | 0,94 [−0,01; 1,95] | 0,285 |
| 2023 | MLP | 6,63 | 7,59 | 5,16 | 5,96 | 0,38 | 0,19 | 0,99 [0,07; 1,93] | 0,285 |
| 2022 | Rata-rata | 8,36 | 8,49 | 6,57 | 6,66 | −0,01 | −0,04 | acuan | - |
| 2022 | Rata-rata provinsi | 6,62 | 8,48 | 5,23 | 6,64 | 0,37 | −0,03 | 0,01 [−0,08; 0,12] | - |
| 2022 | Ridge | 6,32 | **6,77** | 5,02 | 5,35 | 0,43 | 0,34 | 1,71 [0,75; 2,87] | <0,001 |
| 2022 | XGBoost | **5,91** | 7,17 | 4,57 | 5,65 | 0,50 | 0,26 | 1,32 [0,45; 2,25] | 0,002 |

↓ berarti nilai lebih rendah lebih baik, dan ↑ sebaliknya. Cetak tebal menandai RMSE terendah pada setiap tahun dan skema, bukan bukti bahwa model itu lebih baik daripada model lain. RMSE dan MAE dalam poin persentase. MLP adalah rata-rata lima *seed*; simpangan baku RMSE-nya 0,12 (acak) dan 0,29 (antarprovinsi). Tanda "-" berarti tidak diuji.

### B. Validasi Acak dan Antarprovinsi (RQ1)

Keunggulan XGBoost atas Ridge menyusut ketika provinsi uji tidak ada di data latih. Pada validasi acak 2023, RMSE XGBoost lebih rendah 0,56 poin daripada Ridge (CI 0,10 sampai 1,19). Pada validasi antarprovinsi, selisihnya menjadi −0,19 (CI −0,76 sampai 0,44) sehingga tidak ada bukti jelas bahwa salah satu model lebih baik. Perubahan selisihnya 0,75 poin (CI 0,36 sampai 1,14) dan seluruhnya di atas nol. Pola yang sama muncul pada 2022, dengan perubahan 0,81 poin (CI 0,46 sampai 1,14). Sebagai gambaran besarnya, perubahan itu setara dengan 10% dan 12% dari RMSE Ridge antarprovinsi pada 2023 dan 2022. RQ1 didukung pada kedua tahun (Gambar 2). Yang ditunjukkan adalah menyusutnya keunggulan XGBoost, bukan keunggulan Ridge.

Penyusutan itu terjadi karena galat XGBoost naik lebih banyak. Dari validasi acak ke antarprovinsi pada 2023, RMSE XGBoost naik 21,8%, sedangkan RMSE Ridge naik 9,1%. Pada 2022 kenaikannya 21,4% dan 7,1%. Pada 2023, kombinasi XGBoost yang paling sering terpilih berbeda antarskema: pohon berkedalaman 4 pada validasi acak dan 2 pada validasi antarprovinsi (Tabel IV). Pada 2022 kombinasi terseringnya sama pada kedua skema (11 dari 15 dan 20 dari 33 lipatan), dan keunggulannya tetap menyusut. Dengan demikian, perbedaan hasil penalaan saja tampaknya tidak cukup untuk menjelaskan pola ini meskipun hal itu tidak diuji langsung.

![Selisih RMSE Ridge dan XGBoost](../reports/figures/gambar2_rq1_selisih.png)

**Gambar 2.** Selisih RMSE Ridge dan XGBoost pada kedua skema serta perubahannya, dengan CI 95%. Nilai positif pada dua baris pertama berarti XGBoost lebih baik.

Tabel VII memeriksa apakah kesimpulan ini bergantung pada pilihan analisis. Δ positif di semua baris, dan CI-nya seluruhnya di atas nol pada sembilan dari sepuluh baris. Pada sepuluh *seed* di data 2023, Δ juga selalu positif, antara 0,68 dan 0,87. Tiga hal membatasi cara membacanya.

- *Satu hasil belum jelas.* Dengan indikator kabupaten/kota saja, Δ pada 2023 hanya 0,24 (CI −0,03 sampai 0,57). Sebaliknya, estimasi terbesar pada setiap tahun muncul ketika model hanya memakai indikator provinsi.
- *XGBoost tidak selalu jelas unggul pada validasi acak.* Selisihnya belum jelas pada 477 daerah yang sama di 2023 (0,33; CI −0,04 sampai 0,90) dan pada indikator kabupaten/kota saja di 2023 (0,02; CI −0,25 sampai 0,37) dan 2022 (−0,03; CI −0,17 sampai 0,13). Pada ketiganya, Δ positif berarti selisih bergeser ke arah Ridge, bukan hilangnya keunggulan yang sudah jelas.
- *Ridge jelas lebih baik di provinsi baru hanya pada dua analisis,* yaitu 477 daerah yang sama di 2023 (−0,57; CI −1,07 sampai −0,08) dan indikator kabupaten/kota saja di 2022 (−0,46; CI −0,88 sampai −0,12). Hasil ini tidak muncul pada analisis utama sehingga tidak dipakai untuk menyimpulkan bahwa Ridge lebih unggul.

**Tabel VII.** Perubahan selisih Ridge dan XGBoost pada analisis utama dan sensitivitas

| Analisis | Tahun | D acak | D antarprovinsi | Δ [CI 95%] |
|---|---|---|---|---|
| Utama | 2023 | 0,56 | −0,19 | 0,75 [0,36; 1,14] |
| Utama | 2022 | 0,41 | −0,40 | 0,81 [0,46; 1,14] |
| Penalaan 30 percobaan | 2023 | 0,54 | −0,17 | 0,72 [0,30; 1,18] |
| Penalaan 30 percobaan | 2022 | 0,47 | −0,27 | 0,74 [0,40; 1,10] |
| 477 daerah yang sama | 2023 | 0,33 | −0,57 | 0,90 [0,49; 1,34] |
| 477 daerah yang sama | 2022 | 0,49 | −0,26 | 0,75 [0,33; 1,18] |
| Indikator kab/kota saja | 2023 | 0,02 | −0,22 | 0,24 [−0,03; 0,57] |
| Indikator kab/kota saja | 2022 | −0,03 | −0,46 | 0,43 [0,13; 0,81] |
| Indikator provinsi saja | 2023 | 0,81 | −0,36 | 1,16 [0,60; 1,72] |
| Indikator provinsi saja | 2022 | 0,78 | −0,11 | 0,89 [0,37; 1,51] |

D = RMSE Ridge dikurangi RMSE XGBoost, dalam poin persentase. Δ = D acak dikurangi D antarprovinsi, dihitung sebelum pembulatan.

Gambar 3 memperlihatkan peralihan di antara kedua skema pada 18 provinsi yang memiliki minimal 12 kabupaten/kota. Ketika tidak ada daerah dari provinsi uji di data latih, RMSE Ridge (7,36) lebih rendah daripada XGBoost (7,61). Setelah delapan daerah dimasukkan, RMSE XGBoost turun menjadi 6,58, sedangkan Ridge hanya turun menjadi 7,05. Efek campuran memanfaatkan data itu paling baik dan mencapai 6,20. Angka ini adalah estimasi titik dan tidak dipakai untuk membuat peringkat.

![Keterlihatan provinsi](../reports/figures/gambar4_keterlihatan_provinsi.png)

**Gambar 3.** RMSE menurut jumlah kabupaten/kota dari provinsi uji yang ikut dilatih, pada 18 provinsi, data 2023. *Province mean* = rata-rata provinsi; *mixed-effects* = efek campuran.

### C. Uji Plasebo (RQ4)

Pada validasi acak, tambahan dari isi indikator provinsi belum dapat dibedakan dengan jelas dari identitas provinsi. Menambahkan indikator provinsi menaikkan R² XGBoost pada 2023 dari 0,274 menjadi 0,453 (Tabel VIII). Namun, angka acak yang konstan per provinsi menghasilkan kenaikan yang hampir sama, dengan rata-rata 0,447 dan nilai tertinggi 0,460. Pada 2022 hasilnya serupa: 0,515 dengan indikator asli dan 0,529 pada plasebo tertinggi. Menurut aturan pada Tabel V, RQ4 didukung pada kedua tahun karena indikator provinsi yang asli tidak melebihi plasebo tertinggi. Hal yang sama berlaku untuk Ridge. Namun, aturan ini longgar. Indikator asli masih mengungguli 15 dari 20 plasebo pada XGBoost 2023 dan 16 dari 20 pada 2022, sedangkan pada Ridge 19 dan 17 dari 20. Jadi, hasil ini tidak membuktikan bahwa isi indikator dan identitas provinsi sama saja.

**Tabel VIII.** R² uji plasebo pada validasi acak

| Tahun | Model | Kab/kota saja | Plasebo, rata-rata [min; maks] | Indikator asli |
|---|---|---|---|---|
| 2023 | Ridge | 0,270 | 0,325 [0,261; 0,368] | 0,354 |
| 2023 | XGBoost | 0,274 | 0,447 [0,427; 0,460] | 0,453 |
| 2022 | Ridge | 0,356 | 0,408 [0,369; 0,440] | 0,432 |
| 2022 | XGBoost | 0,339 | 0,507 [0,486; 0,529] | 0,515 |

Satu ulangan validasi acak, 20 set plasebo.

### D. Pengaruh Variabel Bocor (RQ2)

*Wasting* dan *underweight* membuat kedua model tampak jauh lebih baik, termasuk pada validasi antarprovinsi. Penambahan keduanya menurunkan RMSE kedua model pada kedua skema dan kedua tahun, dengan semua CI di atas nol (Tabel IX). Pada validasi antarprovinsi 2023, RMSE Ridge turun 2,50 poin dan XGBoost 2,14 poin sehingga R² naik dari 0,22 menjadi 0,65 dan dari 0,18 menjadi 0,57. RQ2 didukung dan terulang pada 2022.

Kenaikan ini jauh lebih besar daripada perbedaan antarmodel. Pada validasi antarprovinsi 2023, jarak RMSE antara model terbaik dan terburuk selain kedua pembanding rata-rata hanya 0,36 poin. Validasi antarprovinsi juga tidak menghilangkan pengaruh variabel bocor sehingga kedua masalah perlu diperiksa sendiri-sendiri.

**Tabel IX.** Pengaruh *wasting* dan *underweight*

| Tahun | Model | Validasi | R² tanpa | R² dengan | Penurunan RMSE [CI 95%] |
|---|---|---|---|---|---|
| 2023 | Ridge | Acak | 0,34 | 0,70 | 2,21 [1,54; 2,93] |
| 2023 | Ridge | Antarprovinsi | 0,22 | 0,65 | 2,50 [1,47; 3,53] |
| 2023 | XGBoost | Acak | 0,45 | 0,69 | 1,59 [1,08; 2,10] |
| 2023 | XGBoost | Antarprovinsi | 0,18 | 0,57 | 2,14 [1,30; 2,92] |
| 2022 | Ridge | Acak | 0,43 | 0,76 | 2,20 [1,75; 2,71] |
| 2022 | Ridge | Antarprovinsi | 0,34 | 0,65 | 1,84 [0,82; 2,80] |
| 2022 | XGBoost | Acak | 0,50 | 0,76 | 1,86 [1,47; 2,31] |
| 2022 | XGBoost | Antarprovinsi | 0,26 | 0,67 | 2,38 [1,58; 3,23] |

### E. Pembahasan

Tabel X merangkum jawaban keempat pertanyaan penelitian beserta batasnya.

**Tabel X.** Ringkasan jawaban pertanyaan penelitian

| RQ | Jawaban | Bukti utama | Batas |
|---|---|---|---|
| RQ1 | Ya. Keunggulan XGBoost atas Ridge menyusut di provinsi baru | Δ 0,75 [0,36; 1,14] pada 2023 dan 0,81 [0,46; 1,14] pada 2022 (Tabel VII) | Dengan indikator kab/kota saja, Δ 2023 belum jelas. Pada analisis utama, Ridge tidak terbukti lebih unggul |
| RQ2 | Skor naik besar, juga pada validasi antarprovinsi | RMSE antarprovinsi 2023 turun 2,50 [1,47; 3,53] pada Ridge dan 2,14 [1,30; 2,92] pada XGBoost (Tabel IX) | Kenaikan ini tidak menunjukkan kemampuan memprediksi daerah tanpa survei |
| RQ3 | Sebagian besar model lebih baik daripada tebakan rata-rata, tetapi kemampuannya terbatas | Tujuh dari delapan model pada 2023, dengan R² antarprovinsi 0,18 sampai 0,25 untuk kedelapannya (Tabel VI) | XGBoost 2023 belum jelas lebih baik. Uji sekunder 2023 hanya mendukung Random Forest |
| RQ4 | Belum jelas. Tambahan dari isi indikator provinsi belum dapat dibedakan dari identitas provinsi | R² XGBoost 2023: 0,453 dengan indikator asli, 0,460 pada plasebo tertinggi (Tabel VIII) | Indikator asli masih mengungguli 15 dan 16 dari 20 plasebo pada XGBoost (2023 dan 2022) |

*Skor acak dan antarprovinsi menjawab pertanyaan yang berbeda.* Arah hasil RQ1 sejalan dengan Caraka dkk., yang menemukan keunggulan *boosting* atas Ridge hilang antarprovinsi untuk 34 indikator lain di Indonesia [Caraka 2026], dan dengan temuan di ekologi bahwa model fleksibel dapat unggul pada validasi acak, tetapi lebih sulit ditransfer [Wenger 2012]. Penelitian ini menambahkan ukuran ketidakpastian atas perubahan tersebut untuk *stunting*. Hasil Montilla dkk. berlawanan karena *boosting* lebih tahan daripada Ridge pada blok spasial [Montilla 2025]. Perbedaan ini mungkin terjadi karena sembilan dari 14 prediktor kami berada di tingkat provinsi. Dugaan ini belum diuji pada data mereka.

*Identitas provinsi menjelaskan sebagian pola.* Tiga hasil mengarah ke penjelasan yang sama: rata-rata provinsi memperoleh skor tinggi pada validasi acak, plasebo memberi skor XGBoost yang hampir sama dengan indikator asli, dan perubahan selisih terbesar muncul dengan indikator provinsi saja. Sembilan dari 14 prediktor kami bernilai sama untuk semua kabupaten/kota dalam satu provinsi. Pada validasi acak, model pohon mungkin memakai nilai itu untuk mengenali provinsi, lalu kehilangan informasi tersebut di provinsi baru. Hal ini sesuai dengan peringatan bahwa skor tinggi tidak membuktikan prediktornya bermakna [Behrens 2020]. Namun, penjelasan ini tidak lengkap karena pada 2022 selisihnya juga bergeser ke arah Ridge dengan indikator kabupaten/kota saja. Perbedaan ukuran data latih dan ekstrapolasi juga dapat berperan.

*Variabel antropometri mengubah arti skor.* R² 0,65 tidak dapat dibaca sebagai kemampuan memprediksi daerah tanpa survei karena *wasting* dan *underweight* baru diketahui setelah balita diukur, yaitu ketika *stunting* juga sudah dapat dihitung. Arahnya sejalan dengan temuan pada tingkat anak, yaitu skor yang turun tajam ketika ukuran antropometri dikeluarkan [Kirana 2026], tetapi besarnya tidak dapat dibandingkan karena objek penelitiannya berbeda, yaitu anak pada penelitian mereka dan kabupaten/kota pada penelitian ini. Metriknya juga berbeda. Penelitian yang memakai keduanya [Pasaribu 2026] tetap dapat berguna untuk menggambarkan hubungan antarmasalah gizi, tetapi skornya menjawab pertanyaan lain.

*Implikasi bagi pemakai model.* Ketika sebagian daerah di suatu provinsi sudah disurvei, validasi acak dapat dipakai karena lebih mendekati pemakaian modelnya, dan model yang memakai informasi provinsi masuk akal. Jika seluruh provinsi tidak disurvei, seperti NTT pada 2022, validasi antarprovinsi lebih sesuai, dan keunggulan model yang rumit pada validasi acak tidak boleh diandalkan. Hasil ini tidak dimaksudkan untuk menggantikan estimasi area kecil yang dilakukan lembaga resmi karena yang dinilai di sini adalah cara mengevaluasi model.

### F. Keterbatasan

1. Fokus penelitian, uji plasebo, dan uji ulang 2022 dipilih setelah hasil 2023 terlihat. Data 2022 juga memuat sebagian besar daerah yang sama sehingga bukan konfirmasi independen.
2. R² antarprovinsi rendah. Model ini belum layak dipakai untuk mengisi angka daerah tanpa survei.
3. Jumlah klaster hanya 33 sampai 34 dan model tidak dilatih ulang pada setiap sampel *bootstrap* sehingga CI dapat terlalu sempit. Pada simulasi dengan 30 klaster pun, galat baku *cluster bootstrap* untuk prediktor tingkat individu masih sedikit terlalu kecil [Huang 2018].
4. Target adalah estimasi survei yang memiliki galat sampel. SKI 2023 menandai estimasi kurang presisi pada 3 daerah untuk *stunting*, 36 untuk *wasting*, dan 9 untuk *underweight* [SKI 2023]. Semuanya tetap dipakai.
5. Pada 2022, 4 sampai 6 nilai target mungkin bukan hasil survei langsung, dan 13 dari 15 daerah tanpa data 2023 berada di Papua.
6. Kesimpulan RQ1 hanya berlaku untuk Ridge dan XGBoost, dan provinsi yang bertetangga dengan provinsi uji tetap ada di data latih.
7. Analisis ini tidak menguji hubungan sebab-akibat.
