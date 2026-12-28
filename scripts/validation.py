"""Pembagian data dan uji ketidakpastian."""
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, KFold, LeaveOneGroupOut, RepeatedKFold

SKEMA = {"acak": "Validasi acak", "antarprovinsi": "Validasi antarprovinsi"}


def lipatan_luar(skema, n, grup, seed, lipatan, ulangan):
    """Daftar ulangan. Tiap ulangan berisi pasangan (latih, uji) yang mencakup semua daerah sekali."""
    kosong = np.zeros(n)
    if skema == "antarprovinsi":
        return [list(LeaveOneGroupOut().split(kosong, groups=grup))]
    s = list(RepeatedKFold(n_splits=lipatan, n_repeats=ulangan, random_state=seed).split(kosong))
    return [s[i:i + lipatan] for i in range(0, len(s), lipatan)]


def lipatan_dalam(skema, seed):
    """Lipatan untuk tuning, dibuat dari data latih saja."""
    return GroupKFold(5) if skema == "antarprovinsi" else KFold(5, shuffle=True, random_state=seed)


def galat_kuadrat(oof, y):
    """Galat kuadrat per daerah, dirata-ratakan antarulangan."""
    return ((np.atleast_2d(oof) - y) ** 2).mean(0)


def akar(e):
    return float(np.sqrt(e.mean()))


def ringkas(titik, tarikan):
    lo, hi = np.percentile(tarikan, [2.5, 97.5])
    return {"estimasi": float(titik), "ci_lo": float(lo), "ci_hi": float(hi)}


class BootstrapProvinsi:
    """Cluster bootstrap: yang diambil ulang adalah provinsi, bukan kab/kota. Model tidak dilatih ulang."""

    def __init__(self, grup, n_boot, seed):
        self.kode, nama = pd.factorize(grup)
        self.jumlah, g = np.bincount(self.kode), len(nama)
        self.b = np.random.default_rng(seed).multinomial(g, np.ones(g) / g, size=n_boot)

    def rmse(self, e):
        return np.sqrt((self.b @ np.bincount(self.kode, e)) / (self.b @ self.jumlah))

    def ci_rmse(self, e):
        return ringkas(akar(e), self.rmse(e))

    def selisih(self, a, b):
        """RMSE(a) - RMSE(b). Positif berarti b lebih baik."""
        return ringkas(akar(a) - akar(b), self.rmse(a) - self.rmse(b))

    def perubahan(self, a1, b1, a2, b2):
        """Selisih pada skema 1 dikurangi selisih pada skema 2."""
        return ringkas((akar(a1) - akar(b1)) - (akar(a2) - akar(b2)),
                       (self.rmse(a1) - self.rmse(b1)) - (self.rmse(a2) - self.rmse(b2)))

    def rmse_per_provinsi(self, e):
        return np.sqrt(np.bincount(self.kode, e) / self.jumlah)


def holm(p):
    p = np.asarray(p, float)
    o, a = np.argsort(p), np.empty(len(p))
    a[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return a
