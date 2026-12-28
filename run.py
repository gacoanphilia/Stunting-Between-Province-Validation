"""Satu perintah untuk semua tabel dan gambar paper.

    python run.py                       semua tahap, lalu tabel dan gambar
    python run.py --cepat               cek kode saja, hasilnya di data/processed/cepat/
    python run.py --tahap utama bocor   hanya melatih tahap tertentu
    python run.py --hanya-tabel         membuat ulang tabel dan gambar dari hasil latih yang tersimpan
"""
import argparse
import json
import os
import platform
from datetime import datetime, timedelta, timezone
from importlib.metadata import version

# Satu thread per proses: lipatan sudah dijalankan paralel, dan angkanya lebih mudah diulang.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

from scripts import evaluate, preprocess, train  # noqa: E402

LIBRARY = ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "torch", "matplotlib", "joblib"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", help="lokasi CSV gabungan (bawaan: data/raw/ atau /kaggle/input)")
    p.add_argument("--tahap", nargs="+", choices=train.TAHAP, help="hanya melatih tahap ini, tanpa membuat tabel")
    p.add_argument("--hanya-tabel", action="store_true")
    p.add_argument("--cepat", action="store_true")
    p.add_argument("--izinkan-data-lain", action="store_true", help="hanya bersama --cepat, untuk menguji kode")
    a = p.parse_args()
    if a.izinkan_data_lain and not a.cepat:
        p.error("--izinkan-data-lain hanya boleh dipakai bersama --cepat")

    cfg = preprocess.baca_config()
    oof, hasil = preprocess.AKAR / "data" / "processed" / "oof", preprocess.AKAR / "reports"
    if a.cepat:
        cfg["model"] |= {"percobaan": 2, "seed_mlp": [42, 43]}
        cfg["validasi"]["ulangan"] = 1
        cfg["uji"] |= {"bootstrap": 200, "plasebo": 2}
        cfg["sensitivitas"] |= {"percobaan_tuning": 3, "jumlah_seed": 2, "ulangan_tetangga": 1}
        oof = hasil = preprocess.AKAR / "data" / "processed" / "cepat"

    data, info = preprocess.muat(cfg, a.data, izinkan_beda=a.izinkan_data_lain)
    print(f"Data: {info['file']} | MD5 {info['md5']} | 2023: {len(data[2023].y)} daerah | 2022: {len(data[2022].y)} daerah")
    hasil.mkdir(parents=True, exist_ok=True)
    pelatih = train.Pelatih(cfg, data, info, oof)
    if not a.hanya_tabel:
        train.jalankan_tahap(pelatih, a.tahap or train.TAHAP)
        lingkungan = {"waktu_wib": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "python": platform.python_version(),
                      "library": {k: version(k) for k in LIBRARY}, "mode_cepat": a.cepat, **info}
        (hasil / "lingkungan.json").write_text(json.dumps(lingkungan, indent=2))
    if not a.tahap:
        print("\n" + evaluate.jalankan(cfg, pelatih, hasil, info, a.cepat))


if __name__ == "__main__":
    main()
