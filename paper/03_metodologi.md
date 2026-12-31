# III. Metodologi

> **Status:** Diperiksa. Naskah bahasa Indonesia, sebelum diterjemahkan ke bahasa Inggris. Kunci sitasi seperti `[Jaya 2026]` merujuk ke [06_daftar_pustaka.md](06_daftar_pustaka.md).

Penelitian ini bersifat prediktif. Yang dinilai adalah galat pada kabupaten/kota yang tidak dipakai saat pelatihan, bukan hubungan sebab-akibat. Alur analisis dirangkum pada Gambar 1.

### A. Data dan Unit Analisis

Unit analisis adalah kabupaten/kota. Data bersifat potong lintang, dan setiap tahun dianalisis terpisah karena target berasal dari survei yang berbeda. Setiap kabupaten/kota hanya muncul satu kali pada setiap tahun. Tabel II merangkum kedua himpunan data.

Analisis utama memakai 499 kabupaten/kota dengan target dari SKI 2023 [SKI 2023]. Survei ini mengukur 314.161 balita dan dirancang mewakili tingkat nasional, provinsi, dan kabupaten/kota. Kabupaten/kota dengan tingkat respons di bawah 70% tidak diberi estimasi [FAQ SKI 2023]. Dari 514 kabupaten/kota, 15 tidak memiliki nilai target, dan 13 di antaranya berada di wilayah Papua. Oleh karena itu, hasil penelitian kurang dapat digeneralisasi ke wilayah tersebut.

Uji ulang memakai 490 kabupaten/kota dari Survei Status Gizi Indonesia (SSGI) 2022 [SSGI 2022]. NTT dikeluarkan karena tidak disurvei pada 2022 [Kemenkes NTT] dan angka provinsinya diperoleh dari perhitungan prediksi [Paparan SSGI 2022]. Kabupaten Puncak dan Puncak Jaya juga tidak disertakan karena label keduanya pada grafik sumber tidak dapat dibedakan. Selain NTT, enam kabupaten tidak didata pada SSGI 2022 karena alasan keamanan [Paparan SSGI Feb 2023], sedangkan laporan SSGI tetap memuat angkanya. Karena nama daerahnya tidak disebutkan, 4 sampai 6 dari 490 nilai target 2022 mungkin bukan hasil survei langsung. Sebanyak 477 daerah muncul pada kedua tahun sehingga uji ulang ini memeriksa kestabilan pola pada survei lain dan bukan konfirmasi yang independen.

Data 2024 tidak dianalisis karena indikator tingkat provinsi untuk tahun itu tidak kami temukan dan estimasi langsungnya hanya tersedia untuk 412 kabupaten/kota [SSGI 2024].

Provinsi dikelompokkan menurut 34 provinsi sebelum pemekaran Papua. Indikator tingkat provinsi hanya tersedia untuk pembagian tersebut sehingga provinsi hasil pemekaran mempunyai nilai yang sama dengan provinsi induknya. Jika dipakai 38 provinsi, nilai indikator milik provinsi yang ditahan masih akan muncul di data latih.

![Alur analisis](gambar/pipeline.png)

**Gambar 1.** Alur analisis. Panel data menampilkan 32 kabupaten/kota dari lima provinsi pada 2023; warna yang lebih gelap berarti nilai yang lebih tinggi, dan indikator provinsi bernilai sama untuk semua daerah di satu provinsi. Daerah yang sama melewati dua skema validasi. Pada setiap skema, satu baris adalah satu lipatan luar data 2023 dengan daerah diurutkan menurut provinsi; untuk validasi acak, yang digambar adalah ulangan pertama dari tiga ulangan. Persentase pada panah adalah bagian daerah yang dipakai sebagai data latih. Angka acak yang digambar pada RQ4 hanya ilustrasi, bukan hasil.

**Tabel II.** Ringkasan himpunan data

| Aspek | 2023 | 2022 |
|---|---|---|
| Peran | Analisis utama | Uji ulang |
| Sumber target | SKI 2023 | SSGI 2022 |
| Kabupaten/kota | 499 | 490 (tanpa NTT) |
| Provinsi | 34 | 33 |
| Prevalensi *stunting*, rata-rata (simpangan baku) | 23,0 (8,4) | 23,7 (8,4) |
| Prevalensi *stunting*, median [minimum; maksimum] | 22,6 [1,6; 50,2] | 23,4 [4,8; 54,5] |
| Prediktor | 14 | 14 |
| Sel prediktor kosong | 1 (sanitasi) | 4 (3 sanitasi, 1 air minum) |

