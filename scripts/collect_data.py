"""Pengambilan data sumber dan pencocokannya dengan dataset akhir. Terpisah dari analisis: run.py tidak memanggil file ini.

    python -m scripts.collect_data unduh --tahun 2022 2023    unduh 5 X kab/kota lewat WebAPI BPS (perlu BPS_API_KEY)
    python -m scripts.collect_data ekstrak                    baca CSV BPS, teks IKPS, SSGI, dan SKI di data/raw/
    python -m scripts.collect_data cocokkan                   bandingkan hasil ekstrak dengan dataset akhir
    python -m scripts.collect_data catat                      catat ukuran dan MD5 semua file mentah

File yang dibaca (data/raw/):
    BPS_2022/*.csv, BPS_2023/*.csv      ekspor tabel dari situs BPS, satu file per indikator
    BPS_API_2022/, BPS_API_2023/        hasil perintah 'unduh'. Dipakai kalau folder ekspor di atas tidak ada
    teks_sumber/Laporan_IKPS_2022_2023.txt, Buku_Saku_SSGI_2022.txt, SKI_2023.txt
        teks dari PDF resmi. SKI dibuat dengan: pdftotext -layout ski2023.pdf SKI_2023.txt

Script ini tidak pernah menimpa dataset akhir. Asal data dicatat di data/SUMBER_DATA.md.
"""
import argparse
import csv
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone

import pandas as pd

from .preprocess import AKAR, baca_config, cari_data, md5_file

MENTAH, HASIL = AKAR / "data" / "raw", AKAR / "data" / "processed" / "sumber"
TABEL = "https://www.bps.go.id/id/statistics-table/2/"
# Nomor variabel diambil dari kode di URL tabel BPS (base64), misalnya NjIxIzI= berarti 621#2.
BPS = {
    "penduduk_miskin": (621, "penduduk_miskin", TABEL + "NjIxIzI=/persentase-penduduk-miskin-p0-menurut-kabupaten-kota-persen.html"),
    "rata_lama_sekolah": (415, "lama_sekolah", TABEL + "NDE1IzI=/-metode-baru--rata-rata-lama-sekolah.html"),
    "pengeluaran_per_kapita": (416, "pengeluaran_per_kapita", TABEL + "NDE2IzI=/-metode-baru--pengeluaran-per-kapita-disesuaikan.html"),
    "air_minum_layak": (2830, "air_minum_layak", TABEL + "MjgzMCMy/persentase-rumah-tangga-yang-memiliki-akses-terhadap-sumber-air-minum-layak-menurut-kabupaten-kota.html"),
    "sanitasi_layak": (2748, "sanitasi_layak", TABEL + "Mjc0OCMy/6-2-1-persentase-rumah-tangga-yang-memiliki-akses-terhadap-sanitasi-layak-menurut-kabupaten-kota-persen.html"),
}
IKPS = {
    "Imunisasi": "prov_imunisasi_dasar_lengkap",
    "Penolong persalinan oleh tenaga kesehatan di fasilitas kesehatan": "prov_persalinan_nakes_faskes",
    "KB modern": "prov_kb_modern", "ASI eksklusif": "prov_asi_eksklusif", "MP ASI": "prov_mp_asi",
    "Ketidakcukupan konsumsi pangan": "prov_ketidakcukupan_pangan_pou", "PAUD": "prov_apk_paud",
    "Kepemilikan JKN/Jamkesda": "prov_kepemilikan_jkn", "Penerima KPS/KKS atau bantuan pangan": "prov_penerima_bansos_pangan",
}
WASTING, UNDERWEIGHT = "wasting_pct_DO_NOT_USE_AS_X", "underweight_pct_DO_NOT_USE_AS_X"


def huruf(s):
    return re.sub(r"[^a-z]", "", s.lower())


def angka(s):
    return float(s.replace(",", "."))


