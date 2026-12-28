"""Builds the final dataset from the source data and checks where each value comes from.

Start here. Without a command it shows which data are present, which are missing, and where to get them:

    python -m scripts.collect_data

Build the final dataset (run.py also does this automatically when the dataset is missing):
    python -m scripts.collect_data build

Check against the original sources, optional:
    python -m scripts.collect_data download    fetch the 5 district predictors again from the BPS WebAPI (needs a free key)
    python -m scripts.collect_data extract     read the BPS CSVs and the IKPS, SSGI and SKI texts in data/raw/
    python -m scripts.collect_data compare     compare the extracted values with the final dataset
    python -m scripts.collect_data manifest    record the size and MD5 of every raw file

All data and links are listed in data/sources.toml and explained in data/DATA_SOURCES.md.
Dataset column names stay in Indonesian because the dataset file is locked by its MD5.
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so that "python scripts/collect_data.py" also works
from scripts import checks  # noqa: E402

checks.repo_and_libraries(("numpy", "pandas"))
import pandas as pd  # noqa: E402

from scripts.preprocess import ROOT, md5_file  # noqa: E402

RAW, EXTRACTED, TABLES = ROOT / "data" / "raw", ROOT / "data" / "processed" / "extracted", ROOT / "data" / "tables"
BPS_COLUMNS = {b["column"]: b for b in checks.read_sources()["bps"]}
API_KEY_URL = "https://webapi.bps.go.id/developer/"
IKPS = {
    "Imunisasi": "prov_imunisasi_dasar_lengkap",
    "Penolong persalinan oleh tenaga kesehatan di fasilitas kesehatan": "prov_persalinan_nakes_faskes",
    "KB modern": "prov_kb_modern", "ASI eksklusif": "prov_asi_eksklusif", "MP ASI": "prov_mp_asi",
    "Ketidakcukupan konsumsi pangan": "prov_ketidakcukupan_pangan_pou", "PAUD": "prov_apk_paud",
    "Kepemilikan JKN/Jamkesda": "prov_kepemilikan_jkn", "Penerima KPS/KKS atau bantuan pangan": "prov_penerima_bansos_pangan",
}
WASTING, UNDERWEIGHT = "wasting_pct_DO_NOT_USE_AS_X", "underweight_pct_DO_NOT_USE_AS_X"
FINAL_COLUMNS = ["tahun", "sumber_y", "province", "province_bps34", "district_bps", "stunting_pct", "stunting_ci_lo", "stunting_ci_hi", "flag",
               "y_prediksi", "n_weighted", "n_balita", "sanitasi_layak", "penduduk_miskin", "rata_lama_sekolah", "air_minum_layak",
               "pengeluaran_per_kapita", *sorted(IKPS.values()), "ketidakcukupan_pangan_pou_kabkota", WASTING, UNDERWEIGHT, "jumlah_tahun_ada_y"]


def letters(s):
    return re.sub(r"[^a-z]", "", s.lower())


def to_number(s):
    return float(s.replace(",", "."))


# ---------------------------------------------------------------- district names
def bps_key(name):
    """Match the BPS spelling to the final dataset."""
    spelling = {"Kep. Seribu": "Kepulauan Seribu", "Kotabaru": "Kota Baru", "Kota Makasar": "Kota Makassar"}
    name = name.strip()
    return spelling.get(name, name).split(" / ")[0].lower()


BOOK_ALIASES = {  # old names or spellings in the Ministry of Health books -> final dataset spelling, letters only
    "toba": "tobasamosir", "pasangkayu": "mamujuutara", "kepulauantanimbar": "malukutenggarabarat", "kepulauankei": "malukutenggara",
    "kotapadangsidampuan": "kotapadangsidimpuan", "kotamobagu": "kotakotamobagu", "bolangmongondow": "bolaangmongondow",
    "bolangmongondowutara": "bolaangmongondowutara", "bolaangmangondowutara": "bolaangmongondowutara", "sangihetalaud": "kepulauansangihe",
    "kepulauansiautagolandangbiaro": "siautagulandangbiaro", "mahakamhulu": "mahakamulu", "selayar": "kepulauanselayar",
    "ternate": "kotaternate", "tidorekepulauan": "kotatidorekepulauan", "mamberanotengah": "mamberamotengah",
    "pangkajenekepulauan": "pangkajenedankepulauan",
}


def book_key(name):
    s = re.sub(r"^kab\.?\s+", "", name.strip().lower())
    s = letters(re.sub(r"=.*", "", s).replace("kep. ", "kepulauan "))
    return BOOK_ALIASES.get(s, s)


# ---------------------------------------------------------------- status
def status():
    """What is present, what is missing, where to put it, and the link."""
    p, d = checks.find_dataset(), checks.read_sources()["dataset"]
    print("\n1. FINAL DATASET (used by run.py and the notebooks, built by code)\n")
    if p and md5_file(p) == d["md5"]:
        print(f"   [FOUND]   {checks.shown(p)}")
    elif p:
        print(f"   [DIFFERS] {checks.shown(p)}\n             The content is not the version locked in the protocol. Rebuild it: python -m scripts.collect_data build")
    else:
        print(f"   [MISSING] {d['file']}\n             Build it now: python -m scripts.collect_data build")
    print("\n2. SOURCE DATA")
    print("   The BPS tables are part of the repository. The text files (.txt) are only for re-checking the sources, optional.")
    print("   All locations below are inside data/raw/\n")
    listing, group = checks.list_raw(), {}
    for name, location, found, md5, link in listing:
        group.setdefault(link, []).append((name, location, found, md5))
    missing = sum(found is None for _, _, found, _, _ in listing)
    for link, content in group.items():
        for name, _, found, md5 in content:
            same = "" if found is None or md5 is None or "BPS_API" in str(found) else " (same as the group's file)" if md5_file(found) == md5 else " (differs from the group's file)"
            print(f"   [{'MISSING' if found is None else 'FOUND'}]".ljust(13) + name + same)
        if any(found is None for _, _, found, _ in content):
            print("             Put in   : " + "\n                        ".join(location for _, location, found, _ in content if found is None))
            print(f"             Get it at: {link}\n")
    print(f"\n   {len(listing) - missing} of {len(listing)} source files found.")
    if missing:
        print("   The text files (.txt) hold the text of the official PDFs. See data/DATA_SOURCES.md.")
    if missing < len(listing):
        print("   Next: python -m scripts.collect_data extract")


# ---------------------------------------------------------------- build
def build():
    """Final dataset = Y per year + 5 district predictors (original BPS CSVs) + 9 province predictors (IKPS). Must equal the locked file."""
    d = checks.read_sources()["dataset"]
    ikps = pd.read_csv(TABLES / "ikps.csv").assign(key=lambda t: t["province"].map(letters)).drop(columns="province")
    full = []
    for year, survey in {2022: "SSGI 2022", 2023: "SKI 2023", 2024: "SSGI 2024"}.items():
        try:
            bps = read_bps(year, api=False)
        except (FileNotFoundError, ValueError) as e:
            checks.stop(f"The BPS tables for {year} are incomplete.", str(e), "", "These files are part of the repository. Restore them: git checkout -- data/raw")
        y = pd.read_csv(TABLES / f"y_{year}.csv").drop(columns="source").assign(tahun=year, sumber_y=survey)
        y = y.assign(key=y["district_bps"].map(bps_key)).merge(bps, on="key", how="left", validate="1:1", indicator="found")
        if (y.pop("found") != "both").any():
            checks.stop(f"Some {year} district names were not found in the BPS tables.", "Restore the repository files: git checkout -- data")
        y = y.assign(key=y["province_bps34"].map(letters))
        full.append(y.merge(ikps[ikps["tahun"] == year].drop(columns="tahun"), on="key", how="left", validate="m:1"))
    g = pd.concat(full, ignore_index=True)
    g["jumlah_tahun_ada_y"] = g.groupby("district_bps")["tahun"].transform("nunique")
    g = g.reindex(columns=FINAL_COLUMNS).sort_values(["district_bps", "tahun"]).reset_index(drop=True)
    target_path = RAW / d["file"]
    target_path.parent.mkdir(parents=True, exist_ok=True)
    temp = target_path.with_suffix(".tmp")
    g.to_csv(temp, index=False, encoding="utf-8", lineterminator="\n")  # \n keeps the MD5 identical on Windows
    if md5_file(temp) != d["md5"]:
        md5 = md5_file(temp)
        temp.unlink()
        checks.stop("The rebuilt dataset is not the one locked in the protocol.", f"MD5     : {md5}", f"Expected: {d['md5']}", "",
                         "A file in data/raw/BPS_*/ or data/tables/ has changed. Restore it: git checkout -- data")
    temp.replace(target_path)
    print(f"[DONE] {target_path.relative_to(ROOT).as_posix()}: {len(g)} rows, identical to the dataset locked in the protocol (MD5 {d['md5']}).")
    return target_path


# ---------------------------------------------------------------- download (BPS WebAPI)
def download(years):
    """The key is read from the environment variable BPS_API_KEY and never printed."""
    key = os.environ.get("BPS_API_KEY", "").strip()
    if not key:
        checks.stop("The BPS WebAPI key is not set.", f"1. Register for free at {API_KEY_URL}", "2. Set the key in the same terminal:",
                         '     Windows PowerShell : $env:BPS_API_KEY = "your-key"', '     Windows CMD        : set BPS_API_KEY=your-key',
                         '     Mac or Linux       : export BPS_API_KEY="your-key"', "3. Run again: python -m scripts.collect_data download", "",
                         "Without a key, download the CSVs in a browser. Links: python -m scripts.collect_data status")
    for year in years:
        folder = RAW / f"BPS_API_{year}"
        for column, b in BPS_COLUMNS.items():
            content = call_api(b["var"], year, key, b["link"])
            try:
                rows = parse_api(content, b["var"], year)
            except (RuntimeError, KeyError, TypeError) as e:
                checks.stop(f"The BPS response for '{b['name']}' {year} cannot be read.", f"Details: {e}", "",
                                 "Download it manually in a browser:", f"  {b['link']}", f"then save the CSV in data/raw/BPS_{year}/")
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{column}.json").write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
            rows.to_csv(folder / f"{column}.csv", index=False)
            print(f"{year} {column}: {rows['value'].notna().sum()} values")
            time.sleep(1)
    print("\nDone. Next: python -m scripts.collect_data extract")


def call_api(var, year, key, link):
    url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{year - 1900}/key/{key}"
    manual = ["", "Alternative, download it in a browser:", f"  {link}", f"then save the CSV in data/raw/BPS_{year}/"]
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        reason = f"The API key was rejected. Check it at {API_KEY_URL}" if e.code in (401, 403) else "The BPS server rejected the request. Try again later."
        checks.stop(f"The BPS WebAPI answered with code {e.code}.", reason, *manual)
    except (urllib.error.URLError, TimeoutError) as e:
        checks.stop("Cannot connect to the BPS WebAPI.", f"Details: {getattr(e, 'reason', e)}",
                         "Check the internet connection. On Kaggle, turn Internet on in the notebook settings.", *manual)
    except json.JSONDecodeError:
        checks.stop("The BPS WebAPI response is not JSON.", "The BPS site may be down or may block automated requests.", *manual)


def parse_api(content, var, year):
    """datacontent key = region code + variable + derived variable + year + derived year."""
    if content.get("status") != "OK" or not content.get("datacontent"):
        raise RuntimeError(f"BPS returned no data for variable {var} year {year}: {content.get('message', content.get('data-availability'))}")
    yr = [t["val"] for t in content["tahun"] if str(t["label"]) == str(year)]
    if not yr:
        raise RuntimeError(f"Year {year} is not in the BPS response. Available: {[t['label'] for t in content['tahun']]}")
    tv, tt = content.get("turvar") or [{"val": 0}], content.get("turtahun") or [{"val": 0}]
    if len(tv) != 1 or len(tt) != 1:
        raise RuntimeError(f"Variable {var} has several derived variables. Check the JSON and choose one manually.")
    fetch = content["datacontent"].get
    return pd.DataFrame([{"name": w["label"], "value": fetch(f"{w['val']}{var}{tv[0]['val']}{yr[0]}{tt[0]['val']}")} for w in content["vervar"]])


# ---------------------------------------------------------------- extract
def read_bps(year, api=True):
    """Five district predictors. Province rows (all capitals) are dropped. WebAPI downloads, if any, are read first."""
    full = []
    for column, b in BPS_COLUMNS.items():
        exports, downloaded = checks.file_bps(b["keyword"], year), RAW / f"BPS_API_{year}" / f"{column}.csv"
        if len(exports) > 1:
            raise ValueError(f"found {len(exports)} files for '{b['keyword']}' in BPS_{year}/. Keep only one.")
        if api and downloaded.is_file():
            d = pd.read_csv(downloaded)
        elif exports:
            d = pd.read_csv(exports[0], skiprows=3, header=None, usecols=[0, 1], names=["name", "value"])
        else:
            raise FileNotFoundError(f"'{b['name']}' {year} is missing. Put it in data/raw/BPS_{year}/. Get it at: {b['link']}")
        d = d[d["name"].notna()]
        d = d[~d["name"].str.strip().str.isupper()]
        d = d.assign(value=pd.to_numeric(d["value"], errors="coerce"), key=d["name"].map(bps_key))
        g = d.groupby("key")["value"]
        if (g.count() > 1).any():
            raise ValueError(f"{year} {column}: districts with two values: {g.count()[lambda s: s > 1].index.tolist()}")
        full.append(g.first().rename(column))  # Papua districts can appear twice, once with a value and once with '-'
    return pd.concat(full, axis=1).rename_axis("key").reset_index()


def read_ikps(text):
    """The Estimasi column in Appendices 2.1-2.34 of the IKPS 2022-2023 report."""
    other_names = ["Air minum layak", "Sanitasi layak", "Mengalami kerawanan pangan"]
    components = {letters(k): v for k, v in IKPS.items()} | {letters(k): None for k in other_names}
    start = text.index("Lampiran 1.1\nCapaian IKPS Nasional")
    blocks, rows = re.split(r"\nLampiran (1\.1|2\.\d+)\n", "\n" + text[start:text.index("Lampiran 2.35\nKategori")]), []
    for label, content in zip(blocks[1::2], blocks[2::2]):
        if label == "1.1":
            continue
        prov = re.sub(r"\s+", " ", re.search(r"Capaian IKPS Provinsi (.+?)\s*\n", content).group(1)).strip()
        for year, part in re.findall(r"Tahun (2022|2023)\n(.*?)(?=Tahun 20\d\d\n|\Z)", content, flags=re.S):
            r, rest = {"province": prov, "tahun": int(year)}, ""
            for b in map(str.strip, part.splitlines()):
                if not b or b.startswith(("Indikator/Dimensi", "(1)", "a (2)")):
                    continue
                m = re.match(r"^(.*?)\s*(\d+,\d)(?:\s+(\d+,\d))?$", b)
                if not m:
                    rest = f"{rest} {b}".strip()  # indicator name that wraps onto the next line
                    continue
                k, rest = letters(f"{rest} {m.group(1)}"), ""
                if components.get(k):
                    r[components[k]] = to_number(m.group(2))
            rows.append(r)
    return pd.DataFrame(rows)


def read_ssgi2022(text):
    """District charts per province in the SSGI 2022 pocket book. Values and names are listed separately, in the same order."""
    column = {"STUNTING": "stunting_pct", "WASTING": WASTING, "UNDERWEIGHT": UNDERWEIGHT}
    rows, odd = [], []
    for page in re.split(r"\n\s*\n(?=\d{1,3}\n)", text.replace("\r", "")):
        for kind, k in column.items():
            h = re.search(r"PREVALENSI BALITA " + kind + r" \(.*?PROVINSI (.*?),\s*SSGI 2022", page, re.S)
            if not h or "KABUPATEN/KOTA" not in page[:h.end()]:
                continue
            content = re.split(r"\n\s*-\s*\n", page[h.end():])  # the '-' line is the zero of the underweight chart axis
            content = content[0] if len(content) == 1 else content[0] + "\n0.0\n" + content[1]
            i = re.search(r"[A-Za-z]", content).start()
            v = [float(x) for x in re.findall(r"\d+\.\d", re.sub(r"(\d\.\d)(?=\d+\.\d)", r"\1 ", content[:i]))]
            value = [v[0]]
            for x in v[1:]:  # bars are sorted downwards; what follows are axis values
                if x > value[-1] or x == 0.0:
                    break
                value.append(x)
            name = [x.strip() for x in re.sub(r"(?<=[a-z])(?=(Kab\.|Kota ))", "\n", content[i:]).split("\n") if x.strip()]
            name = name[:next((j for j, n in enumerate(name) if n.startswith("Angka ")), None)]  # title of the next chapter
            if len(value) != len(name):
                odd.append((kind, h.group(1).strip(), len(value), len(name)))
            rows += [{"key": book_key(n), "measure": k, "value": x} for x, n in zip(value, name)
                      if n.startswith(("Kab", "Kota"))]  # no prefix = province average bar
    if odd:
        print("  CHECK MANUALLY, number of values and names differ (kind, province, values, names):", odd)
    d = pd.DataFrame(rows)
    dup = d.duplicated(["key", "measure"], keep=False)  # includes the two bars both labelled 'Puncak Jaya'
    if dup.any():
        print("  Dropped because the name is duplicated:", sorted(d[dup]["key"].unique()))
    return d[~dup].pivot(index="key", columns="measure", values="value").reset_index()


def read_ski2023(text):
    """Stunting and its 95% CI from Tables 15.1-15.38 of SKI 2023. Wasting and underweight are not read here."""
    lines = text.split("\n")
    start = [i for i, b in enumerate(lines) if re.search(r"Tabel 15\. ?1 Prevalensi", b)]
    pattern = re.compile(r"^\s*([A-Za-z][A-Za-z .'=-]*?)\s+(\d{1,2},\d)(?:\*\*|\*)?\s+(\d{1,2}(?:,\d)?)\s*-\s*(\d{1,2}(?:,\d)?)\b")
    rows = []
    for b in lines[start[-1]:]:  # last occurrence = the table itself, not the list of tables
        m = pattern.match(b)
        if m and not m.group(1).isupper() and not m.group(1).lower().startswith("tables"):
            rows.append({"key": book_key(m.group(1)), "stunting_pct": to_number(m.group(2)), "stunting_ci_lo": to_number(m.group(3)),
                          "stunting_ci_hi": to_number(m.group(4))})
    return pd.DataFrame(rows).drop_duplicates("key")


def extract():
    """Each source is read separately: one failure does not stop the others."""
    text = {t["id"]: t for t in checks.read_sources()["text"]}
    text_readers = {"ikps": read_ikps, "ssgi_2022": read_ssgi2022, "ski_2023": read_ski2023}
    min_rows = {"ikps": 68, "ssgi_2022": 490, "ski_2023": 499}
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    ok, failed = 0, 0
    for name in ("bps_2022", "bps_2023", "bps_2024", *text_readers):
        try:
            if name.startswith("bps"):
                d = read_bps(int(name[-4:]))
            else:
                p = RAW / text[name]["file"]
                if not p.is_file():
                    raise FileNotFoundError(f"{text[name]['file']} is not in data/raw/. Source: {text[name]['link']}")
                d = text_readers[name](p.read_text(encoding="utf-8"))
        except FileNotFoundError as e:
            print(f"[SKIPPED] {name}: {e}")
            continue
        except Exception as e:
            failed += 1
            print(f"[FAILED]  {name}: the content is not in the expected format ({type(e).__name__}: {e})\n"
                  "          See data/DATA_SOURCES.md for how to create the text files. BPS tables must be the original CSVs, not re-saved in Excel.")
            continue
        d.to_csv(EXTRACTED / f"{name}.csv", index=False)
        ok += 1
        missing = f" WARNING: usually at least {min_rows[name]}. Check the PDF conversion." if len(d) < min_rows.get(name, 0) else ""
        print(f"[DONE]    {name}: {len(d)} rows.{missing}")
    if not ok:
        checks.stop("No readable source data yet.", "See what is missing and where to get it:", "  python -m scripts.collect_data status")
    print(f"\n{ok} sources read, {failed} failed. Output in data/processed/extracted/. Next: python -m scripts.collect_data compare")


# ---------------------------------------------------------------- compare
def compare(path=None):
    """How many values in the final dataset equal their source. NTT 2022 is skipped because it is not in the pocket book."""
    p = checks.dataset(path)
    full, summarise, diffs = pd.read_csv(p), [], []

    def compare_columns(source, year, final, origin, column):
        z = final.merge(origin, on="key", how="left", suffixes=("", "_source"), indicator=True)
        for k in column:
            a, b = z[k], z[f"{k}_source"]
            same = ((a - b).abs() < 1e-6) | (a.isna() & b.isna())
            summarise.append({"extracted": source, "tahun": year, "column": k, "match": int(same.sum()), "checked": len(z),
                            "not_in_source": int((z["_merge"] == "left_only").sum())})
            diffs.extend({"extracted": source, "tahun": year, "column": k, "district": n, "final_dataset": x, "in_source": y}
                        for n, x, y in zip(z.loc[~same, "district_bps"], a[~same], b[~same]))

    def final(year, key, column="district_bps"):
        d = full[full["tahun"] == year]
        return d.assign(key=d[column].map(key))

    for year in (2022, 2023, 2024):
        if (f := EXTRACTED / f"bps_{year}.csv").is_file():
            compare_columns("BPS", year, final(year, bps_key), pd.read_csv(f), list(BPS_COLUMNS))
        if year != 2024 and (f := EXTRACTED / "ikps.csv").is_file():
            d = pd.read_csv(f)
            d = d[d["tahun"] == year].drop(columns="tahun").assign(key=lambda x: x["province"].map(letters))
            a = final(year, letters, "province_bps34").drop_duplicates("key")
            compare_columns("IKPS", year, a.assign(district_bps=a["province_bps34"]), d, list(IKPS.values()))
    if (f := EXTRACTED / "ssgi_2022.csv").is_file():
        a = final(2022, book_key)
        compare_columns("SSGI", 2022, a[a["y_prediksi"] != 1], pd.read_csv(f), ["stunting_pct", WASTING, UNDERWEIGHT])
    if (f := EXTRACTED / "ski_2023.csv").is_file():
        compare_columns("SKI", 2023, final(2023, book_key), pd.read_csv(f), ["stunting_pct", "stunting_ci_lo", "stunting_ci_hi"])
    if not summarise:
        checks.stop("Nothing has been extracted yet.", "Run first: python -m scripts.collect_data extract")
    r = pd.DataFrame(summarise)
    r.to_csv(EXTRACTED / "source_check.csv", index=False)
    pd.DataFrame(diffs, columns=["extracted", "tahun", "column", "district", "final_dataset", "in_source"]).to_csv(EXTRACTED / "source_check_differences.csv", index=False)
    print(r.to_string(index=False))
    print(f"\n{len(diffs)} values differ, details in data/processed/extracted/source_check_differences.csv")


# ---------------------------------------------------------------- manifest
def write_manifest():
    """data/raw_manifest.csv. The columns access_date and downloaded_by are filled in by hand and never overwritten."""
    target_path = ROOT / "data" / "raw_manifest.csv"
    old = {}
    if target_path.is_file():
        with open(target_path, encoding="utf-8-sig", newline="") as f:
            old = {(r["file"], r["md5"]): r for r in csv.DictReader(f)}
    now_wib, rows = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d %H:%M"), []
    for p in sorted(x for x in RAW.rglob("*") if x.is_file() and not x.name.startswith(".")):
        name, md5 = p.relative_to(RAW).as_posix(), md5_file(p)
        r = old.get((name, md5), {})
        rows.append({"file": name, "size_bytes": p.stat().st_size, "md5": md5, "recorded_wib": r.get("recorded_wib") or now_wib,
                      "access_date": r.get("access_date", ""), "downloaded_by": r.get("downloaded_by", "")})
    if not rows:
        checks.stop("The folder data/raw/ is empty.", "See what is needed: python -m scripts.collect_data status")
    pd.DataFrame(rows).to_csv(target_path, index=False, encoding="utf-8-sig")
    print(f"{len(rows)} files recorded in data/raw_manifest.csv. Fill in access_date and downloaded_by by hand.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="command")
    s.add_parser("status")
    s.add_parser("build")
    s.add_parser("download").add_argument("--years", nargs="+", type=int, choices=[2022, 2023, 2024], default=[2022, 2023, 2024])
    s.add_parser("extract")
    s.add_parser("compare").add_argument("--data")
    s.add_parser("manifest")
    a = p.parse_args()
    if a.command == "download":
        download(a.years)
    elif a.command == "compare":
        compare(a.data)
    else:
        {None: status, "status": status, "build": build, "extract": extract, "manifest": write_manifest}[a.command]()


if __name__ == "__main__":
    main()