### B. Variabel

Target adalah prevalensi *stunting* balita dalam persen. Balita disebut *stunting* jika tinggi badan menurut umurnya di bawah −2 simpangan baku dari median Standar Pertumbuhan Anak WHO [WHO]. Prediktor terdiri atas lima indikator tingkat kabupaten/kota dari Badan Pusat Statistik (BPS) [BPS Kemiskinan][BPS RLS][BPS Pengeluaran][BPS Air][BPS Sanitasi] dan sembilan indikator tingkat provinsi dari Laporan Indeks Khusus Penanganan Stunting (IKPS) [IKPS 2024], seperti pada Tabel III. Tahun prediktor sama dengan tahun target.

Nilai indikator provinsi sama untuk semua kabupaten/kota di satu provinsi sehingga setiap indikator hanya memiliki paling banyak 34 nilai berbeda. Struktur ini menjadi dasar uji plasebo pada Bagian III-E.

**Tabel III.** Prediktor

| Variabel | Definisi dan satuan |
|---|---|
| *Tingkat kabupaten/kota* |  |
| Penduduk miskin | Penduduk miskin, P0 (%) |
| Lama sekolah | Rata-rata lama sekolah (tahun) |
| Pengeluaran | Pengeluaran per kapita disesuaikan (ribu rupiah/orang/tahun) |
| Air minum layak | Rumah tangga dengan akses sumber air minum layak (%) |
| Sanitasi layak | Rumah tangga dengan akses sanitasi layak (%) |
| *Tingkat provinsi* |  |
| PAUD | Angka partisipasi kasar PAUD, usia 3—6 tahun |
| ASI eksklusif | Bayi di bawah 6 bulan yang mendapat ASI eksklusif (%) |
| Imunisasi dasar | Anak 12—23 bulan dengan imunisasi dasar lengkap (%) |
| KB modern | Perempuan 15—49 tahun, atau pasangannya, yang aktif secara seksual dan ingin menunda atau tidak menambah anak, yang memakai kontrasepsi modern (%) |
| JKN | Penduduk yang memiliki JKN/Jamkesda (%) |
| Kurang pangan | Penduduk dengan konsumsi pangan tidak cukup (%) |
| MP-ASI | Anak 6—23 bulan yang mendapat MP-ASI (%) |
| Bansos pangan | Rumah tangga penerima KPS/KKS atau bantuan pangan, 40% terbawah (%) |
| Persalinan nakes | Perempuan pernah kawin 15—49 tahun yang persalinan terakhirnya ditolong tenaga kesehatan terlatih di fasilitas kesehatan (%) |

*Wasting* dan *underweight* tidak dipakai sebagai prediktor pada model utama. Keduanya dihitung dari pengukuran antropometri dalam survei yang sama dengan target sehingga tidak akan tersedia di daerah yang belum disurvei dan dapat menjadi proksi target. Fitur yang menjadi proksi target dan tidak tersedia saat prediksi termasuk salah satu jenis kebocoran data [Kapoor 2023]. Keduanya hanya dipakai pada uji kebocoran.

### C. Desain Validasi

Dua skema validasi dibandingkan karena keduanya menjawab pertanyaan yang berbeda.

- *Validasi acak.* Kabupaten/kota dibagi acak menjadi lima lipatan dan pembagian ini diulang tiga kali. Skema ini mengukur galat untuk daerah baru di provinsi yang umumnya sudah terwakili di data latih.
- *Validasi antarprovinsi.* Semua kabupaten/kota dari satu provinsi ditahan sebagai data uji, dan model dilatih dari provinsi lainnya (*leave-one-province-out*). Prosedur diulang sampai setiap provinsi pernah ditahan. Skema ini mengukur galat untuk provinsi yang tidak memiliki data target.

