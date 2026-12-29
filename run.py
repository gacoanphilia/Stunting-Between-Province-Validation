"""One command for all tables and figures of the paper.

    python run.py                       all stages, then the tables and figures
    python run.py --cepat               quick check of the code only, saved in data/processed/cepat/
    python run.py --tahap utama bocor   train selected stages only
    python run.py --hanya-tabel         create the tables and figures again from the saved predictions

Program messages are in Indonesian. They are explained in scripts/README.md.
"""
import argparse
import json
import os
import platform
from datetime import datetime, timedelta, timezone
from importlib.metadata import version

# One thread per process: the folds already run in parallel, and the numbers are easier to reproduce.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

try:
    from scripts import periksa
except ImportError:
    raise SystemExit("\nBERHENTI: folder scripts/ tidak ada atau tidak lengkap.\n\nClone seluruh repo, jangan mengunduh file satu per satu:\n"
                     "  git clone https://github.com/gacoanphilia/Stunting-Between-Province-Validation.git\n  cd Stunting-Between-Province-Validation\n  python run.py")
if __name__ == "__main__":
    periksa.repo_dan_library()

from scripts import evaluate, preprocess, train  # noqa: E402

LIBRARY = ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "torch", "matplotlib", "joblib"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", help="location of the combined CSV (default: data/raw/ or /kaggle/input)")
    p.add_argument("--tahap", nargs="+", choices=train.TAHAP, help="train only these stages, without creating tables")
    p.add_argument("--hanya-tabel", action="store_true")
    p.add_argument("--cepat", action="store_true")
    p.add_argument("--izinkan-data-lain", action="store_true", help="only together with --cepat, to test the code")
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

    lokasi = a.data if a.izinkan_data_lain else periksa.dataset(a.data)
    data, info = preprocess.muat(cfg, lokasi, izinkan_beda=a.izinkan_data_lain)
    print(f"Data: {info['file']} | MD5 {info['md5']} | 2023: {len(data[2023].y)} daerah | 2022: {len(data[2022].y)} daerah")
    hasil.mkdir(parents=True, exist_ok=True)
    pelatih = train.Pelatih(cfg, data, info, oof)
    if not a.hanya_tabel:
        train.jalankan_tahap(pelatih, a.tahap or train.TAHAP)
        lingkungan = {"waktu_wib": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "python": platform.python_version(),
                      "library": {k: version(k) for k in LIBRARY}, "mode_cepat": a.cepat, **info}
        (hasil / "lingkungan.json").write_text(json.dumps(lingkungan, indent=2))
    if not a.tahap:
        try:
            ringkasan = evaluate.jalankan(cfg, pelatih, hasil, info, a.cepat)
        except LookupError as e:
            if type(e) is not LookupError:  # KeyError and IndexError are bugs, not missing results
                raise
            periksa.berhenti("Hasil latih belum lengkap.", str(e), "Jalankan semua tahap: python run.py")
        print("\n" + ringkasan)


if __name__ == "__main__":
    main()
