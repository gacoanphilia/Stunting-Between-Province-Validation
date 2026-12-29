"""Create all tables, figures, and RQ decisions from the predictions saved by scripts/train.py."""
import json
import math
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.metrics import mean_absolute_error, r2_score

from .preprocess import AKAR, tabel_x
from .train import MODEL, Tugas, buat_model, daftar_tugas, latih
from .validation import SKEMA, BootstrapProvinsi, akar, galat_kuadrat, holm

BIRU, ORANYE, ABU, TINTA, TINTA2 = "#2a78d6", "#eb6834", "#8a8a8a", "#191919", "#666666"
WARNA = {"Ridge": ORANYE, "XGBoost": BIRU}
plt.rcParams.update({"savefig.dpi": 300, "font.size": 9.5, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": TINTA2, "xtick.color": TINTA2,
                     "ytick.color": TINTA, "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": .7, "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


class Penilai:
    def __init__(self, cfg, pelatih, folder):
        self.cfg, self.pelatih = cfg, pelatih
        self.tabel, self.gambar = folder / "tables", folder / "figures"
        for f in (self.tabel, self.gambar):
            f.mkdir(parents=True, exist_ok=True)
        self.umum = dict(seed=cfg["seed"], ulangan=cfg["validasi"]["ulangan"], percobaan=cfg["model"]["percobaan"])
        self.linear, self.pohon = cfg["model"]["pasangan"]
        self.catatan, self._boot = [], {}

    # ---- helpers
    def tugas(self, tahun, model, skema, **k):
        return Tugas(tahun, model, skema, **{**self.umum, **k})

    def oof(self, t):
        return self.pelatih.ambil(t)[0]

    def galat(self, t):
        return galat_kuadrat(self.oof(t), self.pelatih.tahun(t).y)

    def boot(self, t):
        k = (t.daerah, t.tahun)
        if k not in self._boot:
            self._boot[k] = BootstrapProvinsi(self.pelatih.tahun(t).grup, self.cfg["uji"]["bootstrap"], self.cfg["seed"])
        return self._boot[k]

    def skor(self, t, ulangan=None):
        y, o = self.pelatih.tahun(t).y, self.oof(t)
        o = o if ulangan is None else o[ulangan:ulangan + 1]
        return {"RMSE": np.mean([akar((p - y) ** 2) for p in o]), "MAE": np.mean([mean_absolute_error(y, p) for p in o]),
                "R2": np.mean([r2_score(y, p) for p in o])}

    def simpan(self, d, nama, desimal=3):
        d.round(desimal).to_csv(self.tabel / f"{nama}.csv", index=False, encoding="utf-8-sig")
        return d

    def simpan_gambar(self, fig, nama):
        for e in ("png", "pdf"):
            fig.savefig(self.gambar / f"{nama}.{e}", bbox_inches="tight")
        plt.close(fig)

    def uji_pasangan(self, tahun, **k):
        """RMSE difference, linear minus tree-based, in each scheme, and its change. Positive = the tree-based model is better."""
        t = {(m, s): self.tugas(tahun, m, s, **k) for m in (self.linear, self.pohon) for s in SKEMA}
        e, b = {i: self.galat(j) for i, j in t.items()}, self.boot(t[self.linear, "acak"])
        a, l = ((e[self.linear, s], e[self.pohon, s]) for s in ("acak", "antarprovinsi"))
        return [{"tahun": tahun, "ukuran": "Selisih, validasi acak", **b.selisih(*a)},
                {"tahun": tahun, "ukuran": "Selisih, validasi antarprovinsi", **b.selisih(*l)},
                {"tahun": tahun, "ukuran": "Perubahan selisih (acak - antarprovinsi)", **b.perubahan(*a, *l)}]

    # ---- main tables
    def hasil_model(self):
        """RQ3: all models compared with guessing the mean."""
        seed_mlp, baris, uji = self.cfg["model"]["seed_mlp"], [], []
        for tahun, daftar in {2023: MODEL, 2022: ["Mean", "Province mean", self.linear, self.pohon]}.items():
            for s in SKEMA:
                bagian = []
                for m in daftar:
                    ts = [self.tugas(tahun, m, s, seed_model=i) for i in seed_mlp] if m == "MLP" else [self.tugas(tahun, m, s)]
                    sk = pd.DataFrame([self.skor(t) for t in ts])
                    e, e0, b = np.mean([self.galat(t) for t in ts], 0), self.galat(self.tugas(tahun, "Mean", s)), self.boot(ts[0])
                    c = b.ci_rmse(e)
                    r = {"tahun": tahun, "skema": s, "model": m, **sk.mean().to_dict(), "RMSE_ci_lo": c["ci_lo"], "RMSE_ci_hi": c["ci_hi"],
                         "RMSE_sd_seed": sk["RMSE"].std() if len(ts) > 1 else np.nan}
                    if m != "Mean":
                        r |= {f"perbaikan_{k}": v for k, v in b.selisih(e0, e).items()}
                        # Between provinces, Province mean is almost the same as Mean, so it is left out of the secondary test (as in the notebook).
                        if not (m == "Province mean" and s == "antarprovinsi"):
                            r["p_wilcoxon"] = wilcoxon(b.rmse_per_provinsi(e0) - b.rmse_per_provinsi(e)).pvalue
                            bagian.append(r)
                    baris.append(r)
                for r, p in zip(bagian, holm([r["p_wilcoxon"] for r in bagian])):
                    r["p_wilcoxon_holm"] = p
        d = self.simpan(pd.DataFrame(baris), "tabel1_hasil_model", 4)
        for tahun in (2023, 2022):
            q = d[(d.tahun == tahun) & (d.skema == "antarprovinsi") & ~d.model.isin(["Mean", "Province mean"])]
            ya = q[q.perbaikan_ci_lo > 0].model.tolist()
            tidak = q[~(q.perbaikan_ci_lo > 0)].model.tolist()
            self.catatan.append(("RQ3", tahun, f"Validasi antarprovinsi. Jelas lebih baik daripada Mean: {', '.join(ya) or 'tidak ada'}. "
                                               f"Belum jelas lebih baik: {', '.join(tidak) or 'tidak ada'}."))
        return d

    def rq1(self):
        d = self.simpan(pd.DataFrame(self.uji_pasangan(2023) + self.uji_pasangan(2022)), "tabel2_rq1_selisih_ridge_xgboost")
        for tahun, r in d[d.ukuran.str.startswith("Perubahan")].set_index("tahun").iterrows():
            self.catatan.append(("RQ1", tahun, f"Perubahan selisih {r.estimasi:.2f} (CI {r.ci_lo:.2f} sampai {r.ci_hi:.2f}). "
                                 + ("Didukung." if r.ci_lo > 0 else "Belum ada bukti jelas.")))
        return d

    def rq2(self):
        baris = []
        for tahun in (2023, 2022):
            for m in (self.linear, self.pohon):
                for s in SKEMA:
                    a, b = self.tugas(tahun, m, s), self.tugas(tahun, m, s, fitur="bocor")
                    baris.append({"tahun": tahun, "model": m, "skema": s, "R2_tanpa_bocor": self.skor(a)["R2"], "R2_dengan_bocor": self.skor(b)["R2"],
                                  **{f"penurunan_RMSE_{k}": v for k, v in self.boot(a).selisih(self.galat(a), self.galat(b)).items()}})
        d = self.simpan(pd.DataFrame(baris), "tabel3_rq2_kebocoran")
        for tahun in (2023, 2022):
            q = d[(d.tahun == tahun) & (d.skema == "antarprovinsi")].set_index("model")
            ok = q.penurunan_RMSE_ci_lo > 0
            isi = "; ".join(f"{m}: {r.penurunan_RMSE_estimasi:.2f} (CI {r.penurunan_RMSE_ci_lo:.2f} sampai {r.penurunan_RMSE_ci_hi:.2f})" for m, r in q.iterrows())
            self.catatan.append(("RQ2", tahun, f"Penurunan RMSE antarprovinsi. {isi}. " + ("Didukung untuk kedua model." if ok.all() else "Tidak didukung untuk semua model.")))
        return d

    def rq4(self):
        """All numbers use the first repeat of the split, so that the actual indicators and the placebos are evaluated on the same folds."""
        baris, titik = [], []
        for tahun in (2023, 2022):
            for m in (self.linear, self.pohon):
                v = [self.skor(self.tugas(tahun, m, "acak", fitur=f"plasebo_{i}", ulangan=1))["R2"] for i in range(self.cfg["uji"]["plasebo"])]
                kab = self.skor(self.tugas(tahun, m, "acak", fitur="kabkota"), 0)["R2"]
                asli = self.skor(self.tugas(tahun, m, "acak"), 0)["R2"]
                baris.append({"tahun": tahun, "model": m, "R2_kabkota_saja": kab, "R2_plasebo_rata2": np.mean(v), "R2_plasebo_min": min(v),
                              "R2_plasebo_maks": max(v), "R2_X_provinsi_asli": asli, "asli_tidak_melebihi_plasebo": bool(asli <= max(v))})
                titik += [{"tahun": tahun, "model": m, "ulangan": i, "R2": x} for i, x in enumerate(v)]
        d = self.simpan(pd.DataFrame(baris), "tabel4_rq4_plasebo", 4)
        self.titik_plasebo = self.simpan(pd.DataFrame(titik), "lampiran_plasebo_semua_ulangan", 4)
        for _, r in d[d.model == self.pohon].iterrows():
            self.catatan.append(("RQ4", r.tahun, f"R2 {self.pohon} dengan X provinsi asli {r.R2_X_provinsi_asli:.3f}, plasebo tertinggi {r.R2_plasebo_maks:.3f}. "
                                 + ("Didukung: X provinsi asli tidak melebihi plasebo." if r.asli_tidak_melebihi_plasebo else "Tidak didukung: X provinsi asli memberi tambahan di atas plasebo.")))
        return d

    # ---- sensitivity analyses
    def sensitivitas(self):
        lebar = dict(percobaan=self.cfg["sensitivitas"]["percobaan_tuning"], ruang="lebar")
        t = self.simpan(pd.DataFrame(self.uji_pasangan(2023, **lebar) + self.uji_pasangan(2022, **lebar)), "s1_tuning_30_percobaan")
        q = t[t.ukuran.str.startswith("Perubahan")]
        self.catatan.append(("Sensitivitas tuning", "2023 dan 2022", "RQ1 tahan." if (q.ci_lo > 0).all() else "RQ1 tidak tahan. Klaim RQ1 dilemahkan."))

        b = []
        for i in range(self.cfg["sensitivitas"]["jumlah_seed"]):
            s = {(m, k): self.skor(self.tugas(2023, m, k, seed=i, ulangan=1)) for m in (self.linear, self.pohon) for k in SKEMA}
            sel = {k: s[self.linear, k]["RMSE"] - s[self.pohon, k]["RMSE"] for k in SKEMA}
            b.append({"seed": i, **{f"R2 {m} {k}": v["R2"] for (m, k), v in s.items()}, "perubahan_selisih": sel["acak"] - sel["antarprovinsi"]})
        self.simpan(pd.DataFrame(b), "s2_sepuluh_seed", 4)

        b = [{"fitur": f, **r} for f in ("kabkota", "provinsi", "gabungan") for th in (2023, 2022) for r in self.uji_pasangan(th, fitur=f)]
        self.simpan(pd.DataFrame(b), "s3_level_prediktor_selisih")
        b = [{"fitur": f, "tahun": th, "model": m, "skema": s, **self.skor(self.tugas(th, m, s, fitur=f))}
             for f in ("kabkota", "provinsi", "gabungan") for th in (2023, 2022) for m in (self.linear, self.pohon) for s in SKEMA]
        self.simpan(pd.DataFrame(b), "s3_level_prediktor_skor")

        self.simpan(pd.DataFrame(self.uji_pasangan(2023, daerah="sama477") + self.uji_pasangan(2022, daerah="sama477")), "s4_daerah_sama_477")

        d = self.pelatih.tetangga().groupby(["model", "k", "provinsi"])["mse"].mean().unstack("provinsi")
        n = d.shape[1]
        a = np.random.default_rng(self.cfg["seed"]).integers(0, n, size=(self.cfg["uji"]["bootstrap"], n))
        b = []
        for (m, k), v in d.iterrows():
            lo, hi = np.percentile(np.sqrt(v.to_numpy()[a].mean(1)), [2.5, 97.5])
            b.append({"model": m, "kabkota_terlihat": k, "RMSE": np.sqrt(v.mean()), "ci_lo": lo, "ci_hi": hi, "jumlah_provinsi": n})
        self.kurva = self.simpan(pd.DataFrame(b), "s5_keterlihatan_provinsi")

    def eksploratif(self):
        """Districts below their prediction. Exploratory: this list is not a finding, and about 10% of the districts are always flagged."""
        t, alpha = self.pelatih.data["semua"][2023], self.cfg["eksploratif"]["alpha"]
        X, y, n = tabel_x(t, "kabkota", self.cfg), t.y, len(t.y)
        p = np.empty(n)
        for i in range(n):
            tr = np.arange(n) != i
            p[i] = latih("Mixed-effects", X[tr], y[tr], t.grup[tr], "acak")[0](X.iloc[[i]], t.grup[[i]])[0]
        q = np.sort(np.abs(y - p))[min(n, math.ceil((n + 1) * (1 - alpha))) - 1]
        d = t.df[["province", "district_bps", "stunting_pct", "stunting_ci_lo", "stunting_ci_hi"]].assign(
            prediksi=p, batas_bawah=p - q, batas_atas=p + q, selisih=y - p,
            status=np.select([y < p - q, y > p + q], ["lebih rendah", "lebih tinggi"], "sesuai prediksi"))
        return self.simpan(d, "lampiran_eksploratif_daerah")

    def hiperparameter(self):
        """Combination selected most often by tuning in the outer folds, and the range of selected values. Read from the saved training results."""
        seed_mlp, baris = self.cfg["model"]["seed_mlp"], []
        for tahun, daftar in {2023: [m for m in MODEL if buat_model(m, 0)[1]], 2022: [self.linear, self.pohon]}.items():
            for m in daftar:
                for s in SKEMA:
                    ts = [self.tugas(tahun, m, s, seed_model=i) for i in seed_mlp] if m == "MLP" else [self.tugas(tahun, m, s)]
                    pilihan = [p for t in ts for p in self.pelatih.ambil(t)[1]]
                    hitung = Counter(json.dumps(p, sort_keys=True) for p in pilihan)
                    kombinasi, kali = hitung.most_common(1)[0]
                    for h, v in json.loads(kombinasi).items():
                        semua = [p[h] for p in pilihan]
                        angka = all(isinstance(x, (int, float)) for x in semua)
                        baris.append({"tahun": tahun, "model": m, "skema": s, "hiperparameter": h.removeprefix("model__"),
                                      "nilai_kombinasi_tersering": "tanpa batas" if v is None else f"{v:.4g}" if isinstance(v, float) else str(v),
                                      "kali_dipilih": kali, "jumlah_tuning": len(pilihan), "kombinasi_berbeda": len(hitung),
                                      "nilai_min": f"{min(semua):.4g}" if angka else "", "nilai_maks": f"{max(semua):.4g}" if angka else ""})
        return self.simpan(pd.DataFrame(baris), "lampiran_hiperparameter_terpilih")

    # ---- figures
    def gambar_model(self, d):
        d = d[d.tahun == 2023].pivot(index="model", columns="skema", values="RMSE").loc[MODEL[::-1]]
        fig, ax = plt.subplots(figsize=(7.2, 4))
        yy = np.arange(len(d))
        ax.hlines(yy, d.min(axis=1), d.max(axis=1), color="#cfcfcf", lw=2)
        ax.scatter(d.acak, yy, s=50, color=BIRU, label="Random validation", zorder=3)
        ax.scatter(d.antarprovinsi, yy, s=50, color=ORANYE, marker="D", label="Between-province validation", zorder=3)
        ax.set_yticks(yy, d.index)
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("RMSE, 2023 (percentage points, lower is better)")
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=2)
        self.simpan_gambar(fig, "gambar1_rmse_model")

    def gambar_rq1(self, d):
        fig, axes = plt.subplots(1, 2, figsize=(9, 2.3), sharex=True, sharey=True)
        for ax, th in zip(axes, (2023, 2022)):
            q = d[d.tahun == th].iloc[::-1]
            yy = np.arange(3)
            ax.hlines(yy, q.ci_lo, q.ci_hi, color=BIRU, lw=2)
            ax.scatter(q.estimasi, yy, s=50, color=BIRU, zorder=3)
            for i, r in zip(yy, q.itertuples()):
                ax.text(r.estimasi, i + .18, f"{r.estimasi:.2f}", ha="center", color=TINTA, fontsize=8.5)
            ax.axvline(0, color=TINTA, lw=1)
            ax.set_title(str(th), loc="left", fontsize=10)
            ax.grid(axis="y", visible=False)
            ax.set_yticks(yy, ["Change in difference", "Difference, between-province", "Difference, random"])
            ax.set_ylim(-.5, 2.6)
        fig.supxlabel("RMSE of Ridge minus RMSE of XGBoost (95% CI). Positive difference: XGBoost is better", fontsize=9, color=TINTA2, y=-.08)
        self.simpan_gambar(fig, "gambar2_rq1_selisih")

    def gambar_rq4(self, d):
        fig, axes = plt.subplots(1, 2, figsize=(9, 2.8), sharex=True, sharey=True)
        rng, label = np.random.default_rng(0), ["District predictors only", "+ random numbers per province", "+ actual province predictors"]
        for ax, th in zip(axes, (2023, 2022)):
            for m, geser in ((self.linear, .15), (self.pohon, -.15)):
                r = d[(d.tahun == th) & (d.model == m)].iloc[0]
                v = self.titik_plasebo.query("tahun == @th and model == @m")["R2"].to_numpy()
                ax.scatter(v, 1 + geser + rng.uniform(-.05, .05, len(v)), s=10, color=WARNA[m], alpha=.35, lw=0)
                ax.scatter([r.R2_kabkota_saja, r.R2_plasebo_rata2, r.R2_X_provinsi_asli], np.array([2, 1, 0]) + geser, s=50, color=WARNA[m],
                           marker="D" if m == self.linear else "o", edgecolor="white", label=m, zorder=3)
            ax.set_title(str(th), loc="left", fontsize=10)
            ax.grid(axis="y", visible=False)
            ax.set_yticks([2, 1, 0], label)
            ax.set_xlabel("R2, random validation")
        axes[1].legend(loc="upper left", bbox_to_anchor=(1, 1))
        self.simpan_gambar(fig, "gambar3_rq4_plasebo")

    def gambar_tetangga(self):
        fig, ax = plt.subplots(figsize=(7.2, 3.8))
        gaya = {"Province mean": (ABU, "s"), "Ridge": (ORANYE, "D"), "XGBoost": (BIRU, "o"), "Mixed-effects": ("#1a9e78", "^")}
        for m, (c, mk) in gaya.items():
            q = self.kurva[self.kurva.model == m]
            ax.plot(range(len(q)), q.RMSE, color=c, marker=mk, lw=2, ms=6, mec="white", label=m)
        ax.set_xticks(range(len(q)), q.kabkota_terlihat)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Number of districts from the test province used in training")
        ax.set_ylabel("RMSE (percentage points)")
        ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.5, 1))
        self.simpan_gambar(fig, "gambar4_keterlihatan_provinsi")

    # ---- check against the notebooks
    def cek_acuan(self):
        """Section 8 of the protocol: RMSE and R2 must match the notebooks, with a maximum difference of 0.001."""
        a, baris = pd.read_csv(AKAR / "configs" / "acuan_notebook.csv"), []
        for r in a.itertuples():
            t = self.tugas(r.tahun, r.model, r.skema, fitur=r.fitur, ulangan=int(r.ulangan))
            baris.append({**r._asdict(), "nilai_script": self.skor(t)[r.metrik]})
        d = pd.DataFrame(baris).drop(columns="Index")
        d["selisih"] = (d.nilai_script - d.nilai_notebook).abs()
        # Some reference values were saved by the notebooks with 3 or 4 decimals, so rounding is allowed for.
        d["sama"] = d.selisih <= 0.001 + 0.5 * 10.0 ** -d.desimal
        self.simpan(d, "cek_terhadap_notebook", 5)
        return int(d.sama.sum()), len(d)