Pemisahan per kelompok disarankan ketika data berstruktur spasial atau hierarkis dan tujuannya adalah prediksi pada kelompok baru [Roberts 2017]. Ketergantungan antara data latih dan data uji juga termasuk kebocoran data, kecuali jika klaimnya memang tentang sebaran dengan struktur ketergantungan yang sama [Kapoor 2023]. Jadi, validasi acak di sini tidak salah untuk daerah baru di provinsi yang sudah dikenal, tetapi tidak sesuai untuk klaim tentang provinsi baru. Sebaliknya, validasi spasial dapat terlalu pesimistis jika tujuannya adalah menilai akurasi di dalam wilayah yang sudah terwakili sampel [Wadoux 2021]. Oleh karena itu, hasil validasi antarprovinsi di sini ditafsirkan sebagai kemampuan transfer ke provinsi baru, bukan sebagai akurasi model yang sebenarnya.

Kedua skema juga berbeda dalam ukuran data latih. Pada data 2023, validasi acak melatih model dengan sekitar 80% data, sedangkan validasi antarprovinsi dengan 92% sampai 99%, bergantung pada provinsi yang ditahan. Selain itu, menahan satu provinsi dapat memaksa model melakukan ekstrapolasi [Roberts 2017]. Dengan demikian, selisih antarskema tidak seluruhnya dapat disebut kebocoran.

Penalaan hiperparameter dilakukan pada lipatan dalam yang terpisah dari data uji (*nested cross-validation*) karena memakai data yang sama untuk memilih dan menilai model menghasilkan galat yang terlalu optimistis [Varma 2006]. Lipatan dalam berjumlah lima. Pembagiannya acak pada validasi acak dan per provinsi pada validasi antarprovinsi. Imputasi median dan standardisasi prediktor juga dihitung ulang dari data latih pada setiap lipatan.

### D. Model dan Penalaan

Sepuluh model pada Tabel IV dievaluasi dengan lipatan luar yang sama. Model disusun dari tebakan paling sederhana sampai model yang fleksibel sehingga manfaat setiap tambahan kerumitan dapat dinilai. Pasangan utama adalah Ridge, yang mewakili model linear berpenalti, dan XGBoost, yang mewakili *ensemble* pohon. Pasangan ini dipakai pada analisis 2023, lalu dikunci sebelum analisis 2022 dijalankan. Kesimpulan RQ1 hanya berlaku untuk pasangan ini, bukan untuk semua model linear dan semua model pohon.

Ridge [Hoerl 1970] meminimalkan jumlah kuadrat galat dengan penalti pada besar koefisien,

```math
\min_{\beta_0,\,\boldsymbol\beta}\ \sum_{i=1}^{n}\left(y_i-\beta_0-\mathbf{x}_i^{\top}\boldsymbol\beta\right)^2+\lambda_R\lVert\boldsymbol\beta\rVert_2^2 \qquad (1)
```

dengan $y_i$ prevalensi *stunting* daerah ke-*i*, $\mathbf{x}_i$ vektor prediktor yang telah distandardisasi, dan $\lambda_R$ kekuatan penalti. XGBoost [Chen 2016] membangun prediksi sebagai jumlah $M$ pohon regresi yang ditambahkan bertahap. Dengan konfigurasi yang dipakai, fungsi tujuannya adalah

```math
\sum_{i=1}^{n}\frac{1}{2}\left(y_i-\hat{y}_i\right)^2+\frac{\lambda_X}{2}\sum_{m=1}^{M}\lVert\mathbf{w}_m\rVert_2^2 \qquad (2)
```

dengan $\mathbf{w}_m$ vektor nilai daun pada pohon ke-*m* dan $\lambda_X$ penalti daun.

Dua pembanding memakai informasi provinsi. Model efek campuran [Laird 1982] berbentuk

```math
y_{ip}=\beta_0+\mathbf{x}_{ip}^{\top}\boldsymbol\beta+u_p+\varepsilon_{ip},\quad u_p\sim N(0,\tau^2) \qquad (3)
```

dengan $u_p$ efek acak provinsi *p*. Rasio variansi diduga dengan *restricted maximum likelihood*. Rata-rata provinsi adalah model yang sama tanpa prediktor. Pada validasi antarprovinsi, efek provinsi yang ditahan tidak dapat diduga sehingga $u_p = 0$.

**Tabel IV.** Model, ruang penalaan, dan kombinasi yang paling sering terpilih pada data 2023

