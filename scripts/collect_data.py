"""Build the final dataset from the source data, and check where the data come from.

Start here. Without a command, the script shows which data exist, which are missing, and their links:

    python -m scripts.collect_data

Build the final dataset (run.py also does this automatically if the dataset does not exist):
    python -m scripts.collect_data susun

Recheck the data against the original sources (optional):
    python -m scripts.collect_data unduh       download the 5 district-level predictors again from the BPS WebAPI (needs a free key)
    python -m scripts.collect_data ekstrak     read the BPS CSV files and the IKPS, SSGI, and SKI texts in data/raw/
    python -m scripts.collect_data cocokkan    compare the extracted values with the final dataset
    python -m scripts.collect_data catat       record the size and MD5 of all raw files

The data and their links are listed in data/sumber.toml and explained in data/SUMBER_DATA.md.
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
from scripts import periksa  # noqa: E402

periksa.repo_dan_library(("numpy", "pandas"))
import pandas as pd  # noqa: E402

from scripts.preprocess import AKAR, md5_file  # noqa: E402

MENTAH, HASIL, TABEL = AKAR / "data" / "raw", AKAR / "data" / "processed" / "sumber", AKAR / "data" / "tabel"
KOLOM_BPS = {b["kolom"]: b for b in periksa.baca_sumber()["bps"]}
KUNCI_API = "https://webapi.bps.go.id/developer/"
IKPS = {
    "Imunisasi": "prov_imunisasi_dasar_lengkap",
    "Penolong persalinan oleh tenaga kesehatan di fasilitas kesehatan": "prov_persalinan_nakes_faskes",
    "KB modern": "prov_kb_modern", "ASI eksklusif": "prov_asi_eksklusif", "MP ASI": "prov_mp_asi",
    "Ketidakcukupan konsumsi pangan": "prov_ketidakcukupan_pangan_pou", "PAUD": "prov_apk_paud",
    "Kepemilikan JKN/Jamkesda": "prov_kepemilikan_jkn", "Penerima KPS/KKS atau bantuan pangan": "prov_penerima_bansos_pangan",
}
WASTING, UNDERWEIGHT = "wasting_pct_DO_NOT_USE_AS_X", "underweight_pct_DO_NOT_USE_AS_X"
KOLOM_AKHIR = ["tahun", "sumber_y", "province", "province_bps34", "district_bps", "stunting_pct", "stunting_ci_lo", "stunting_ci_hi", "flag",
               "y_prediksi", "n_weighted", "n_balita", "sanitasi_layak", "penduduk_miskin", "rata_lama_sekolah", "air_minum_layak",
               "pengeluaran_per_kapita", *sorted(IKPS.values()), "ketidakcukupan_pangan_pou_kabkota", WASTING, UNDERWEIGHT, "jumlah_tahun_ada_y"]


def huruf(s):
    return re.sub(r"[^a-z]", "", s.lower())


def angka(s):
    return float(s.replace(",", "."))


# ---------------------------------------------------------------- district names
def kunci_bps(nama):
    """Match the BPS spelling to the final dataset."""
    ejaan = {"Kep. Seribu": "Kepulauan Seribu", "Kotabaru": "Kota Baru", "Kota Makasar": "Kota Makassar"}
    nama = nama.strip()
    return ejaan.get(nama, nama).split(" / ")[0].lower()


ALIAS_BUKU = {  # old names or spellings in the Ministry of Health reports -> spelling in the final dataset, letters only
    "toba": "tobasamosir", "pasangkayu": "mamujuutara", "kepulauantanimbar": "malukutenggarabarat", "kepulauankei": "malukutenggara",
    "kotapadangsidampuan": "kotapadangsidimpuan", "kotamobagu": "kotakotamobagu", "bolangmongondow": "bolaangmongondow",
    "bolangmongondowutara": "bolaangmongondowutara", "bolaangmangondowutara": "bolaangmongondowutara", "sangihetalaud": "kepulauansangihe",
    "kepulauansiautagolandangbiaro": "siautagulandangbiaro", "mahakamhulu": "mahakamulu", "selayar": "kepulauanselayar",
    "ternate": "kotaternate", "tidorekepulauan": "kotatidorekepulauan", "mamberanotengah": "mamberamotengah",
    "pangkajenekepulauan": "pangkajenedankepulauan",
}


def kunci_buku(nama):
    s = re.sub(r"^kab\.?\s+", "", nama.strip().lower())
    s = huruf(re.sub(r"=.*", "", s).replace("kep. ", "kepulauan "))
    return ALIAS_BUKU.get(s, s)


# ---------------------------------------------------------------- status
def status():
    """What exists, what is missing, where to put it, and its link."""
    p, d = periksa.cari_dataset(), periksa.baca_sumber()["dataset"]
    print("\n1. DATASET AKHIR (dipakai run.py dan notebook, disusun oleh kode)\n")
    if p and md5_file(p) == d["md5"]:
        print(f"   [ADA]    {p}")
    elif p:
        print(f"   [BEDA]   {p}\n            Isinya tidak sama dengan yang dikunci di protokol. Susun ulang: python -m scripts.collect_data susun")
    else:
        print(f"   [BELUM]  {d['file']}\n            Susun sekarang: python -m scripts.collect_data susun")
    print("\n2. DATA SUMBER")
    print("   Tabel BPS sudah ikut di repo. File teks (.txt) hanya untuk memeriksa ulang asal data, tidak wajib.")
    print("   Semua lokasi di bawah ada di dalam folder data/raw/\n")
    daftar, grup = periksa.daftar_mentah(), {}
    for nama, lokasi, ada, md5, tautan in daftar:
        grup.setdefault(tautan, []).append((nama, lokasi, ada, md5))
    kurang = sum(ada is None for _, _, ada, _, _ in daftar)
    for tautan, isi in grup.items():
        for nama, _, ada, md5 in isi:
            sama = "" if ada is None or md5 is None or "BPS_API" in str(ada) else " (sama dengan file kelompok)" if md5_file(ada) == md5 else " (isinya beda dari file kelompok)"
            print(f"   [{'KURANG' if ada is None else 'ADA'}]".ljust(12) + nama + sama)
        if any(ada is None for _, _, ada, _ in isi):
            print("            Taruh di : " + "\n                       ".join(lokasi for _, lokasi, ada, _ in isi if ada is None))
            print(f"            Unduh di : {tautan}\n")
    print(f"\n   {len(daftar) - kurang} dari {len(daftar)} data sumber sudah ada.")
    if kurang:
        print("   File teks (.txt) adalah isi PDF resmi. Cara membuatnya ada di data/SUMBER_DATA.md.")
    if kurang < len(daftar):
        print("   Berikutnya: python -m scripts.collect_data ekstrak")


# ---------------------------------------------------------------- susun (build)
def susun():
    """Final dataset = target per year + 5 district-level predictors (original BPS CSV) + 9 province-level predictors (IKPS). It must be identical to the fixed version."""
    d = periksa.baca_sumber()["dataset"]
    ikps = pd.read_csv(TABEL / "ikps.csv").assign(kunci=lambda t: t["provinsi"].map(huruf)).drop(columns="provinsi")
    semua = []
    for tahun, survei in {2022: "SSGI 2022", 2023: "SKI 2023", 2024: "SSGI 2024"}.items():
        try:
            bps = baca_bps(tahun, api=False)
        except (FileNotFoundError, ValueError) as e:
            periksa.berhenti(f"Tabel BPS {tahun} belum lengkap.", str(e), "", "File ini bagian dari repo. Pulihkan: git checkout -- data/raw")
        y = pd.read_csv(TABEL / f"y_{tahun}.csv").drop(columns="asal").assign(tahun=tahun, sumber_y=survei)
        y = y.assign(kunci=y["district_bps"].map(kunci_bps)).merge(bps, on="kunci", how="left", validate="1:1", indicator="ada")
        if (y.pop("ada") != "both").any():
            periksa.berhenti(f"Ada nama daerah {tahun} yang tidak ditemukan di tabel BPS.", "Pulihkan file repo: git checkout -- data")
        y = y.assign(kunci=y["province_bps34"].map(huruf))
        semua.append(y.merge(ikps[ikps["tahun"] == tahun].drop(columns="tahun"), on="kunci", how="left", validate="m:1"))
    g = pd.concat(semua, ignore_index=True)
    g["jumlah_tahun_ada_y"] = g.groupby("district_bps")["tahun"].transform("nunique")
    g = g.reindex(columns=KOLOM_AKHIR).sort_values(["district_bps", "tahun"]).reset_index(drop=True)
    tujuan = MENTAH / d["file"]
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    sementara = tujuan.with_suffix(".sementara")
    g.to_csv(sementara, index=False, encoding="utf-8", lineterminator="\n")  # \n keeps the MD5 the same on Windows
    if md5_file(sementara) != d["md5"]:
        md5 = md5_file(sementara)
        sementara.unlink()
        periksa.berhenti("Dataset yang disusun tidak sama dengan yang dikunci di protokol.", f"MD5  : {md5}", f"Harus: {d['md5']}", "",
                         "Ada file di data/raw/BPS_*/ atau data/tabel/ yang berubah. Pulihkan: git checkout -- data")
    sementara.replace(tujuan)
    print(f"[SELESAI] {tujuan.relative_to(AKAR).as_posix()}: {len(g)} baris, isinya sama dengan yang dikunci di protokol (MD5 {d['md5']}).")
    return tujuan


# ---------------------------------------------------------------- unduh (download, BPS WebAPI)
def unduh(tahun_dipilih):
    """The key is read from the environment variable BPS_API_KEY and is never displayed."""
    kunci = os.environ.get("BPS_API_KEY", "").strip()
    if not kunci:
        periksa.berhenti("Kunci WebAPI BPS belum diisi.", f"1. Daftar gratis di {KUNCI_API}", "2. Isi kuncinya di terminal yang sama:",
                         '     Windows PowerShell : $env:BPS_API_KEY = "kunci-anda"', '     Windows CMD        : set BPS_API_KEY=kunci-anda',
                         '     Mac atau Linux     : export BPS_API_KEY="kunci-anda"', "3. Jalankan lagi: python -m scripts.collect_data unduh", "",
                         "Tanpa kunci, unduh CSV-nya lewat browser. Tautannya: python -m scripts.collect_data status")
    for tahun in tahun_dipilih:
        folder = MENTAH / f"BPS_API_{tahun}"
        for kolom, b in KOLOM_BPS.items():
            isi = panggil_api(b["var"], tahun, kunci, b["tautan"])
            try:
                baris = urai_api(isi, b["var"], tahun)
            except (RuntimeError, KeyError, TypeError) as e:
                periksa.berhenti(f"Jawaban BPS untuk '{b['nama']}' {tahun} tidak bisa dibaca.", f"Rincian: {e}", "",
                                 "Unduh manual lewat browser:", f"  {b['tautan']}", f"lalu simpan CSV-nya di data/raw/BPS_{tahun}/")
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{kolom}.json").write_text(json.dumps(isi, ensure_ascii=False), encoding="utf-8")
            baris.to_csv(folder / f"{kolom}.csv", index=False)
            print(f"{tahun} {kolom}: {baris['nilai'].notna().sum()} nilai")
            time.sleep(1)
    print("\nSelesai. Berikutnya: python -m scripts.collect_data ekstrak")


def panggil_api(var, tahun, kunci, tautan):
    url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{tahun - 1900}/key/{kunci}"
    manual = ["", "Alternatif, unduh lewat browser:", f"  {tautan}", f"lalu simpan CSV-nya di data/raw/BPS_{tahun}/"]
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sebab = f"Kunci API ditolak. Cek kuncinya di {KUNCI_API}" if e.code in (401, 403) else "Server BPS menolak permintaan. Coba lagi nanti."
        periksa.berhenti(f"WebAPI BPS menjawab dengan kode {e.code}.", sebab, *manual)
    except (urllib.error.URLError, TimeoutError) as e:
        periksa.berhenti("Tidak bisa terhubung ke WebAPI BPS.", f"Rincian: {getattr(e, 'reason', e)}",
                         "Cek koneksi internet. Di Kaggle, nyalakan Internet di pengaturan notebook.", *manual)
    except json.JSONDecodeError:
        periksa.berhenti("Jawaban WebAPI BPS bukan JSON.", "Situs BPS mungkin sedang gangguan atau memblokir permintaan otomatis.", *manual)


def urai_api(isi, var, tahun):
    """Key of datacontent = region code + variable + derived variable + year + derived year."""
    if isi.get("status") != "OK" or not isi.get("datacontent"):
        raise RuntimeError(f"BPS tidak mengembalikan data untuk variabel {var} tahun {tahun}: {isi.get('message', isi.get('data-availability'))}")
    th = [t["val"] for t in isi["tahun"] if str(t["label"]) == str(tahun)]
    if not th:
        raise RuntimeError(f"Tahun {tahun} tidak ada di jawaban BPS. Yang ada: {[t['label'] for t in isi['tahun']]}")
    tv, tt = isi.get("turvar") or [{"val": 0}], isi.get("turtahun") or [{"val": 0}]
    if len(tv) != 1 or len(tt) != 1:
        raise RuntimeError(f"Variabel {var} punya beberapa turunan. Periksa JSON-nya dan pilih secara manual.")
    ambil = isi["datacontent"].get
    return pd.DataFrame([{"nama": w["label"], "nilai": ambil(f"{w['val']}{var}{tv[0]['val']}{th[0]}{tt[0]['val']}")} for w in isi["vervar"]])


# ---------------------------------------------------------------- ekstrak (extract)
def baca_bps(tahun, api=True):
    """Five district-level predictors. Rows with province names (all capitals) are dropped. WebAPI downloads, if any, are read first."""
    semua = []
    for kolom, b in KOLOM_BPS.items():
        ekspor, unduhan = periksa.file_bps(b["kata"], tahun), MENTAH / f"BPS_API_{tahun}" / f"{kolom}.csv"
        if len(ekspor) > 1:
            raise ValueError(f"ada {len(ekspor)} file untuk '{b['kata']}' di BPS_{tahun}/. Sisakan satu.")
        if api and unduhan.is_file():
            d = pd.read_csv(unduhan)
        elif ekspor:
            d = pd.read_csv(ekspor[0], skiprows=3, header=None, usecols=[0, 1], names=["nama", "nilai"])
        else:
            raise FileNotFoundError(f"'{b['nama']}' {tahun} belum ada. Taruh di data/raw/BPS_{tahun}/. Unduh di: {b['tautan']}")
        d = d[d["nama"].notna()]
        d = d[~d["nama"].str.strip().str.isupper()]
        d = d.assign(nilai=pd.to_numeric(d["nilai"], errors="coerce"), kunci=d["nama"].map(kunci_bps))
        g = d.groupby("kunci")["nilai"]
        if (g.count() > 1).any():
            raise ValueError(f"{tahun} {kolom}: ada daerah dengan dua nilai: {g.count()[lambda s: s > 1].index.tolist()}")
        semua.append(g.first().rename(kolom))  # districts in Papua can appear twice, once with a value and once with '-'
    return pd.concat(semua, axis=1).rename_axis("kunci").reset_index()


def baca_ikps(teks):
    """"Estimasi" column in Appendices 2.1-2.34 of the IKPS Report 2022-2023."""
    nama_lain = ["Air minum layak", "Sanitasi layak", "Mengalami kerawanan pangan"]
    komponen = {huruf(k): v for k, v in IKPS.items()} | {huruf(k): None for k in nama_lain}
    awal = teks.index("Lampiran 1.1\nCapaian IKPS Nasional")
    blok, baris = re.split(r"\nLampiran (1\.1|2\.\d+)\n", "\n" + teks[awal:teks.index("Lampiran 2.35\nKategori")]), []
    for label, isi in zip(blok[1::2], blok[2::2]):
        if label == "1.1":
            continue
        prov = re.sub(r"\s+", " ", re.search(r"Capaian IKPS Provinsi (.+?)\s*\n", isi).group(1)).strip()
        for tahun, bagian in re.findall(r"Tahun (2022|2023)\n(.*?)(?=Tahun 20\d\d\n|\Z)", isi, flags=re.S):
            r, sisa = {"provinsi": prov, "tahun": int(tahun)}, ""
            for b in map(str.strip, bagian.splitlines()):
                if not b or b.startswith(("Indikator/Dimensi", "(1)", "a (2)")):
                    continue
                m = re.match(r"^(.*?)\s*(\d+,\d)(?:\s+(\d+,\d))?$", b)
                if not m:
                    sisa = f"{sisa} {b}".strip()  # indicator names that continue on the next line
                    continue
                k, sisa = huruf(f"{sisa} {m.group(1)}"), ""
                if komponen.get(k):
                    r[komponen[k]] = angka(m.group(2))
            baris.append(r)
    return pd.DataFrame(baris)


def baca_ssgi2022(teks):
    """District charts by province in Buku Saku SSGI 2022. The numbers and names are separate but in the same order."""
    kolom = {"STUNTING": "stunting_pct", "WASTING": WASTING, "UNDERWEIGHT": UNDERWEIGHT}
    baris, janggal = [], []
    for hal in re.split(r"\n\s*\n(?=\d{1,3}\n)", teks.replace("\r", "")):
        for jenis, k in kolom.items():
            h = re.search(r"PREVALENSI BALITA " + jenis + r" \(.*?PROVINSI (.*?),\s*SSGI 2022", hal, re.S)
            if not h or "KABUPATEN/KOTA" not in hal[:h.end()]:
                continue
            isi = re.split(r"\n\s*-\s*\n", hal[h.end():])  # a '-' line is the 0 on the axis of the underweight chart
            isi = isi[0] if len(isi) == 1 else isi[0] + "\n0.0\n" + isi[1]
            i = re.search(r"[A-Za-z]", isi).start()
            v = [float(x) for x in re.findall(r"\d+\.\d", re.sub(r"(\d\.\d)(?=\d+\.\d)", r"\1 ", isi[:i]))]
            nilai = [v[0]]
            for x in v[1:]:  # the bars are in descending order; the numbers after them belong to the axis
                if x > nilai[-1] or x == 0.0:
                    break
                nilai.append(x)
            nama = [x.strip() for x in re.sub(r"(?<=[a-z])(?=(Kab\.|Kota ))", "\n", isi[i:]).split("\n") if x.strip()]
            nama = nama[:next((j for j, n in enumerate(nama) if n.startswith("Angka ")), None)]  # title of the next chapter
            if len(nilai) != len(nama):
                janggal.append((jenis, h.group(1).strip(), len(nilai), len(nama)))
            baris += [{"kunci": kunci_buku(n), "ukuran": k, "nilai": x} for x, n in zip(nilai, nama)
                      if n.startswith(("Kab", "Kota"))]  # no prefix = bar of the province average
    if janggal:
        print("  PERIKSA MANUAL, jumlah angka dan nama berbeda (jenis, provinsi, angka, nama):", janggal)
    d = pd.DataFrame(baris)
    ganda = d.duplicated(["kunci", "ukuran"], keep=False)  # includes the two bars labeled 'Puncak Jaya'
    if ganda.any():
        print("  Dibuang karena namanya ganda:", sorted(d[ganda]["kunci"].unique()))
    return d[~ganda].pivot(index="kunci", columns="ukuran", values="nilai").reset_index()


def baca_ski2023(teks):
    """Stunting with 95% CI, wasting, underweight, and weighted N from Tables 15.1-15.38 of SKI 2023."""
    lines = teks.split("\n")
    awal = [i for i, b in enumerate(lines) if re.search(r"Tabel 15\. ?1 Prevalensi", b)]
    persen = r"(\d{1,2}(?:,\d)?)\**\s+(\d{1,2}(?:,\d)?)\s*-\s*(\d{1,3}(?:,\d)?)\**\s+"  # number, then CI. Asterisks = RSE > 25%
    pola = re.compile(r"^\s*([A-Za-z][A-Za-z .'=-]*?)\s+" + persen * 4 + r"([\d.]+)\**\s*$")
    baris = []
    for b in lines[awal[-1]:]:  # the last occurrence is the table itself, not the list of tables at the front of the report
        m = pola.match(b)
        if m and not m.group(1).isupper():
            baris.append({"kunci": kunci_buku(m.group(1)), "stunting_pct": angka(m.group(2)), "stunting_ci_lo": angka(m.group(3)),
                          "stunting_ci_hi": angka(m.group(4)), WASTING: angka(m.group(5)), UNDERWEIGHT: angka(m.group(8)),
                          "n_weighted": int(m.group(14).replace(".", ""))})
    return pd.DataFrame(baris).drop_duplicates("kunci")


def ekstrak():
    """Each source is read separately: a failure in one does not stop the others."""
    teks = {t["id"]: t for t in periksa.baca_sumber()["teks"]}
    baca_teks = {"ikps": baca_ikps, "ssgi_2022": baca_ssgi2022, "ski_2023": baca_ski2023}
    minimal = {"ikps": 68, "ssgi_2022": 490, "ski_2023": 499}
    HASIL.mkdir(parents=True, exist_ok=True)
    ok, gagal = 0, 0
    for nama in ("bps_2022", "bps_2023", "bps_2024", *baca_teks):
        try:
            if nama.startswith("bps"):
                d = baca_bps(int(nama[-4:]))
            else:
                p = MENTAH / teks[nama]["file"]
                if not p.is_file():
                    raise FileNotFoundError(f"{teks[nama]['file']} belum ada di data/raw/. Sumber: {teks[nama]['tautan']}")
                d = baca_teks[nama](p.read_text(encoding="utf-8"))
        except FileNotFoundError as e:
            print(f"[DILEWATI] {nama}: {e}")
            continue
        except Exception as e:
            gagal += 1
            print(f"[GAGAL]    {nama}: isi file tidak sesuai format yang dikenali ({type(e).__name__}: {e})\n"
                  "           Cara membuat file teks ada di data/SUMBER_DATA.md. Tabel BPS harus CSV asli dari situs, bukan hasil simpan ulang Excel.")
            continue
        d.to_csv(HASIL / f"{nama}.csv", index=False)
        ok += 1
        kurang = f" PERINGATAN: biasanya minimal {minimal[nama]}. Cek hasil konversi PDF." if len(d) < minimal.get(nama, 0) else ""
        print(f"[SELESAI]  {nama}: {len(d)} baris.{kurang}")
    if not ok:
        periksa.berhenti("Belum ada data sumber yang bisa dibaca.", "Lihat daftar yang kurang dan tautannya:", "  python -m scripts.collect_data status")
    print(f"\n{ok} sumber terbaca, {gagal} gagal. Hasilnya di data/processed/sumber/. Berikutnya: python -m scripts.collect_data cocokkan")


# ---------------------------------------------------------------- cocokkan (compare)
def cocokkan(path=None):
    """How many values in the final dataset match their source. NTT 2022 is skipped because it is not in Buku Saku."""
    p = periksa.dataset(path)
    semua, ringkas, beda = pd.read_csv(p), [], []

    def bandingkan(sumber, tahun, akhir, asal, kolom):
        z = akhir.merge(asal, on="kunci", how="left", suffixes=("", "_sumber"), indicator=True)
        for k in kolom:
            a, b = z[k], z[f"{k}_sumber"]
            sama = ((a - b).abs() < 1e-6) | (a.isna() & b.isna())
            ringkas.append({"sumber": sumber, "tahun": tahun, "kolom": k, "sama": int(sama.sum()), "diperiksa": len(z),
                            "tidak_ada_di_sumber": int((z["_merge"] == "left_only").sum())})
            beda.extend({"sumber": sumber, "tahun": tahun, "kolom": k, "daerah": n, "dataset_akhir": x, "di_sumber": y}
                        for n, x, y in zip(z.loc[~sama, "district_bps"], a[~sama], b[~sama]))

    def akhir(tahun, kunci, kolom="district_bps"):
        d = semua[semua["tahun"] == tahun]
        return d.assign(kunci=d[kolom].map(kunci))

    for tahun in (2022, 2023, 2024):
        if (f := HASIL / f"bps_{tahun}.csv").is_file():
            bandingkan("BPS", tahun, akhir(tahun, kunci_bps), pd.read_csv(f), list(KOLOM_BPS))
        if tahun != 2024 and (f := HASIL / "ikps.csv").is_file():
            d = pd.read_csv(f)
            d = d[d["tahun"] == tahun].drop(columns="tahun").assign(kunci=lambda x: x["provinsi"].map(huruf))
            a = akhir(tahun, huruf, "province_bps34").drop_duplicates("kunci")
            bandingkan("IKPS", tahun, a.assign(district_bps=a["province_bps34"]), d, list(IKPS.values()))
    if (f := HASIL / "ssgi_2022.csv").is_file():
        a = akhir(2022, kunci_buku)
        bandingkan("SSGI", 2022, a[a["y_prediksi"] != 1], pd.read_csv(f), ["stunting_pct", WASTING, UNDERWEIGHT])
    if (f := HASIL / "ski_2023.csv").is_file():
        bandingkan("SKI", 2023, akhir(2023, kunci_buku), pd.read_csv(f), ["stunting_pct", "stunting_ci_lo", "stunting_ci_hi", WASTING, UNDERWEIGHT, "n_weighted"])
    if not ringkas:
        periksa.berhenti("Belum ada hasil ekstrak.", "Jalankan dulu: python -m scripts.collect_data ekstrak")
    r = pd.DataFrame(ringkas)
    r.to_csv(HASIL / "cek_sumber.csv", index=False)
    pd.DataFrame(beda, columns=["sumber", "tahun", "kolom", "daerah", "dataset_akhir", "di_sumber"]).to_csv(HASIL / "cek_sumber_beda.csv", index=False)
    print(r.to_string(index=False))
    print(f"\n{len(beda)} nilai berbeda, rinciannya di data/processed/sumber/cek_sumber_beda.csv")


# ---------------------------------------------------------------- catat (record)
def catat():
    """data/manifest_mentah.csv. The columns tanggal_unduh and pengunduh are filled in by hand and are not overwritten."""
    tujuan = AKAR / "data" / "manifest_mentah.csv"
    lama = {}
    if tujuan.is_file():
        with open(tujuan, encoding="utf-8-sig", newline="") as f:
            lama = {(r["file"], r["md5"]): r for r in csv.DictReader(f)}
    kini, baris = datetime.now(timezone(timedelta(hours=7))).strftime("%d-%m-%Y %H.%M"), []
    for p in sorted(x for x in MENTAH.rglob("*") if x.is_file() and not x.name.startswith(".")):
        nama, md5 = p.relative_to(MENTAH).as_posix(), md5_file(p)
        r = lama.get((nama, md5), {})
        baris.append({"file": nama, "ukuran_byte": p.stat().st_size, "md5": md5, "dicatat_wib": r.get("dicatat_wib") or kini,
                      "tanggal_unduh": r.get("tanggal_unduh", ""), "pengunduh": r.get("pengunduh", "")})
    if not baris:
        periksa.berhenti("Folder data/raw/ masih kosong.", "Lihat yang dibutuhkan: python -m scripts.collect_data status")
    pd.DataFrame(baris).to_csv(tujuan, index=False, encoding="utf-8-sig")
    print(f"{len(baris)} file dicatat di data/manifest_mentah.csv. Isi kolom tanggal_unduh dan pengunduh secara manual.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="perintah")
    s.add_parser("status")
    s.add_parser("susun")
    s.add_parser("unduh").add_argument("--tahun", nargs="+", type=int, choices=[2022, 2023, 2024], default=[2022, 2023, 2024])
    s.add_parser("ekstrak")
    s.add_parser("cocokkan").add_argument("--data")
    s.add_parser("catat")
    a = p.parse_args()
    if a.perintah == "unduh":
        unduh(a.tahun)
    elif a.perintah == "cocokkan":
        cocokkan(a.data)
    else:
        {None: status, "status": status, "susun": susun, "ekstrak": ekstrak, "catat": catat}[a.perintah]()


if __name__ == "__main__":
    main()
