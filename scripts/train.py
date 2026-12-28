"""Model, tuning, dan prediksi di luar data latih (out-of-fold).

Setiap tugas disimpan ke data/processed/oof/. Kalau sesi terputus, jalankan lagi: tugas yang sudah selesai dilewati."""
import hashlib
import json
import os
import time
import warnings
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.optimize import minimize_scalar
from scipy.stats import loguniform
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from xgboost import XGBRegressor

from .preprocess import daerah_sama, tabel_x
from .validation import SKEMA, lipatan_dalam, lipatan_luar

os.environ.setdefault("PYTHONWARNINGS", "ignore")
MODEL = ["Mean", "Province mean", "Linear", "Mixed-effects", "Ridge", "Lasso", "SVR", "Random Forest", "XGBoost", "MLP"]


# ---------------------------------------------------------------- model
class RandomIntercept(BaseEstimator, RegressorMixin):
    """y = b0 + Xb + u_provinsi + e. Rasio varians dipilih dengan REML.
    Provinsi yang tidak ada di data latih mendapat u = 0."""
    pakai_grup = True

    def __init__(self, use_x=True):
        self.use_x = use_x

    def _desain(self, X):
        satu = np.ones((len(X), 1))
        return np.hstack([satu, np.asarray(X, float)]) if self.use_x else satu

    def fit(self, X, y, g):
        A, y = self._desain(X), np.asarray(y, float)
        nama, gi = np.unique(np.asarray(g), return_inverse=True)
        n, p, ng = len(y), A.shape[1], np.bincount(gi)
        SA = np.stack([np.bincount(gi, A[:, j]) for j in range(p)], 1)
        Sy = np.bincount(gi, y)
        AA, Ay, yy = A.T @ A, A.T @ y, y @ y

        def selesaikan(lam):
            c = lam / (1 + lam * ng)
            P, q = AA - SA.T @ (c[:, None] * SA), Ay - SA.T @ (c * Sy)
            b = np.linalg.solve(P, q)
            return b, P, (yy - c @ Sy ** 2) - q @ b

        def nll(t):
            lam = np.exp(t)
            _, P, rss = selesaikan(lam)
            return (n - p) * np.log(rss) + np.log1p(lam * ng).sum() + np.linalg.slogdet(P)[1]

        lam = np.exp(minimize_scalar(nll, bounds=(-10, 6), method="bounded").x)
        self.beta_ = selesaikan(lam)[0]
        self.u_ = dict(zip(nama, lam * (Sy - SA @ self.beta_) / (1 + lam * ng)))
        return self

    def predict(self, X, g):
        return self._desain(X) @ self.beta_ + np.array([self.u_.get(k, 0.0) for k in np.asarray(g)])


class MLP(BaseEstimator, RegressorMixin):
    """MLP kecil di CPU dengan early stopping. Data validasinya diambil dari data latih."""

    def __init__(self, hidden=(32, 16), lr=1e-3, weight_decay=1e-4, epochs=400, batch_size=64, patience=30,
                 val_frac=0.15, random_state=42):
        self.hidden, self.lr, self.weight_decay, self.epochs = hidden, lr, weight_decay, epochs
        self.batch_size, self.patience, self.val_frac, self.random_state = batch_size, patience, val_frac, random_state

    def fit(self, X, y):
        import torch
        from torch import nn, optim
        torch.set_num_threads(1)
        torch.manual_seed(self.random_state)
        X = torch.as_tensor(np.asarray(X), dtype=torch.float32)
        y = np.asarray(y, float)
        self.my_, self.sy_ = y.mean(), y.std()
        y = torch.as_tensor((y - self.my_) / self.sy_, dtype=torch.float32).view(-1, 1)
        idx = torch.randperm(len(X))
        nv = max(1, int(len(X) * self.val_frac))
        vi, ti = idx[:nv], idx[nv:]
        lapis, d = [], X.shape[1]
        for h in self.hidden:
            lapis += [nn.Linear(d, h), nn.ReLU()]
            d = h
        self.model_ = nn.Sequential(*lapis, nn.Linear(d, 1))
        opt = optim.Adam(self.model_.parameters(), lr=self.lr, weight_decay=self.weight_decay)
        terbaik, simpan, tunggu = np.inf, None, 0
        for _ in range(self.epochs):
            for b in ti[torch.randperm(len(ti))].split(self.batch_size):
                loss = ((self.model_(X[b]) - y[b]) ** 2).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
            with torch.no_grad():
                v = ((self.model_(X[vi]) - y[vi]) ** 2).mean().item()
            if v < terbaik - 1e-5:
                terbaik, tunggu = v, 0
                simpan = {k: t.clone() for k, t in self.model_.state_dict().items()}
            else:
                tunggu += 1
                if tunggu >= self.patience:
                    break
        self.model_.load_state_dict(simpan)
        return self

    def predict(self, X):
        import torch
        with torch.no_grad():
            p = self.model_(torch.as_tensor(np.asarray(X), dtype=torch.float32)).numpy().ravel()
        return p * self.sy_ + self.my_