| Model | Hiperparameter dan rentang | Terpilih, validasi acak | Terpilih, validasi antarprovinsi |
|---|---|---|---|
| Rata-rata | Tanpa penalaan | - | - |
| Rata-rata provinsi | Tanpa penalaan | - | - |
| Regresi linear | Tanpa penalaan | - | - |
| Efek campuran [Laird 1982] | Tanpa penalaan | - | - |
| Ridge\* [Hoerl 1970] | alpha 0,01—1.000 (log) | 9,85 (10/15) | 45,7 (25/34) |
| Lasso | alpha 0,001—3 (log) | 0,020 (9/15) | 0,351 (27/34) |
| SVR | C 0,1—100 (log); epsilon {0,1; 0,5; 1; 2}; gamma 0,001—1 (log) | C 65,4; epsilon 0,5; gamma 0,0035 (12/15) | C 21,8; epsilon 0,1; gamma 0,0029 (34/34) |
| Random Forest | 300 pohon; kedalaman {tanpa batas; 3; 6; 10}; minimum daun {1; 3; 5; 10; 20}; proporsi fitur {0,33; 0,66; 1} | Kedalaman 10; minimum daun 1; proporsi fitur 0,33 (8/15) | Kedalaman 10; minimum daun 1; proporsi fitur 0,33 (9/34) |
| XGBoost\* [Chen 2016] | Jumlah pohon {100; 200; 400; 600}; kedalaman 1—4; laju belajar 0,01—0,2 (log); lambda 0,1—30 (log); subsampel baris dan kolom 0,8 | 200 pohon; kedalaman 4; laju belajar 0,017; lambda 1,99 (11/15) | 100 pohon; kedalaman 2; laju belajar 0,083; lambda 25,3 (25/34) |
| MLP | Lapisan {(16); (32, 16); (64, 32)}; peluruhan bobot 10⁻⁵ sampai 10⁻¹ (log); laju belajar 3×10⁻⁴ sampai 10⁻² (log) | (64, 32); peluruhan bobot 0,029; laju belajar 3,7×10⁻⁴ (17/75) | (64, 32); peluruhan bobot 0,076; laju belajar 3,2×10⁻⁴ (141/170) |

\* Pasangan utama. (log) = diambil acak pada skala logaritmik. Tanda "-" berarti tidak ditala. Angka dalam kurung pada dua kolom terakhir adalah berapa kali kombinasi itu terpilih dari semua lipatan luar; untuk MLP, dari semua lipatan pada lima *seed*. Kombinasi terpilih untuk 2022 dan rentang nilainya ada di repositori.

Setiap model yang ditala mendapat jumlah percobaan yang sama, yaitu delapan kombinasi dari pencarian acak [Bergstra 2012], dengan RMSE pada lipatan dalam sebagai skor. *Multilayer perceptron* (MLP) dilatih dengan Adam dan galat kuadrat, ukuran *batch* 64, dan paling banyak 400 *epoch*. Pelatihan dihentikan jika galat pada 15% data latih yang disisihkan tidak membaik selama 30 *epoch*. Karena hasil MLP bergantung pada inisialisasi, MLP dijalankan dengan lima *seed* (42 sampai 46), lalu dilaporkan sebagai rata-rata dan simpangan baku. *Seed* hanya mengubah inisialisasi dan data yang disisihkan untuk penghentian, sedangkan lipatan dan kombinasi hiperparameter yang dicoba tetap.

Karena penalaan diulang pada setiap lipatan luar, tidak ada satu nilai akhir untuk setiap model. Tabel IV melaporkan kombinasi yang paling sering terpilih. Pada beberapa model kombinasi itu tidak dominan, misalnya Random Forest pada validasi antarprovinsi (9 dari 34 lipatan). Dengan demikian, yang dibandingkan antarskema adalah seluruh prosedur, termasuk penalaannya, bukan satu model dengan hiperparameter yang sama. Pada validasi antarprovinsi 2023, jumlah pohon XGBoost yang paling sering terpilih berada di batas bawah rentang sehingga rentangnya dilebarkan pada analisis sensitivitas (Bagian III-G).

### E. Uji Kebocoran dan Uji Plasebo

*Uji kebocoran.* Ridge dan XGBoost dilatih ulang dengan 14 prediktor utama ditambah *wasting* dan *underweight*. Lipatan luar dan prosedur penalaannya sama. Penurunan RMSE menunjukkan seberapa besar kedua variabel tersebut menaikkan skor, dan tidak ditafsirkan sebagai model yang lebih baik.

