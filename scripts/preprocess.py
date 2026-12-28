"""Membaca dan memeriksa dataset akhir. Tidak ada langkah yang belajar dari data di sini:
imputasi, scaling, dan tuning ada di dalam Pipeline (scripts/train.py) dan hanya memakai data latih."""
import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
MD5_URUTAN_2023 = "bc90c4568b4c6504d2ad34c3c9bb1685"


def baca_config():
    with open(AKAR / "configs" / "config.toml", "rb") as f:
        return tomllib.load(f)


def md5_file(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def cari_data(cfg, path=None):
    """Urutan pencarian: --data, data/raw/, lalu /kaggle/input."""
    nama = cfg["data"]["nama_file"]
    if path:
        calon = [Path(path)]
    else:
        calon = [AKAR / "data" / "raw" / nama, *sorted(Path("/kaggle/input").glob(f"**/{nama}"))]
    for p in calon:
        if p.is_file():
            return p
    raise FileNotFoundError(f"{nama} tidak ditemukan. Taruh di data/raw/, pasang sebagai Input di Kaggle, atau pakai --data.")


@dataclass
class DataTahun:
    tahun: int
    df: pd.DataFrame
    y: np.ndarray
    grup: np.ndarray


def _bungkus(tahun, df, cfg):
    df = df.reset_index(drop=True)
    return DataTahun(tahun, df, df[cfg["data"]["target"]].to_numpy(float), df[cfg["data"]["grup"]].to_numpy(str))


def muat(cfg, path=None, izinkan_beda=False):
    """Mengembalikan {2023: utama, 2022: uji ulang tanpa NTT} dan info file."""
    p = cari_data(cfg, path)
    md5, d = md5_file(p), cfg["data"]
    if md5 != d["md5"] and not izinkan_beda:
        raise ValueError(f"MD5 {md5} berbeda dari protokol ({d['md5']}). Ini bukan dataset yang dikunci.")
    semua = pd.read_csv(p)

    # Urutan baris 2023 mengikuti Notebook 02, supaya lipatan validasinya sama.
    urutan = [int(i) for i in (AKAR / "configs" / "urutan_2023.txt").read_text().split()]
    d23 = semua[semua["tahun"] == 2023].reset_index(drop=True).iloc[urutan]
    if hashlib.md5("|".join(d23["district_bps"]).encode()).hexdigest() != MD5_URUTAN_2023:
        raise ValueError("Urutan daerah 2023 berubah, jadi lipatan tidak akan sama dengan notebook.")
    # NTT 2022 dikeluarkan karena Y-nya hasil prediksi, bukan survei.
    d22 = semua[(semua["tahun"] == 2022) & (semua["y_prediksi"] != 1)]

    data = {2023: _bungkus(2023, d23, cfg), 2022: _bungkus(2022, d22, cfg)}
    periksa(data, cfg)
    return data, {"file": p.name, "md5": md5}


def periksa(data, cfg):
    d = cfg["data"]
    x, bocor = d["x_kabkota"] + d["x_provinsi"], d["bocor"]
    assert not set(x) & set(bocor), "Variabel bocor tidak boleh menjadi X"
    for tahun, (n, prov) in {2023: (499, 34), 2022: (490, 33)}.items():
        t = data[tahun]
        assert len(t.df) == n, f"{tahun}: harus {n} daerah, terbaca {len(t.df)}"
        assert len(set(t.grup)) == prov, f"{tahun}: harus {prov} provinsi, terbaca {len(set(t.grup))}"
        assert t.df["district_bps"].is_unique and not np.isnan(t.y).any()
        assert t.df[bocor].notna().all().all()
        assert (t.df.groupby(d["grup"])[d["x_provinsi"]].nunique() == 1).all().all(), "X provinsi harus seragam di dalam provinsi"


def daerah_sama(data, cfg):
    """477 daerah yang punya Y pada 2022 dan 2023, untuk uji sensitivitas."""
    nama = set(data[2022].df["district_bps"]) & set(data[2023].df["district_bps"])
    assert len(nama) == 477, f"Harus 477 daerah, terbaca {len(nama)}"
    return {t: _bungkus(t, v.df[v.df["district_bps"].isin(nama)].sort_values("district_bps"), cfg) for t, v in data.items()}


def tabel_x(t, fitur, cfg):
    """Tabel X untuk satu kumpulan fitur. 'plasebo_i' = X kab/kota + angka acak per provinsi."""
    d = cfg["data"]
    kolom = {"gabungan": d["x_kabkota"] + d["x_provinsi"], "kabkota": d["x_kabkota"], "provinsi": d["x_provinsi"],
             "bocor": d["x_kabkota"] + d["x_provinsi"] + d["bocor"]}
    if fitur in kolom:
        return t.df[kolom[fitur]]
    i = int(fitur.removeprefix("plasebo_"))
    kode, nama = pd.factorize(t.grup, sort=True)
    k = len(d["x_provinsi"])
    z = np.random.default_rng(cfg["uji"]["seed_plasebo_awal"] + i).normal(size=(len(nama), k))
    return pd.concat([t.df[d["x_kabkota"]], pd.DataFrame(z[kode], columns=[f"acak_{j}" for j in range(k)])], axis=1)