# ---------------------------------------------------------------- nama daerah
def kunci_bps(nama):
    """Menyamakan ejaan BPS dengan dataset akhir."""
    ejaan = {"Kep. Seribu": "Kepulauan Seribu", "Kotabaru": "Kota Baru", "Kota Makasar": "Kota Makassar"}
    nama = nama.strip()
    return ejaan.get(nama, nama).split(" / ")[0].lower()


ALIAS_BUKU = {  # ejaan atau nama lama di buku Kemenkes -> ejaan dataset akhir, huruf saja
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


# ---------------------------------------------------------------- unduh (WebAPI BPS)
def unduh(tahun_dipilih):
    """Kunci API gratis dari https://webapi.bps.go.id/developer/. Simpan di variabel lingkungan BPS_API_KEY, jangan di kode."""
    kunci = os.environ.get("BPS_API_KEY")
    if not kunci:
        raise SystemExit("BPS_API_KEY belum diisi. Daftar di https://webapi.bps.go.id/developer/ lalu isi variabel lingkungan itu.")
    for tahun in tahun_dipilih:
        folder = MENTAH / f"BPS_API_{tahun}"
        folder.mkdir(parents=True, exist_ok=True)
        for kolom, (var, _, _) in BPS.items():
            url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{tahun - 1900}/key/{kunci}"
            with urllib.request.urlopen(url, timeout=60) as r:
                isi = json.load(r)
            baris = urai_api(isi, var, tahun)
            (folder / f"{kolom}.json").write_text(json.dumps(isi, ensure_ascii=False), encoding="utf-8")
            baris.to_csv(folder / f"{kolom}.csv", index=False)
            print(f"{tahun} {kolom}: {baris['nilai'].notna().sum()} nilai")
            time.sleep(1)


def urai_api(isi, var, tahun):
    """Kunci datacontent = kode wilayah + variabel + turunan variabel + tahun + turunan tahun."""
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


# ---------------------------------------------------------------- ekstrak
def baca_bps(tahun):
    """Lima X kab/kota. Baris nama provinsi (huruf besar semua) dibuang."""
    ekspor, api, semua = MENTAH / f"BPS_{tahun}", MENTAH / f"BPS_API_{tahun}", []
    for kolom, (_, kata, _) in BPS.items():
        if ekspor.is_dir():
            cocok = [p for p in ekspor.glob("*.csv") if kata in re.sub(r"[^a-z]+", "_", p.name.lower())]
            if len(cocok) != 1:
                raise FileNotFoundError(f"{ekspor.name}: harus ada tepat satu file '{kata}', ditemukan {len(cocok)}")
            d = pd.read_csv(cocok[0], skiprows=3, header=None, usecols=[0, 1], names=["nama", "nilai"])
        else:
            d = pd.read_csv(api / f"{kolom}.csv")
        d = d[d["nama"].notna()]
        d = d[~d["nama"].str.strip().str.isupper()]
        d = d.assign(nilai=pd.to_numeric(d["nilai"], errors="coerce"), kunci=d["nama"].map(kunci_bps))
        g = d.groupby("kunci")["nilai"]
        if (g.count() > 1).any():
            raise ValueError(f"{tahun} {kolom}: ada daerah dengan dua nilai: {g.count()[lambda s: s > 1].index.tolist()}")
        semua.append(g.first().rename(kolom))  # daerah Papua bisa muncul dua kali, satu berisi dan satu '-'
    return pd.concat(semua, axis=1).rename_axis("kunci").reset_index()


def baca_ikps(teks):
    """Kolom Estimasi di Lampiran 2.1-2.34 Laporan IKPS 2022-2023."""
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
                    sisa = f"{sisa} {b}".strip()  # nama indikator yang terpotong ke baris berikutnya
                    continue
                k, sisa = huruf(f"{sisa} {m.group(1)}"), ""
                if komponen.get(k):
                    r[komponen[k]] = angka(m.group(2))
            baris.append(r)
    return pd.DataFrame(baris)


def baca_ssgi2022(teks):
    """Grafik kab/kota per provinsi di Buku Saku SSGI 2022. Angka dan nama terpisah, dan urutannya sama."""
    kolom = {"STUNTING": "stunting_pct", "WASTING": WASTING, "UNDERWEIGHT": UNDERWEIGHT}
    baris, janggal = [], []
    for hal in re.split(r"\n\s*\n(?=\d{1,3}\n)", teks.replace("\r", "")):
        for jenis, k in kolom.items():
            h = re.search(r"PREVALENSI BALITA " + jenis + r" \(.*?PROVINSI (.*?),\s*SSGI 2022", hal, re.S)
            if not h or "KABUPATEN/KOTA" not in hal[:h.end()]:
                continue
            isi = hal[h.end():]
            i = re.search(r"[A-Za-z]", isi).start()
            v = [float(x) for x in re.findall(r"\d+\.\d", re.sub(r"(\d\.\d)(?=\d+\.\d)", r"\1 ", isi[:i]))]
            nilai = [v[0]]
            for x in v[1:]:  # batang diurutkan turun; sesudahnya adalah angka sumbu
                if x > nilai[-1] or x == 0.0:
                    break
                nilai.append(x)
            nama = [x.strip() for x in re.sub(r"(?<=[a-z])(?=(Kab\.|Kota ))", "\n", isi[i:]).split("\n") if x.strip()]
            if len(nilai) != len(nama):
                janggal.append((jenis, h.group(1).strip(), len(nilai), len(nama)))
            baris += [{"kunci": kunci_buku(n), "ukuran": k, "nilai": x} for x, n in zip(nilai, nama)]
    if janggal:
        print("  PERIKSA MANUAL, jumlah angka dan nama berbeda (jenis, provinsi, angka, nama):", janggal)
    d = pd.DataFrame(baris)
    ganda = d.duplicated(["kunci", "ukuran"], keep=False)  # termasuk dua batang berlabel 'Puncak Jaya'
    if ganda.any():
        print("  Dibuang karena namanya ganda:", sorted(d[ganda]["kunci"].unique()))
    return d[~ganda].pivot(index="kunci", columns="ukuran", values="nilai").reset_index()


def baca_ski2023(teks):
    """Stunting dan CI 95% dari Tabel 15.1-15.38 SKI 2023. Wasting dan underweight tidak dibaca di sini."""
    lines = teks.split("\n")
    awal = [i for i, b in enumerate(lines) if re.search(r"Tabel 15\. ?1 Prevalensi", b)]
    pola = re.compile(r"^\s*([A-Za-z][A-Za-z .'=-]*?)\s+(\d{1,2},\d)(?:\*\*|\*)?\s+(\d{1,2}(?:,\d)?)\s*-\s*(\d{1,2}(?:,\d)?)\b")
    baris = []
    for b in lines[awal[-1]:]:  # kemunculan terakhir = tabelnya, bukan daftar tabel di depan buku
        m = pola.match(b)
        if m and not m.group(1).isupper() and not m.group(1).lower().startswith("tabel"):
            baris.append({"kunci": kunci_buku(m.group(1)), "stunting_pct": angka(m.group(2)), "stunting_ci_lo": angka(m.group(3)),
                          "stunting_ci_hi": angka(m.group(4))})
    return pd.DataFrame(baris).drop_duplicates("kunci")


def ekstrak():
    HASIL.mkdir(parents=True, exist_ok=True)
    teks, ada = MENTAH / "teks_sumber", 0
    for tahun in (2022, 2023):
        if (MENTAH / f"BPS_{tahun}").is_dir() or (MENTAH / f"BPS_API_{tahun}").is_dir():
            d = baca_bps(tahun)
            d.to_csv(HASIL / f"bps_{tahun}.csv", index=False)
            print(f"bps_{tahun}: {len(d)} daerah")
            ada += 1
    for nama, file, f in [("ikps", "Laporan_IKPS_2022_2023.txt", baca_ikps), ("ssgi_2022", "Buku_Saku_SSGI_2022.txt", baca_ssgi2022),
                          ("ski_2023", "SKI_2023.txt", baca_ski2023)]:
        if (teks / file).is_file():
            d = f((teks / file).read_text(encoding="utf-8"))
            d.to_csv(HASIL / f"{nama}.csv", index=False)
            print(f"{nama}: {len(d)} baris")
            ada += 1
        else:
            print(f"{nama}: dilewati, {file} tidak ada di data/raw/teks_sumber/")
    if not ada:
        raise SystemExit("Tidak ada file mentah di data/raw/. Lihat data/SUMBER_DATA.md.")


# ---------------------------------------------------------------- cocokkan
def cocokkan(path=None):
    """Berapa nilai di dataset akhir yang sama dengan sumbernya. NTT 2022 dilewati karena tidak ada di Buku Saku."""
    cfg = baca_config()
    p = cari_data(cfg, path)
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

    for tahun in (2022, 2023):
        if (f := HASIL / f"bps_{tahun}.csv").is_file():
            bandingkan("BPS", tahun, akhir(tahun, kunci_bps), pd.read_csv(f), list(BPS))
        if (f := HASIL / "ikps.csv").is_file():
            d = pd.read_csv(f)
            d = d[d["tahun"] == tahun].drop(columns="tahun").assign(kunci=lambda x: x["provinsi"].map(huruf))
            a = akhir(tahun, huruf, "province_bps34").drop_duplicates("kunci")
            bandingkan("IKPS", tahun, a.assign(district_bps=a["province_bps34"]), d, list(IKPS.values()))
    if (f := HASIL / "ssgi_2022.csv").is_file():
        a = akhir(2022, kunci_buku)
        bandingkan("SSGI", 2022, a[a["y_prediksi"] != 1], pd.read_csv(f), ["stunting_pct", WASTING, UNDERWEIGHT])
    if (f := HASIL / "ski_2023.csv").is_file():
        bandingkan("SKI", 2023, akhir(2023, kunci_buku), pd.read_csv(f), ["stunting_pct", "stunting_ci_lo", "stunting_ci_hi"])
    if not ringkas:
        raise SystemExit("Belum ada hasil ekstrak. Jalankan: python -m scripts.collect_data ekstrak")
    r = pd.DataFrame(ringkas)
    r.to_csv(HASIL / "cek_sumber.csv", index=False)
    pd.DataFrame(beda, columns=["sumber", "tahun", "kolom", "daerah", "dataset_akhir", "di_sumber"]).to_csv(HASIL / "cek_sumber_beda.csv", index=False)
    print(r.to_string(index=False))
    print(f"\n{len(beda)} nilai berbeda, rinciannya di data/processed/sumber/cek_sumber_beda.csv")


# ---------------------------------------------------------------- catat
def catat():
    """data/manifest_mentah.csv. Kolom tanggal_unduh dan pengunduh diisi manual dan tidak ditimpa."""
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
        raise SystemExit("data/raw/ masih kosong.")
    pd.DataFrame(baris).to_csv(tujuan, index=False, encoding="utf-8-sig")
    print(f"{len(baris)} file dicatat di data/manifest_mentah.csv. Isi kolom tanggal_unduh dan pengunduh secara manual.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="perintah", required=True)
    s.add_parser("unduh").add_argument("--tahun", nargs="+", type=int, default=[2022, 2023])
    s.add_parser("ekstrak")
    s.add_parser("cocokkan").add_argument("--data")
    s.add_parser("catat")
    a = p.parse_args()
    if a.perintah == "unduh":
        unduh(a.tahun)
    elif a.perintah == "cocokkan":
        cocokkan(a.data)
    else:
        {"ekstrak": ekstrak, "catat": catat}[a.perintah]()


if __name__ == "__main__":
    main()