*Uji plasebo.* Uji ini memeriksa apakah indikator provinsi pada validasi acak lebih berguna daripada sekadar penanda provinsi. Sembilan indikator provinsi diganti dengan sembilan angka acak dari sebaran $N(0,1)$ yang nilainya sama untuk semua daerah di satu provinsi. Penggantian diulang 20 kali. Model dengan indikator asli dan plasebo dinilai pada satu ulangan validasi acak dengan lipatan yang sama sehingga nilainya dapat sedikit berbeda dari tabel hasil utama. Gagasan ini mengikuti temuan bahwa prediktor acak dapat tampak prediktif pada data spasial [Behrens 2020]. Hasil plasebo yang setara tidak membuktikan bahwa indikator tersebut tidak penting bagi *stunting*. Hasil itu hanya berarti bahwa validasi acak tidak dapat membedakan isi indikator dari identitas provinsi.

### F. Evaluasi dan Inferensi Statistik

Metrik utama adalah *root mean squared error* (RMSE) dari prediksi luar lipatan,

```math
\mathrm{RMSE}_s=\sqrt{\frac{1}{n}\sum_{i=1}^{n}\left(y_i-\hat{y}_i^{(s)}\right)^2} \qquad (4)
```

dengan $\hat{y}_i^{(s)}$ prediksi untuk daerah ke-*i* pada skema $s$ dari model yang tidak dilatih dengan daerah tersebut. RMSE dipilih karena galat besar lebih merugikan dan satuannya sama dengan target, yaitu poin persentase. *Mean absolute error* (MAE) dan R² dihitung sebagai pendamping. Pada validasi acak, ketiga metrik dirata-ratakan dari tiga ulangan. Angka dalam makalah ini dibulatkan dari nilai asli. RMSE, MAE, selisihnya, dan R² ditulis dengan dua desimal, kecuali R² pada uji plasebo yang ditulis dengan tiga desimal karena perbedaannya dapat lebih kecil daripada 0,01.

Untuk RQ1, selisih kedua model pada setiap skema dan perubahan selisihnya didefinisikan sebagai

```math
D_s=\mathrm{RMSE}_s^{\mathrm{Ridge}}-\mathrm{RMSE}_s^{\mathrm{XGBoost}} \qquad (5)
```

```math
\Delta=D_{\mathrm{acak}}-D_{\mathrm{antarprovinsi}} \qquad (6)
```

Nilai $D_s$ positif berarti XGBoost lebih baik, dan $\Delta$ positif berarti keunggulannya menyusut di provinsi baru. Pada perhitungan ini, galat kuadrat setiap daerah dirata-ratakan lebih dahulu dari tiga ulangan validasi acak.

Interval kepercayaan (CI) 95% dihitung dengan *cluster bootstrap* [Huang 2018]. Provinsi diambil ulang dengan pengembalian sebanyak 5.000 kali, semua daerah di provinsi terpilih ikut terbawa, dan batas CI diambil dari persentil 2,5 dan 97,5. Sampel provinsi yang sama dipakai untuk semua model dan skema sehingga perbandingannya berpasangan. Unit yang diambil ulang adalah provinsi, bukan kabupaten/kota. Alasannya, daerah di satu provinsi memiliki nilai indikator provinsi yang sama dan, pada validasi antarprovinsi, diprediksi oleh model latih yang sama. Oleh karena itu, galatnya tidak dapat dianggap saling bebas, dan pengambilan ulang provinsi secara utuh mempertahankan ketergantungan tersebut. Unit pengambilan ulang ini sudah dipakai pada analisis eksplorasi, sebelum protokol dikunci.

Uji t terkoreksi untuk pembagian data berulang [Nadeau 2003] tidak dipakai sebagai uji utama. Uji tersebut mengoreksi korelasi antarhasil dari beberapa pembagian data latih dan uji dalam satu skema, sedangkan $\Delta$ membandingkan dua skema dengan struktur lipatan yang berbeda pada data berkelompok. Pendekatan *bootstrap* ini mempunyai dua batasan. Jumlah klaster hanya 33 sampai 34. Pada simulasi dengan 10 sampai 30 klaster, galat baku dari *cluster bootstrap* untuk prediktor tingkat individu lebih kecil daripada yang seharusnya, dan biasnya mengecil ketika klaster bertambah [Huang 2018]. Oleh karena itu, CI di sini juga dapat terlalu sempit. Selain itu, model tidak dilatih ulang pada setiap sampel *bootstrap* sehingga ketidakpastian dari pelatihan dan penalaan belum tercakup.

