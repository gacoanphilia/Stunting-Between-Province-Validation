"""Builds every table, figure and RQ decision from the predictions saved by scripts/train.py."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.metrics import mean_absolute_error, r2_score

from .preprocess import ROOT, x_table
from .train import MODEL, Task, list_tasks, fit_model
from .validation import SCHEMES, ProvinceBootstrap, akar, squared_error, holm

BLUE, ORANGE, GREY, INK, INK2 = "#2a78d6", "#eb6834", "#8a8a8a", "#191919", "#666666"
COLORS = {"Ridge": ORANGE, "XGBoost": BLUE}
plt.rcParams.update({"savefig.dpi": 300, "font.size": 9.5, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK, "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": .7, "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


class Evaluator:
    def __init__(self, cfg, trainer, folder):
        self.cfg, self.trainer = cfg, trainer
        self.tables, self.figures = folder / "tables", folder / "figures"
        for f in (self.tables, self.figures):
            f.mkdir(parents=True, exist_ok=True)
        self.common = dict(seed=cfg["seed"], repeats=cfg["validation"]["repeats"], trials=cfg["model"]["trials"])
        self.linear, self.tree = cfg["model"]["pair"]
        self.notes, self._boot = [], {}

    # ---- helpers
    def task(self, year, model, scheme, **k):
        return Task(year, model, scheme, **{**self.common, **k})

    def oof(self, t):
        return self.trainer.fetch(t)[0]

    def sq_error(self, t):
        return squared_error(self.oof(t), self.trainer.year(t).y)

    def boot(self, t):
        k = (t.districts, t.year)
        if k not in self._boot:
            self._boot[k] = ProvinceBootstrap(self.trainer.year(t).group, self.cfg["inference"]["bootstrap"], self.cfg["seed"])
        return self._boot[k]

    def score(self, t, repeats=None):
        y, o = self.trainer.year(t).y, self.oof(t)
        o = o if repeats is None else o[repeats:repeats + 1]
        return {"RMSE": np.mean([akar((p - y) ** 2) for p in o]), "MAE": np.mean([mean_absolute_error(y, p) for p in o]),
                "R2": np.mean([r2_score(y, p) for p in o])}

    def save(self, d, name, decimals=3):
        d.round(decimals).to_csv(self.tables / f"{name}.csv", index=False, encoding="utf-8-sig")
        return d

    def save_figure(self, fig, name):
        for e in ("png", "pdf"):
            fig.savefig(self.figures / f"{name}.{e}", bbox_inches="tight")
        plt.close(fig)

    def pair_test(self, year, **k):
        """RMSE gap linear - tree under each scheme, and its change. Positive = the tree model is better."""
        t = {(m, s): self.task(year, m, s, **k) for m in (self.linear, self.tree) for s in SCHEMES}
        e, b = {i: self.sq_error(j) for i, j in t.items()}, self.boot(t[self.linear, "random"])
        a, l = ((e[self.linear, s], e[self.tree, s]) for s in ("random", "lopo"))
        return [{"year": year, "measure": "Gap, random CV", **b.difference(*a)},
                {"year": year, "measure": "Gap, leave-one-province-out CV", **b.difference(*l)},
                {"year": year, "measure": "Change in gap (random - leave-one-province-out)", **b.gap_change(*a, *l)}]

    # ---- main tables
    def model_results(self):
        """RQ3: every model against the mean baseline."""
        mlp_seeds, rows, tested = self.cfg["model"]["mlp_seeds"], [], []
        for year, listing in {2023: MODEL, 2022: ["Mean", "Province mean", self.linear, self.tree]}.items():
            for s in SCHEMES:
                part = []
                for m in listing:
                    ts = [self.task(year, m, s, seed_model=i) for i in mlp_seeds] if m == "MLP" else [self.task(year, m, s)]
                    sk = pd.DataFrame([self.score(t) for t in ts])
                    e, e0, b = np.mean([self.sq_error(t) for t in ts], 0), self.sq_error(self.task(year, "Mean", s)), self.boot(ts[0])
                    c = b.ci_rmse(e)
                    r = {"year": year, "scheme": s, "model": m, **sk.mean().to_dict(), "RMSE_ci_lo": c["ci_lo"], "RMSE_ci_hi": c["ci_hi"],
                         "RMSE_sd_seed": sk["RMSE"].std() if len(ts) > 1 else np.nan}
                    if m != "Mean":
                        r |= {f"improvement_{k}": v for k, v in b.difference(e0, e).items()}
                        # Under LOPO the province mean is almost the overall mean, so it is left out of the secondary test (as in the notebook).
                        if not (m == "Province mean" and s == "lopo"):
                            r["p_wilcoxon"] = wilcoxon(b.rmse_by_province(e0) - b.rmse_by_province(e)).pvalue
                            part.append(r)
                    rows.append(r)
                for r, p in zip(part, holm([r["p_wilcoxon"] for r in part])):
                    r["p_wilcoxon_holm"] = p
        d = self.save(pd.DataFrame(rows), "table1_model_results", 4)
        for year in (2023, 2022):
            q = d[(d.year == year) & (d.scheme == "lopo") & ~d.model.isin(["Mean", "Province mean"])]
            clear = q[q.improvement_ci_lo > 0].model.tolist()
            unclear = q[~(q.improvement_ci_lo > 0)].model.tolist()
            self.notes.append(("RQ3", year, f"Leave-one-province-out. Clearly better than Mean: {', '.join(clear) or 'none'}. "
                                               f"Not clearly better: {', '.join(unclear) or 'none'}."))
        return d

    def rq1(self):
        d = self.save(pd.DataFrame(self.pair_test(2023) + self.pair_test(2022)), "table2_rq1_ridge_xgboost_gap")
        for year, r in d[d.measure.str.startswith("Change")].set_index("year").iterrows():
            self.notes.append(("RQ1", year, f"Change in gap {r.estimate:.2f} (CI {r.ci_lo:.2f} to {r.ci_hi:.2f}). "
                                 + ("Supported." if r.ci_lo > 0 else "No clear evidence yet.")))
        return d

    def rq2(self):
        rows = []
        for year in (2023, 2022):
            for m in (self.linear, self.tree):
                for s in SCHEMES:
                    a, b = self.task(year, m, s), self.task(year, m, s, features="leaky")
                    rows.append({"year": year, "model": m, "scheme": s, "R2_without_leaky": self.score(a)["R2"], "R2_with_leaky": self.score(b)["R2"],
                                  **{f"RMSE_reduction_{k}": v for k, v in self.boot(a).difference(self.sq_error(a), self.sq_error(b)).items()}})
        d = self.save(pd.DataFrame(rows), "table3_rq2_leakage")
        for year in (2023, 2022):
            q = d[(d.year == year) & (d.scheme == "lopo")].set_index("model")
            ok = q.RMSE_reduction_ci_lo > 0
            content = "; ".join(f"{m}: {r.RMSE_reduction_estimate:.2f} (CI {r.RMSE_reduction_ci_lo:.2f} to {r.RMSE_reduction_ci_hi:.2f})" for m, r in q.iterrows())
            self.notes.append(("RQ2", year, f"RMSE reduction under leave-one-province-out. {content}. " + ("Supported for both models." if ok.all() else "Not supported for every model.")))
        return d

    def rq4(self):
        """All values use the first split repeat, so real and placebo predictors are scored on the same folds."""
        rows, point = [], []
        for year in (2023, 2022):
            for m in (self.linear, self.tree):
                v = [self.score(self.task(year, m, "random", features=f"placebo_{i}", repeats=1))["R2"] for i in range(self.cfg["inference"]["placebo"])]
                kab = self.score(self.task(year, m, "random", features="district"), 0)["R2"]
                real = self.score(self.task(year, m, "random"), 0)["R2"]
                rows.append({"year": year, "model": m, "R2_district_only": kab, "R2_placebo_mean": np.mean(v), "R2_placebo_min": min(v),
                              "R2_placebo_max": max(v), "R2_real_province_X": real, "real_not_above_placebo": bool(real <= max(v))})
                point += [{"year": year, "model": m, "repeats": i, "R2": x} for i, x in enumerate(v)]
        d = self.save(pd.DataFrame(rows), "table4_rq4_placebo", 4)
        self.placebo_points = self.save(pd.DataFrame(point), "appendix_placebo_all_draws", 4)
        for _, r in d[d.model == self.tree].iterrows():
            self.notes.append(("RQ4", r.year, f"R2 {self.tree} with real province predictors {r.R2_real_province_X:.3f}, highest placebo {r.R2_placebo_max:.3f}. "
                                 + ("Supported: real province predictors do not exceed the placebo." if r.real_not_above_placebo else "Not supported: real province predictors add skill beyond the placebo.")))
        return d

    # ---- sensitivity
    def sensitivity(self):
        wide = dict(trials=self.cfg["sensitivity"]["tuning_trials"], space="wide")
        t = self.save(pd.DataFrame(self.pair_test(2023, **wide) + self.pair_test(2022, **wide)), "s1_tuning_30_trials")
        q = t[t.measure.str.startswith("Change")]
        self.notes.append(("Tuning sensitivity", "2023 and 2022", "RQ1 is robust." if (q.ci_lo > 0).all() else "RQ1 is not robust. The RQ1 claim is weakened."))

        b = []
        for i in range(self.cfg["sensitivity"]["n_seeds"]):
            s = {(m, k): self.score(self.task(2023, m, k, seed=i, repeats=1)) for m in (self.linear, self.tree) for k in SCHEMES}
            sel = {k: s[self.linear, k]["RMSE"] - s[self.tree, k]["RMSE"] for k in SCHEMES}
            b.append({"seed": i, **{f"R2 {m} {k}": v["R2"] for (m, k), v in s.items()}, "change_in_gap": sel["random"] - sel["lopo"]})
        self.save(pd.DataFrame(b), "s2_ten_seeds", 4)

        b = [{"features": f, **r} for f in ("district", "province", "combined") for yr in (2023, 2022) for r in self.pair_test(yr, features=f)]
        self.save(pd.DataFrame(b), "s3_predictor_level_gap")
        b = [{"features": f, "year": yr, "model": m, "scheme": s, **self.score(self.task(yr, m, s, features=f))}
             for f in ("district", "province", "combined") for yr in (2023, 2022) for m in (self.linear, self.tree) for s in SCHEMES]
        self.save(pd.DataFrame(b), "s3_predictor_level_scores")

        self.save(pd.DataFrame(self.pair_test(2023, districts="common477") + self.pair_test(2022, districts="common477")), "s4_common_477_districts")

        d = self.trainer.neighbours().groupby(["model", "k", "province"])["mse"].mean().unstack("province")
        n = d.shape[1]
        a = np.random.default_rng(self.cfg["seed"]).integers(0, n, size=(self.cfg["inference"]["bootstrap"], n))
        b = []
        for (m, k), v in d.iterrows():
            lo, hi = np.percentile(np.sqrt(v.to_numpy()[a].mean(1)), [2.5, 97.5])
            b.append({"model": m, "districts_seen": k, "RMSE": np.sqrt(v.mean()), "ci_lo": lo, "ci_hi": hi, "n_provinces": n})
        self.curve = self.save(pd.DataFrame(b), "s5_province_visibility")

    def exploratory(self):
        """Districts below prediction. Exploratory: this list is not a finding, about 10% of districts are always flagged."""
        t, alpha = self.trainer.data["all"][2023], self.cfg["exploratory"]["alpha"]
        X, y, n = x_table(t, "district", self.cfg), t.y, len(t.y)
        p = np.empty(n)
        for i in range(n):
            tr = np.arange(n) != i
            p[i] = fit_model("Mixed-effects", X[tr], y[tr], t.group[tr], "random")[0](X.iloc[[i]], t.group[[i]])[0]
        q = np.sort(np.abs(y - p))[min(n, math.ceil((n + 1) * (1 - alpha))) - 1]
        d = t.df[["province", "district_bps", "stunting_pct", "stunting_ci_lo", "stunting_ci_hi"]].assign(
            prediction=p, lower_bound=p - q, upper_bound=p + q, difference=y - p,
            status=np.select([y < p - q, y > p + q], ["lower", "higher"], "as predicted"))
        return self.save(d, "appendix_exploratory_districts")

    # ---- figures
    def fig_models(self, d):
        d = d[d.year == 2023].pivot(index="model", columns="scheme", values="RMSE").loc[MODEL[::-1]]
        fig, ax = plt.subplots(figsize=(7.2, 4))
        yy = np.arange(len(d))
        ax.hlines(yy, d.min(axis=1), d.max(axis=1), color="#cfcfcf", lw=2)
        ax.scatter(d.random, yy, s=50, color=BLUE, label="Random CV", zorder=3)
        ax.scatter(d.lopo, yy, s=50, color=ORANGE, marker="D", label="Leave-one-province-out CV", zorder=3)
        ax.set_yticks(yy, d.index)
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("RMSE, 2023 (percentage points, lower is better)")
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=2)
        self.save_figure(fig, "fig_rq3_model_rmse")

    def fig_rq1(self, d):
        fig, axes = plt.subplots(1, 2, figsize=(9, 2.3), sharex=True, sharey=True)
        for ax, yr in zip(axes, (2023, 2022)):
            q = d[d.year == yr].iloc[::-1]
            yy = np.arange(3)
            ax.hlines(yy, q.ci_lo, q.ci_hi, color=BLUE, lw=2)
            ax.scatter(q.estimate, yy, s=50, color=BLUE, zorder=3)
            for i, r in zip(yy, q.itertuples()):
                ax.text(r.estimate, i + .18, f"{r.estimate:.2f}", ha="center", color=INK, fontsize=8.5)
            ax.axvline(0, color=INK, lw=1)
            ax.set_title(str(yr), loc="left", fontsize=10)
            ax.grid(axis="y", visible=False)
            ax.set_yticks(yy, ["Change in gap", "Gap, leave-one-province-out", "Gap, random CV"])
            ax.set_ylim(-.5, 2.6)
        fig.supxlabel("RMSE of Ridge minus RMSE of XGBoost (95% CI). Positive: XGBoost is better", fontsize=9, color=INK2, y=-.08)
        self.save_figure(fig, "fig_rq1_gap")

    def fig_rq4(self, d):
        fig, axes = plt.subplots(1, 2, figsize=(9, 2.8), sharex=True, sharey=True)
        rng, label = np.random.default_rng(0), ["District predictors only", "+ random numbers per province", "+ real province predictors"]
        for ax, yr in zip(axes, (2023, 2022)):
            for m, shift in ((self.linear, .15), (self.tree, -.15)):
                r = d[(d.year == yr) & (d.model == m)].iloc[0]
                v = self.placebo_points.query("year == @yr and model == @m")["R2"].to_numpy()
                ax.scatter(v, 1 + shift + rng.uniform(-.05, .05, len(v)), s=10, color=COLORS[m], alpha=.35, lw=0)
                ax.scatter([r.R2_district_only, r.R2_placebo_mean, r.R2_real_province_X], np.array([2, 1, 0]) + shift, s=50, color=COLORS[m],
                           marker="D" if m == self.linear else "o", edgecolor="white", label=m, zorder=3)
            ax.set_title(str(yr), loc="left", fontsize=10)
            ax.grid(axis="y", visible=False)
            ax.set_yticks([2, 1, 0], label)
            ax.set_xlabel("R2, random CV")
        axes[1].legend(loc="upper left", bbox_to_anchor=(1, 1))
        self.save_figure(fig, "fig_rq4_placebo")

    def fig_neighbours(self):
        fig, ax = plt.subplots(figsize=(7.2, 3.8))
        styles = {"Province mean": (GREY, "s"), "Ridge": (ORANGE, "D"), "XGBoost": (BLUE, "o"), "Mixed-effects": ("#1a9e78", "^")}
        for m, (c, mk) in styles.items():
            q = self.curve[self.curve.model == m]
            ax.plot(range(len(q)), q.RMSE, color=c, marker=mk, lw=2, ms=6, mec="white", label=m)
        ax.set_xticks(range(len(q)), q.districts_seen)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Districts of the test province included in training")
        ax.set_ylabel("RMSE (percentage points)")
        ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.5, 1))
        self.save_figure(fig, "fig_s5_province_visibility")

    # ---- check against the notebooks
    def check_reference(self):
        """Protocol section 8: RMSE and R2 must equal the notebook values, tolerance 0.001."""
        a, rows = pd.read_csv(ROOT / "configs" / "notebook_reference.csv"), []
        for r in a.itertuples():
            t = self.task(r.year, r.model, r.scheme, features=r.features, repeats=int(r.repeats))
            rows.append({**r._asdict(), "script_value": self.score(t)[r.metric]})
        d = pd.DataFrame(rows).drop(columns="Index")
        d["difference"] = (d.script_value - d.notebook_value).abs()
        # Some reference values were stored with 3 or 4 decimals, hence the rounding allowance.
        d["same"] = d.difference <= 0.001 + 0.5 * 10.0 ** -d.decimals
        self.save(d, "check_against_notebook", 5)
        return int(d.same.sum()), len(d)


def run(cfg, trainer, folder, info, fast=False):
    n = Evaluator(cfg, trainer, folder)
    d1, d2 = n.model_results(), n.rq1()
    n.rq2()
    d4 = n.rq4()
    n.sensitivity()
    n.exploratory()
    n.fig_models(d1)
    n.fig_rq1(d2)
    n.fig_rq4(d4)
    n.fig_neighbours()
    rows = ["# Results summary (generated by run.py)", ""]
    if fast:
        rows += ["**FAST MODE. Only for checking the code, do not use in the paper.**", ""]
    else:
        same, total = n.check_reference()
        rows += [f"**Check against the notebooks:** {same} of {total} values match (tolerance 0.001). "
                  + ("The numbers can be used." if same == total else "SOME VALUES DIFFER. Find the cause before using any number, see tables/check_against_notebook.csv."), ""]
    rows += [f"Data: {info['file']}, MD5 {info['md5']}. Library versions are in environment.json.", "",
              "Decisions follow sections 6 and 7 of `configs/protokol.md`.", "", "| RQ | Data | Result |", "|---|---|---|"]
    rows += [f"| {a} | {b} | {c} |" for a, b, c in n.notes]
    (folder / "results_summary.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return "\n".join(rows)