def buat_model(nama, seed, ruang="utama"):
    """Model dan ruang pencarian, sesuai bagian 4 protokol. ruang='lebar' hanya untuk sensitivitas tuning."""
    pohon = [25, 50, 100, 200, 400, 600] if ruang == "lebar" else [100, 200, 400, 600]
    return {
        "Mean": lambda: (DummyRegressor(), {}),
        "Province mean": lambda: (RandomIntercept(use_x=False), {}),
        "Linear": lambda: (LinearRegression(), {}),
        "Mixed-effects": lambda: (RandomIntercept(), {}),
        "Ridge": lambda: (Ridge(), {"model__alpha": loguniform(1e-2, 1e3)}),
        "Lasso": lambda: (Lasso(max_iter=20000), {"model__alpha": loguniform(1e-3, 3)}),
        "SVR": lambda: (SVR(), {"model__C": loguniform(0.1, 100), "model__epsilon": [0.1, 0.5, 1, 2],
                                "model__gamma": loguniform(1e-3, 1)}),
        "Random Forest": lambda: (RandomForestRegressor(n_estimators=300, random_state=seed, n_jobs=1),
                                  {"model__max_depth": [None, 3, 6, 10], "model__min_samples_leaf": [1, 3, 5, 10, 20],
                                   "model__max_features": [0.33, 0.66, 1.0]}),
        "XGBoost": lambda: (XGBRegressor(subsample=0.8, colsample_bytree=0.8, random_state=seed, n_jobs=1, verbosity=0),
                            {"model__n_estimators": pohon, "model__max_depth": [1, 2, 3, 4],
                             "model__learning_rate": loguniform(0.01, 0.2), "model__reg_lambda": loguniform(0.1, 30)}),
        "MLP": lambda: (MLP(random_state=seed), {"model__hidden": [(16,), (32, 16), (64, 32)],
                                                 "model__weight_decay": loguniform(1e-5, 1e-1), "model__lr": loguniform(3e-4, 1e-2)}),
    }[nama]()


def pipa(est):
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()), ("model", est)])


def latih(nama, X, y, g, skema, seed=42, seed_model=None, percobaan=8, ruang="utama", params=None):
    """Melatih satu model dari data latih saja. Mengembalikan fungsi prediksi dan parameter terpilih."""
    est, cari = buat_model(nama, seed if seed_model is None else seed_model, ruang)
    if getattr(est, "pakai_grup", False):
        pra = Pipeline(pipa(None).steps[:2]).fit(X)
        m = clone(est).fit(pra.transform(X), y, g)
        return (lambda Xn, gn: m.predict(pra.transform(Xn), gn)), {}
    p = pipa(est)
    if params is not None:
        p.set_params(**params).fit(X, y)
        return (lambda Xn, gn: p.predict(Xn)), params
    if not cari:
        p.fit(X, y)
        return (lambda Xn, gn: p.predict(Xn)), {}
    s = RandomizedSearchCV(p, cari, n_iter=percobaan, cv=lipatan_dalam(skema, seed), random_state=seed,
                           scoring="neg_root_mean_squared_error", n_jobs=1)
    s.fit(X, y, groups=g if skema == "antarprovinsi" else None)
    return (lambda Xn, gn: s.best_estimator_.predict(Xn)), s.best_params_


