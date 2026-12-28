# Ringkasan hasil (dibuat otomatis oleh run.py)

**Cek terhadap notebook:** 128 dari 128 angka sama (batas 0,001). Angka boleh dipakai.

Data: stunting_kabkota_gabungan_2022_2023_2024.csv, MD5 32e51e696a4fc488fc3c0685a380d6c6. Versi library ada di lingkungan.json.

Keputusan di bawah mengikuti aturan bagian 6 dan 7 `configs/protokol.md`.

| RQ | Data | Hasil |
|---|---|---|
| RQ3 | 2023 | Validasi antarprovinsi. Jelas lebih baik daripada Mean: Linear, Mixed-effects, Ridge, Lasso, SVR, Random Forest, MLP. Belum jelas lebih baik: XGBoost. |
| RQ3 | 2022 | Validasi antarprovinsi. Jelas lebih baik daripada Mean: Ridge, XGBoost. Belum jelas lebih baik: tidak ada. |
| RQ1 | 2023 | Perubahan selisih 0.75 (CI 0.36 sampai 1.14). Didukung. |
| RQ1 | 2022 | Perubahan selisih 0.81 (CI 0.46 sampai 1.14). Didukung. |
| RQ2 | 2023 | Penurunan RMSE antarprovinsi. Ridge: 2.50 (CI 1.47 sampai 3.53); XGBoost: 2.14 (CI 1.30 sampai 2.92). Didukung untuk kedua model. |
| RQ2 | 2022 | Penurunan RMSE antarprovinsi. Ridge: 1.84 (CI 0.82 sampai 2.80); XGBoost: 2.38 (CI 1.58 sampai 3.23). Didukung untuk kedua model. |
| RQ4 | 2023 | R2 XGBoost dengan X provinsi asli 0.453, plasebo tertinggi 0.460. Didukung: X provinsi asli tidak melebihi plasebo. |
| RQ4 | 2022 | R2 XGBoost dengan X provinsi asli 0.515, plasebo tertinggi 0.529. Didukung: X provinsi asli tidak melebihi plasebo. |
| Sensitivitas tuning | 2023 dan 2022 | RQ1 tahan. |