def jalankan(cfg, pelatih, folder, info, cepat=False):
    n = Penilai(cfg, pelatih, folder)
    d1, d2 = n.hasil_model(), n.rq1()
    n.rq2()
    d4 = n.rq4()
    n.sensitivitas()
    n.eksploratif()
    n.hiperparameter()
    n.gambar_model(d1)
    n.gambar_rq1(d2)
    n.gambar_rq4(d4)
    n.gambar_tetangga()
    baris = ["# Ringkasan hasil (dibuat otomatis oleh run.py)", ""]
    if cepat:
        baris += ["**MODE CEPAT. Hanya untuk mengecek kode, jangan dipakai di paper.**", ""]
    else:
        sama, total = n.cek_acuan()
        baris += [f"**Cek terhadap notebook:** {sama} dari {total} angka sama (batas 0,001). "
                  + ("Angka boleh dipakai." if sama == total else "ADA YANG BERBEDA. Cari sebabnya sebelum angka dipakai, lihat tables/cek_terhadap_notebook.csv."), ""]
    baris += [f"Data: {info['file']}, MD5 {info['md5']}. Versi library ada di lingkungan.json.", "",
              "Keputusan di bawah mengikuti aturan bagian 6 dan 7 `configs/protokol.md`.", "", "| RQ | Data | Hasil |", "|---|---|---|"]
    baris += [f"| {a} | {b} | {c} |" for a, b, c in n.catatan]
    (folder / "ringkasan_hasil.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    return "\n".join(baris)