# ---------------------------------------------------------------- tugas
@dataclass(frozen=True)
class Tugas:
    tahun: int
    model: str
    skema: str
    fitur: str = "gabungan"
    daerah: str = "semua"       # atau "sama477"
    seed: int = 42              # lipatan, tuning, dan model
    seed_model: int | None = None  # hanya MLP: inisialisasi dan data validasi
    ulangan: int = 3
    percobaan: int = 8
    ruang: str = "utama"

    @property
    def nama(self):
        a = asdict(self)
        return "__".join(str(v).replace(" ", "-") for v in a.values() if v is not None)


def daftar_tugas(cfg):
    """Semua tugas yang dibutuhkan paper, dikelompokkan per tahap."""
    v, m, s = cfg["validasi"], cfg["model"], cfg["sensitivitas"]
    umum = dict(seed=cfg["seed"], ulangan=v["ulangan"], percobaan=m["percobaan"])
    pas, sk, th = m["pasangan"], list(SKEMA), [2023, 2022]
    t = {}
    t["utama"] = [Tugas(2023, n, k, **umum) for n in MODEL if n != "MLP" for k in sk]
    t["utama"] += [Tugas(2022, n, k, **umum) for n in ["Mean", "Province mean", *pas] for k in sk]
    t["bocor"] = [Tugas(y, n, k, "bocor", **umum) for y in th for n in pas for k in sk]
    t["level"] = [Tugas(y, n, k, f, **umum) for y in th for f in ["kabkota", "provinsi"] for n in pas for k in sk]
    t["plasebo"] = [Tugas(y, n, "acak", f"plasebo_{i}", **{**umum, "ulangan": 1})
                    for y in th for n in pas for i in range(cfg["uji"]["plasebo"])]
    t["sama477"] = [Tugas(y, n, k, daerah="sama477", **umum) for y in th for n in pas for k in sk]
    t["seed"] = [Tugas(2023, n, k, **{**umum, "seed": i, "ulangan": 1}) for i in range(s["jumlah_seed"]) for n in pas for k in sk]
    t["tuning"] = [Tugas(y, n, k, ruang="lebar", **{**umum, "percobaan": s["percobaan_tuning"]}) for y in th for n in pas for k in sk]
    t["mlp"] = [Tugas(2023, "MLP", k, seed_model=i, **umum) for i in m["seed_mlp"] for k in sk]
    return t