Untuk RQ3, perbaikan RMSE setiap model terhadap tebakan rata-rata diuji dengan *bootstrap* yang sama. Uji Wilcoxon pada RMSE per provinsi dengan koreksi Holm [Demšar 2006] dilaporkan sebagai uji sekunder. Aturan pembacaan pada Tabel V ditetapkan sebelum *pipeline* final dijalankan, tetapi setelah hasil eksplorasi terlihat (Bagian III-H). Suatu temuan disebut terulang jika aturan yang sama terpenuhi pada data 2022.

**Tabel V.** Aturan pembacaan hasil

| RQ | Didukung jika | Jika tidak |
|---|---|---|
| RQ1 | CI perubahan selisih (Δ) seluruhnya di atas 0 | Belum ada bukti jelas; tidak ditulis “sama” |
| RQ2 | CI penurunan RMSE antarprovinsi seluruhnya di atas 0 untuk Ridge dan XGBoost | Dilaporkan per model |
| RQ3 | CI perbaikan RMSE atas rata-rata seluruhnya di atas 0 | Model belum jelas lebih baik daripada rata-rata |
| RQ4 | R² XGBoost dengan indikator asli tidak melebihi R² tertinggi dari 20 plasebo | Indikator asli memberi tambahan di atas plasebo |

### G. Analisis Sensitivitas

Lima analisis tambahan memeriksa apakah kesimpulan bergantung pada pilihan tertentu. Hasil analisis utama tidak diganti oleh analisis ini.

- *Penalaan.* Ridge dan XGBoost ditala ulang dengan 30 percobaan pada kedua tahun, dan pilihan jumlah pohon XGBoost dilebarkan menjadi 25 sampai 600. RQ1 disebut tahan jika CI $\Delta$ tetap seluruhnya di atas 0 pada kedua tahun.
- *Seed.* Ridge dan XGBoost dijalankan dengan sepuluh *seed* pada data 2023, masing-masing dengan satu ulangan validasi acak.
- *Tingkat prediktor.* Pasangan utama dijalankan dengan indikator kabupaten/kota saja, provinsi saja, dan gabungan.
- *Daerah yang sama.* Analisis RQ1 diulang pada 477 daerah yang tersedia di kedua tahun.
- *Keterlihatan provinsi.* Pada provinsi dengan minimal 12 kabupaten/kota, sebanyak 0, 1, 2, 4, atau 8 daerah dari provinsi uji dimasukkan ke data latih, sedangkan data ujinya dibuat tetap. Prosedur ini diulang sepuluh kali dengan hiperparameter dari penalaan antarprovinsi.

### H. Keterulangan Analisis dan Transparansi

Analisis dijalankan dengan Python 3.13.18, scikit-learn 1.6.1 [Pedregosa 2011], XGBoost 3.4.1, dan PyTorch 2.11.0 di lingkungan Kaggle tanpa GPU, dengan *seed* utama 42. Lipatan dapat dibentuk ulang dari *seed* dan urutan daerah yang tersimpan di repositori. Kode, protokol bertanggal, dan versi pustaka tersedia di https://github.com/gacoanphilia/Stunting-Between-Province-Validation.

Protokol ini bukan praregistrasi. Ketika protokol dikunci, hasil eksplorasi 2023 dan 2022 sudah terlihat. Rencana awal penelitian adalah mengidentifikasi *positive deviance*. Fokus pada validasi dan kebocoran data dipilih setelah hasil 2023 terlihat, begitu pula uji plasebo dan uji ulang 2022. Aturan pembacaan untuk 2022 dikunci sebelum analisis eksplorasi 2022 dijalankan. Uji utama terhadap tebakan rata-rata diganti dari Wilcoxon menjadi *bootstrap* setelah hasil pertama terlihat sehingga keduanya dilaporkan. Penambahan *seed* MLP dan sensitivitas penalaan juga diputuskan setelah hasil awal terlihat. Oleh karena itu, kesamaan hasil *pipeline* final dengan hasil eksplorasi menunjukkan bahwa analisis dapat diulang, bukan konfirmasi yang independen. Penggunaan AI diungkap pada pernyataan di akhir makalah.
