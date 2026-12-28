"""Checks before run.py and collect_data.py: repository files, libraries and data. If something is missing,
the message says what, where to put it, and where to get it. Uses the Python standard library only."""
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPO = "https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi"
REPO_FILES = ["requirements.txt", "configs/config.toml", "configs/row_order_2023.txt", "configs/notebook_reference.csv", "configs/protokol.md",
             "data/sources.toml", "data/tables/ikps.csv", "data/tables/y_2022.csv", "data/tables/y_2023.csv", "data/tables/y_2024.csv", "scripts/preprocess.py", "scripts/validation.py", "scripts/train.py", "scripts/evaluate.py", "scripts/collect_data.py"]
LIBRARY = {"numpy": "numpy", "pandas": "pandas", "scipy": "scipy", "sklearn": "scikit-learn", "xgboost": "xgboost", "torch": "torch",
           "matplotlib": "matplotlib", "joblib": "joblib"}


def stop(title, *rows):
    """Exit with a readable message, without a traceback."""
    raise SystemExit("\n".join(["", f"STOPPED: {title}", "", *rows, ""]))


def repo_and_libraries(library=tuple(LIBRARY)):
    if sys.version_info < (3, 11):
        stop(f"Python {sys.version.split()[0]} is too old.", "This project uses Python 3.13.18. The minimum is 3.11.",
                 "Download: https://www.python.org/downloads/")
    missing = [f for f in REPO_FILES if not (ROOT / f).is_file()]
    if missing:
        stop("Repository files are missing.", "Missing:", *[f"  - {f}" for f in missing], "", "Clone the whole repository again instead of downloading single files:",
                 f"  git clone {REPO}.git", "  cd Stunting-Validasi-Antarprovinsi")
    missing = [LIBRARY[m] for m in library if importlib.util.find_spec(m) is None]
    if missing:
        stop("Python libraries are missing.", f"Missing: {', '.join(missing)}", "", "Run from the repository folder:", "  python -m pip install -r requirements.txt")


def read_sources():
    import tomllib
    with open(ROOT / "data" / "sources.toml", "rb") as f:
        return tomllib.load(f)


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def shown(path):
    """Path relative to the project folder, so messages never show a personal folder name."""
    path = Path(path).resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name


def find_dataset():
    name = read_sources()["dataset"]["file"]
    return RAW / name if (RAW / name).is_file() else None


def dataset(path=None):
    """Make sure the final dataset exists and equals the version locked in the protocol. If it is missing, build it."""
    d = read_sources()["dataset"]
    p = Path(path) if path else find_dataset()
    if path and not p.is_file():
        stop("The file given with --data was not found.", f"Looked for: {path}", "", "Run without --data to build the dataset automatically: python run.py")
    if p is None:
        from scripts import collect_data
        print("The final dataset is missing, so it is built first from data/raw/BPS_*/ and data/tables/.")
        p = collect_data.build()
    if md5(p) != d["md5"]:
        stop("The dataset differs from the version locked in the protocol.", f"File    : {shown(p)}", f"MD5     : {md5(p)}", f"Expected: {d['md5']}", "",
                 "Common causes: the file was opened and re-saved in Excel, or it is an old version.", "",
                 "Rebuild it from the source data, then run again:", "  python -m scripts.collect_data build")
    return p


def file_bps(keyword, year):
    """CSV exported from the BPS site whose name contains the keyword."""
    folder = RAW / f"BPS_{year}"
    return sorted(p for p in folder.glob("*.csv") if keyword in re.sub(r"[^a-z]+", "_", p.name.lower())) if folder.is_dir() else []


def list_raw():
    """Status of each source file: (name, expected location, file found or None, group MD5, link)."""
    s, results = read_sources(), []
    for year in (2022, 2023, 2024):
        for b in s["bps"]:
            found = file_bps(b["keyword"], year)
            api = RAW / f"BPS_API_{year}" / f"{b['column']}.csv"
            results.append((f"{b['name']} {year}", f"BPS_{year}/ (file name contains '{b['keyword']}')",
                          found[0] if found else api if api.is_file() else None, b["md5"][str(year)], b["link"]))
    for t in s["text"]:
        p = RAW / t["file"]
        results.append((t["name"], t["file"], p if p.is_file() else None, t.get("md5"), t["link"]))
    return results
