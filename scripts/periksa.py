"""Checks before run.py and collect_data.py: repository files, libraries, and data. If something is missing,
the message says what is missing, where to put it, and where to find it. Uses only the Python standard library."""
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
MENTAH = AKAR / "data" / "raw"
REPO = "https://github.com/gacoanphilia/Stunting-Between-Province-Validation"
FILE_REPO = ["requirements.txt", "configs/config.toml", "configs/urutan_2023.txt", "configs/acuan_notebook.csv", "configs/protokol.md",
             "data/sumber.toml", "data/tabel/ikps.csv", "data/tabel/y_2022.csv", "data/tabel/y_2023.csv", "data/tabel/y_2024.csv", "scripts/preprocess.py", "scripts/validation.py", "scripts/train.py", "scripts/evaluate.py", "scripts/collect_data.py"]
LIBRARY = {"numpy": "numpy", "pandas": "pandas", "scipy": "scipy", "sklearn": "scikit-learn", "xgboost": "xgboost", "torch": "torch",
           "matplotlib": "matplotlib", "joblib": "joblib"}


def berhenti(judul, *baris):
    """Exit with a readable message, without a traceback."""
    raise SystemExit("\n".join(["", f"BERHENTI: {judul}", "", *baris, ""]))


def repo_dan_library(library=tuple(LIBRARY)):
    if sys.version_info < (3, 12):
        berhenti(f"Python {sys.version.split()[0]} terlalu lama.", "Proyek ini memakai Python 3.13.18. Yang didukung: 3.13 dan 3.12.",
                 "Unduh: https://www.python.org/downloads/")
    kurang = [f for f in FILE_REPO if not (AKAR / f).is_file()]
    if kurang:
        berhenti("File repo tidak lengkap.", "Yang kurang:", *[f"  - {f}" for f in kurang], "", "Clone ulang seluruh repo, jangan mengunduh file satu per satu:",
                 f"  git clone {REPO}.git", "  cd Stunting-Between-Province-Validation")
    kurang = [LIBRARY[m] for m in library if importlib.util.find_spec(m) is None]
    if kurang:
        berhenti("Library Python belum lengkap.", f"Yang kurang: {', '.join(kurang)}", "", "Jalankan dari folder repo:", "  python -m pip install -r requirements.txt",
                 *(["", f"Anda memakai Python {sys.version.split()[0]}. Versi library proyek ini hanya tersedia untuk Python 3.13 dan 3.12."] if sys.version_info >= (3, 14) else []))


def baca_sumber():
    import tomllib
    with open(AKAR / "data" / "sumber.toml", "rb") as f:
        return tomllib.load(f)


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def cari_dataset():
    nama = baca_sumber()["dataset"]["file"]
    calon = [MENTAH / nama, *sorted(Path("/kaggle/input").glob(f"**/{nama}"))]
    return next((p for p in calon if p.is_file()), None)


def dataset(path=None):
    """Make sure the final dataset exists and matches the version fixed in the protocol. If it does not exist, build it."""
    d = baca_sumber()["dataset"]
    p = Path(path) if path else cari_dataset()
    if path and not p.is_file():
        berhenti("File di --data tidak ditemukan.", f"Yang dicari: {path}", "", "Jalankan tanpa --data, supaya dataset disusun otomatis: python run.py")
    if p is None:
        from scripts import collect_data
        print("Dataset akhir belum ada, jadi disusun dulu dari data/raw/BPS_*/ dan data/tabel/.")
        p = collect_data.susun()
    if md5(p) != d["md5"]:
        berhenti("Isi dataset berbeda dari yang dikunci di protokol.", f"File : {p}", f"MD5  : {md5(p)}", f"Harus: {d['md5']}", "",
                 "Penyebab umum: file dibuka lalu disimpan ulang di Excel, atau ini versi lama.", "",
                 "Susun ulang dari data sumber, lalu jalankan lagi:", "  python -m scripts.collect_data susun")
    return p


def file_bps(kata, tahun):
    """CSV files exported from the BPS website whose names contain the keyword."""
    folder = MENTAH / f"BPS_{tahun}"
    return sorted(p for p in folder.glob("*.csv") if kata in re.sub(r"[^a-z]+", "_", p.name.lower())) if folder.is_dir() else []


def daftar_mentah():
    """Status of each source file: (name, expected location, existing file or None, the team's MD5, link)."""
    s, hasil = baca_sumber(), []
    for tahun in (2022, 2023, 2024):
        for b in s["bps"]:
            ada = file_bps(b["kata"], tahun)
            api = MENTAH / f"BPS_API_{tahun}" / f"{b['kolom']}.csv"
            hasil.append((f"{b['nama']} {tahun}", f"BPS_{tahun}/ (nama file memuat '{b['kata']}')",
                          ada[0] if ada else api if api.is_file() else None, b["md5"][str(tahun)], b["tautan"]))
    for t in s["teks"]:
        p = MENTAH / t["file"]
        hasil.append((t["nama"], t["file"], p if p.is_file() else None, t.get("md5"), t["tautan"]))
    return hasil