class Pelatih:
    """Menjalankan tugas dan menyimpan prediksinya."""

    def __init__(self, cfg, data, info, folder):
        self.cfg, self.md5, self.folder = cfg, info["md5"], folder
        self.data = {"semua": data, "sama477": daerah_sama(data, cfg)}
        folder.mkdir(parents=True, exist_ok=True)

    def tahun(self, tugas):
        return self.data[tugas.daerah][tugas.tahun]

    def _sidik(self, isi):
        """Simpanan lama hanya dipakai kalau data, pengaturan, dan kode modelnya sama."""
        kode = "".join(Path(__file__).with_name(f).read_text(encoding="utf-8") for f in ("train.py", "validation.py", "preprocess.py"))
        return hashlib.md5(json.dumps([isi, self.md5, self.cfg, kode], sort_keys=True).encode()).hexdigest()

    def ambil(self, tugas):
        p, sidik = self.folder / f"{tugas.nama}.npz", self._sidik(asdict(tugas))
        if p.exists():
            z = np.load(p)
            if str(z["sidik"]) == sidik:
                return z["oof"], json.loads(str(z["params"]))
        raise LookupError(f"Hasil '{tugas.nama}' belum ada. Jalankan tahap latih dulu.")

    def jalankan(self, tugas):
        try:
            return self.ambil(tugas)
        except LookupError:
            pass
        t, lip = self.tahun(tugas), self.cfg["validasi"]["lipatan"]
        X = tabel_x(t, tugas.fitur, self.cfg)
        reps = lipatan_luar(tugas.skema, len(t.y), t.grup, tugas.seed, lip, tugas.ulangan)
        hasil = Parallel(n_jobs=-1)(delayed(_satu_lipatan)(tugas, X, t.y, t.grup, tr, te) for r in reps for tr, te in r)
        oof, params, k = np.full((len(reps), len(t.y)), np.nan), [], 0
        for i, r in enumerate(reps):
            for _, te in r:
                oof[i, te], p = hasil[k]
                params.append(p)
                k += 1
        assert not np.isnan(oof).any(), "Ada daerah yang tidak pernah menjadi data uji"
        np.savez_compressed(self.folder / f"{tugas.nama}.npz", oof=oof, params=json.dumps(params, default=_ke_json),
                            sidik=self._sidik(asdict(tugas)))
        return oof, params

    def tetangga(self):
        """Kurva keterlihatan provinsi (sensitivitas). Hyperparameter diambil dari tuning antarprovinsi,
        jadi provinsi uji tidak ikut memengaruhi tuning."""
        p, s = self.folder / "tetangga.csv", self.cfg["sensitivitas"]
        tanda = self.folder / "tetangga.sidik"
        sidik = self._sidik("tetangga")
        if p.exists() and tanda.exists() and tanda.read_text() == sidik:
            return pd.read_csv(p)
        t = self.data["semua"][2023]
        X = tabel_x(t, "gabungan", self.cfg)
        kode, nama = pd.factorize(t.grup, sort=True)
        layak = [i for i in range(len(nama)) if (kode == i).sum() >= s["min_kabkota"]]
        umum = dict(seed=self.cfg["seed"], ulangan=self.cfg["validasi"]["ulangan"], percobaan=self.cfg["model"]["percobaan"])
        par = {n: self.jalankan(Tugas(2023, n, "antarprovinsi", **umum))[1] for n in self.cfg["model"]["pasangan"]}
        hasil = Parallel(n_jobs=-1)(delayed(_satu_tetangga)(n, gi, r, X, t.y, t.grup, kode, s["tetangga"], par.get(n, {gi: None})[gi])
                                    for n in ["Province mean", "Ridge", "XGBoost", "Mixed-effects"] for gi in layak
                                    for r in range(s["ulangan_tetangga"]))
        d = pd.DataFrame([b for h in hasil for b in h], columns=["model", "provinsi", "ulangan", "k", "mse"])
        d["provinsi"] = nama[d["provinsi"]]
        d.to_csv(p, index=False)
        tanda.write_text(sidik)
        return d


def _ke_json(o):
    return o.item() if hasattr(o, "item") else list(o)


def _satu_lipatan(tugas, X, y, g, tr, te):
    warnings.filterwarnings("ignore")
    f, params = latih(tugas.model, X.iloc[tr], y[tr], g[tr], tugas.skema, tugas.seed, tugas.seed_model, tugas.percobaan, tugas.ruang)
    return f(X.iloc[te], g[te]), params


def _satu_tetangga(nama, gi, r, X, y, g, kode, ks, params):
    warnings.filterwarnings("ignore")
    idx = np.random.default_rng(10_000 * r + gi).permutation(np.where(kode == gi)[0])
    kolam, te, lain, keluar = idx[:8], idx[8:], np.where(kode != gi)[0], []
    for k in ks:
        tr = np.concatenate([lain, kolam[:k]])
        f, _ = latih(nama, X.iloc[tr], y[tr], g[tr], "antarprovinsi", params=params)
        keluar.append((nama, gi, r, k, float(((f(X.iloc[te], g[te]) - y[te]) ** 2).mean())))
    return keluar


def jalankan_tahap(pelatih, tahap):
    t0, semua = time.time(), daftar_tugas(pelatih.cfg)
    for nama in tahap:
        if nama == "tetangga":
            pelatih.tetangga()
            print(f"[{(time.time() - t0) / 60:6.1f} menit] tetangga selesai", flush=True)
            continue
        for i, tugas in enumerate(semua[nama], 1):
            pelatih.jalankan(tugas)
            print(f"[{(time.time() - t0) / 60:6.1f} menit] {nama} {i}/{len(semua[nama])}: {tugas.nama}", flush=True)


TAHAP = ["utama", "bocor", "plasebo", "level", "sama477", "seed", "tetangga", "tuning", "mlp"]
