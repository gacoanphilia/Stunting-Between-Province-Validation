"""Pemeriksaan sebelum run.py dan collect_data.py: file repo, library, dan data. Kalau ada yang kurang,
pesannya menyebut apa yang kurang, di mana menaruhnya, dan tautannya. Hanya memakai library bawaan Python."""
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
MENTAH = AKAR / "data" / "raw"
REPO = "https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi"
FILE_REPO = ["requirements.txt", "configs/config.toml", "configs/urutan_2023.txt", "configs/acuan_notebook.csv", "configs/protokol.md",
             "data/sumber.toml", "scripts/preprocess.py", "scripts/validation.py", "scripts/train.py", "scripts/evaluate.py", "scripts/collect_data.py"]
LIBRARY = {"numpy": "numpy", "pandas": "pandas", "scipy": "scipy", "sklearn": "scikit-learn", "xgboost": "xgboost", "torch": "torch",
           "matplotlib": "matplotlib", "joblib": "joblib"}


def berhenti(judul, *baris):
    """Keluar dengan pesan yang bisa dibaca, tanpa traceback."""
    raise SystemExit("\n".join(["", f"BERHENTI: {judul}", "", *baris, ""]))


def repo_dan_library(library=tuple(LIBRARY)):
    if sys.version_info < (3, 11):
        berhenti(f"Python {sys.version.split()[0]} terlalu lama.", "Proyek ini memakai Python 3.13.18. Minimal 3.11.",
                 "Unduh: https://www.python.org/downloads/")
    kurang = [f for f in FILE_REPO if not (AKAR / f).is_file()]
    if kurang:
        berhenti("File repo tidak lengkap.", "Yang kurang:", *[f"  - {f}" for f in kurang], "", "Clone ulang seluruh repo, jangan mengunduh file satu per satu:",
                 f"  git clone {REPO}.git", "  cd Stunting-Validasi-Antarprovinsi")
    kurang = [LIBRARY[m] for m in library if importlib.util.find_spec(m) is None]
    if kurang:
        berhenti("Library Python belum lengkap.", f"Yang kurang: {', '.join(kurang)}", "", "Jalankan dari folder repo:", "  python -m pip install -r requirements.txt")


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


def cara_mendapat_dataset():
    d = baca_sumber()["dataset"]
    if d["kaggle"]:
        asal = [f"Unduh dari Kaggle: {d['kaggle']}"]
    else:
        asal = ["Tautan unduhnya belum tersedia. Minta file ini lewat Issues:", f"  {REPO}/issues"]
    return [*asal, "", "Lalu lakukan salah satu:", f"  - Di komputer: simpan sebagai data/raw/{d['file']}",
            "  - Di Kaggle: Add Input, lalu pilih dataset itu", "  - Di lokasi lain: python run.py --data <lokasi file>", "",
            "Daftar semua data dan sumber resminya: python -m scripts.collect_data status"]


def dataset(path=None):
    """Memastikan dataset akhir ada dan isinya sama dengan yang dikunci di protokol."""
    d = baca_sumber()["dataset"]
    p = Path(path) if path else cari_dataset()
    if p is None or not p.is_file():
        berhenti("Dataset akhir tidak ditemukan.", f"Yang dicari: {path or d['file']}", "", *cara_mendapat_dataset())
    if md5(p) != d["md5"]:
        berhenti("Isi dataset berbeda dari yang dikunci di protokol.", f"File : {p}", f"MD5  : {md5(p)}", f"Harus: {d['md5']}", "",
                 "Penyebab umum: file dibuka lalu disimpan ulang di Excel, atau ini versi lama. Pakai file aslinya.", "", *cara_mendapat_dataset())
    return p


def file_bps(kata, tahun):
    """CSV ekspor situs BPS yang namanya memuat kata kunci."""
    folder = MENTAH / f"BPS_{tahun}"
    return sorted(p for p in folder.glob("*.csv") if kata in re.sub(r"[^a-z]+", "_", p.name.lower())) if folder.is_dir() else []


def daftar_mentah():
    """Status tiap file sumber: (nama, lokasi yang diharapkan, file yang ada atau None, md5 kelompok, tautan)."""
    s, hasil = baca_sumber(), []
    for tahun in (2022, 2023):
        for b in s["bps"]:
            ada = file_bps(b["kata"], tahun)
            api = MENTAH / f"BPS_API_{tahun}" / f"{b['kolom']}.csv"
            hasil.append((f"{b['nama']} {tahun}", f"BPS_{tahun}/ (nama file memuat '{b['kata']}')",
                          ada[0] if ada else api if api.is_file() else None, b["md5"][str(tahun)], b["tautan"]))
    for t in s["teks"]:
        p = MENTAH / t["file"]
        hasil.append((t["nama"], t["file"], p if p.is_file() else None, t.get("md5"), t["tautan"]))
    return hasil
