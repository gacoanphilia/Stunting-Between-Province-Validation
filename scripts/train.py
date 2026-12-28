"""Models, tuning and out-of-fold predictions.

Each task is saved in data/processed/oof/. If a session is interrupted, run again: finished tasks are skipped."""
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

from .preprocess import common_districts, x_table
from .validation import SCHEMES, inner_folds, outer_folds

os.environ.setdefault("PYTHONWARNINGS", "ignore")
MODEL = ["Mean", "Province mean", "Linear", "Mixed-effects", "Ridge", "Lasso", "SVR", "Random Forest", "XGBoost", "MLP"]


# ---------------------------------------------------------------- model
class RandomIntercept(BaseEstimator, RegressorMixin):
    """y = b0 + Xb + u_province + e. The variance ratio is chosen by REML.
    Provinces that are not in the training data get u = 0."""
    uses_groups = True

    def __init__(self, use_x=True):
        self.use_x = use_x

    def _design(self, X):
        ones_col = np.ones((len(X), 1))
        return np.hstack([ones_col, np.asarray(X, float)]) if self.use_x else ones_col

    def fit(self, X, y, g):
        A, y = self._design(X), np.asarray(y, float)
        name, gi = np.unique(np.asarray(g), return_inverse=True)
        n, p, ng = len(y), A.shape[1], np.bincount(gi)
        SA = np.stack([np.bincount(gi, A[:, j]) for j in range(p)], 1)
        Sy = np.bincount(gi, y)
        AA, Ay, yy = A.T @ A, A.T @ y, y @ y

        def solve_beta(lam):
            c = lam / (1 + lam * ng)
            P, q = AA - SA.T @ (c[:, None] * SA), Ay - SA.T @ (c * Sy)
            b = np.linalg.solve(P, q)
            return b, P, (yy - c @ Sy ** 2) - q @ b

        def nll(t):
            lam = np.exp(t)
            _, P, rss = solve_beta(lam)
            return (n - p) * np.log(rss) + np.log1p(lam * ng).sum() + np.linalg.slogdet(P)[1]

        lam = np.exp(minimize_scalar(nll, bounds=(-10, 6), method="bounded").x)
        self.beta_ = solve_beta(lam)[0]
        self.u_ = dict(zip(name, lam * (Sy - SA @ self.beta_) / (1 + lam * ng)))
        return self

    def predict(self, X, g):
        return self._design(X) @ self.beta_ + np.array([self.u_.get(k, 0.0) for k in np.asarray(g)])


class MLP(BaseEstimator, RegressorMixin):
    """Small MLP on CPU with early stopping. Its validation data come from the training data."""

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
        layers, d = [], X.shape[1]
        for h in self.hidden:
            layers += [nn.Linear(d, h), nn.ReLU()]
            d = h
        self.model_ = nn.Sequential(*layers, nn.Linear(d, 1))
        opt = optim.Adam(self.model_.parameters(), lr=self.lr, weight_decay=self.weight_decay)
        best, saved, waited = np.inf, None, 0
        for _ in range(self.epochs):
            for b in ti[torch.randperm(len(ti))].split(self.batch_size):
                loss = ((self.model_(X[b]) - y[b]) ** 2).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
            with torch.no_grad():
                v = ((self.model_(X[vi]) - y[vi]) ** 2).mean().item()
            if v < best - 1e-5:
                best, waited = v, 0
                saved = {k: t.clone() for k, t in self.model_.state_dict().items()}
            else:
                waited += 1
                if waited >= self.patience:
                    break
        self.model_.load_state_dict(saved)
        return self

    def predict(self, X):
        import torch
        with torch.no_grad():
            p = self.model_(torch.as_tensor(np.asarray(X), dtype=torch.float32)).numpy().ravel()
        return p * self.sy_ + self.my_


def make_model(name, seed, space="main"):
    """Model and search space, protocol section 4. space='wide' is only for the tuning sensitivity test."""
    tree = [25, 50, 100, 200, 400, 600] if space == "wide" else [100, 200, 400, 600]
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
                            {"model__n_estimators": tree, "model__max_depth": [1, 2, 3, 4],
                             "model__learning_rate": loguniform(0.01, 0.2), "model__reg_lambda": loguniform(0.1, 30)}),
        "MLP": lambda: (MLP(random_state=seed), {"model__hidden": [(16,), (32, 16), (64, 32)],
                                                 "model__weight_decay": loguniform(1e-5, 1e-1), "model__lr": loguniform(3e-4, 1e-2)}),
    }[name]()


def make_pipe(est):
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()), ("model", est)])


def fit_model(name, X, y, g, scheme, seed=42, seed_model=None, trials=8, space="main", params=None):
    """Fit one model on training data only. Returns a prediction function and the chosen parameters."""
    est, search_space = make_model(name, seed if seed_model is None else seed_model, space)
    if getattr(est, "uses_groups", False):
        prep = Pipeline(make_pipe(None).steps[:2]).fit(X)
        m = clone(est).fit(prep.transform(X), y, g)
        return (lambda Xn, gn: m.predict(prep.transform(Xn), gn)), {}
    p = make_pipe(est)
    if params is not None:
        p.set_params(**params).fit(X, y)
        return (lambda Xn, gn: p.predict(Xn)), params
    if not search_space:
        p.fit(X, y)
        return (lambda Xn, gn: p.predict(Xn)), {}
    s = RandomizedSearchCV(p, search_space, n_iter=trials, cv=inner_folds(scheme, seed), random_state=seed,
                           scoring="neg_root_mean_squared_error", n_jobs=1)
    s.fit(X, y, groups=g if scheme == "lopo" else None)
    return (lambda Xn, gn: s.best_estimator_.predict(Xn)), s.best_params_


# ---------------------------------------------------------------- tasks
@dataclass(frozen=True)
class Task:
    year: int
    model: str
    scheme: str
    features: str = "combined"
    districts: str = "all"       # or "common477"
    seed: int = 42              # folds, tuning and model
    seed_model: int | None = None  # MLP only: initialisation and validation data
    repeats: int = 3
    trials: int = 8
    space: str = "main"

    @property
    def name(self):
        a = asdict(self)
        return "__".join(str(v).replace(" ", "-") for v in a.values() if v is not None)


def list_tasks(cfg):
    """Every task the paper needs, grouped by stage."""
    v, m, s = cfg["validation"], cfg["model"], cfg["sensitivity"]
    common = dict(seed=cfg["seed"], repeats=v["repeats"], trials=m["trials"])
    pair, sk, yr = m["pair"], list(SCHEMES), [2023, 2022]
    t = {}
    t["main"] = [Task(2023, n, k, **common) for n in MODEL if n != "MLP" for k in sk]
    t["main"] += [Task(2022, n, k, **common) for n in ["Mean", "Province mean", *pair] for k in sk]
    t["leaky"] = [Task(y, n, k, "leaky", **common) for y in yr for n in pair for k in sk]
    t["level"] = [Task(y, n, k, f, **common) for y in yr for f in ["district", "province"] for n in pair for k in sk]
    t["placebo"] = [Task(y, n, "random", f"placebo_{i}", **{**common, "repeats": 1})
                    for y in yr for n in pair for i in range(cfg["inference"]["placebo"])]
    t["common477"] = [Task(y, n, k, districts="common477", **common) for y in yr for n in pair for k in sk]
    t["seed"] = [Task(2023, n, k, **{**common, "seed": i, "repeats": 1}) for i in range(s["n_seeds"]) for n in pair for k in sk]
    t["tuning"] = [Task(y, n, k, space="wide", **{**common, "trials": s["tuning_trials"]}) for y in yr for n in pair for k in sk]
    t["mlp"] = [Task(2023, "MLP", k, seed_model=i, **common) for i in m["mlp_seeds"] for k in sk]
    return t


class Trainer:
    """Runs tasks and stores their predictions."""

    def __init__(self, cfg, data, info, folder):
        self.cfg, self.md5, self.folder = cfg, info["md5"], folder
        self.data = {"all": data, "common477": common_districts(data, cfg)}
        folder.mkdir(parents=True, exist_ok=True)

    def year(self, task):
        return self.data[task.districts][task.year]

    def _fingerprint(self, content):
        """Saved results are reused only if data, settings and model code are unchanged."""
        codes = "".join(Path(__file__).with_name(f).read_text(encoding="utf-8") for f in ("train.py", "validation.py", "preprocess.py"))
        return hashlib.md5(json.dumps([content, self.md5, self.cfg, codes], sort_keys=True).encode()).hexdigest()

    def fetch(self, task):
        p, fingerprint = self.folder / f"{task.name}.npz", self._fingerprint(asdict(task))
        if p.exists():
            z = np.load(p)
            if str(z["fingerprint"]) == fingerprint:
                return z["oof"], json.loads(str(z["params"]))
        raise LookupError(f"The result '{task.name}' is missing. Run the training stage first.")

    def run(self, task):
        try:
            return self.fetch(task)
        except LookupError:
            pass
        t, n_folds = self.year(task), self.cfg["validation"]["folds"]
        X = x_table(t, task.features, self.cfg)
        reps = outer_folds(task.scheme, len(t.y), t.group, task.seed, n_folds, task.repeats)
        results = Parallel(n_jobs=-1)(delayed(_one_fold)(task, X, t.y, t.group, tr, te) for r in reps for tr, te in r)
        oof, params, k = np.full((len(reps), len(t.y)), np.nan), [], 0
        for i, r in enumerate(reps):
            for _, te in r:
                oof[i, te], p = results[k]
                params.append(p)
                k += 1
        assert not np.isnan(oof).any(), "Some districts were never in the test data"
        np.savez_compressed(self.folder / f"{task.name}.npz", oof=oof, params=json.dumps(params, default=_to_json),
                            fingerprint=self._fingerprint(asdict(task)))
        return oof, params

    def neighbours(self):
        """Province visibility curve (sensitivity). Hyperparameters come from the leave-one-province-out tuning,
        so the test province does not influence them."""
        p, s = self.folder / "neighbours.csv", self.cfg["sensitivity"]
        stamp = self.folder / "neighbours.fingerprint"
        fingerprint = self._fingerprint("neighbours")
        if p.exists() and stamp.exists() and stamp.read_text() == fingerprint:
            return pd.read_csv(p)
        t = self.data["all"][2023]
        X = x_table(t, "combined", self.cfg)
        codes, name = pd.factorize(t.group, sort=True)
        eligible = [i for i in range(len(name)) if (codes == i).sum() >= s["min_districts"]]
        common = dict(seed=self.cfg["seed"], repeats=self.cfg["validation"]["repeats"], trials=self.cfg["model"]["trials"])
        par = {n: self.run(Task(2023, n, "lopo", **common))[1] for n in self.cfg["model"]["pair"]}
        results = Parallel(n_jobs=-1)(delayed(_one_neighbour_curve)(n, gi, r, X, t.y, t.group, codes, s["neighbours"], par.get(n, {gi: None})[gi])
                                    for n in ["Province mean", "Ridge", "XGBoost", "Mixed-effects"] for gi in eligible
                                    for r in range(s["neighbour_repeats"]))
        d = pd.DataFrame([b for h in results for b in h], columns=["model", "province", "repeats", "k", "mse"])
        d["province"] = name[d["province"]]
        d.to_csv(p, index=False)
        stamp.write_text(fingerprint)
        return d


def _to_json(o):
    return o.item() if hasattr(o, "item") else list(o)


def _one_fold(task, X, y, g, tr, te):
    warnings.filterwarnings("ignore")
    f, params = fit_model(task.model, X.iloc[tr], y[tr], g[tr], task.scheme, task.seed, task.seed_model, task.trials, task.space)
    return f(X.iloc[te], g[te]), params


def _one_neighbour_curve(name, gi, r, X, y, g, codes, ks, params):
    warnings.filterwarnings("ignore")
    idx = np.random.default_rng(10_000 * r + gi).permutation(np.where(codes == gi)[0])
    pool, te, others, out = idx[:8], idx[8:], np.where(codes != gi)[0], []
    for k in ks:
        tr = np.concatenate([others, pool[:k]])
        f, _ = fit_model(name, X.iloc[tr], y[tr], g[tr], "lopo", params=params)
        out.append((name, gi, r, k, float(((f(X.iloc[te], g[te]) - y[te]) ** 2).mean())))
    return out


def run_stages(trainer, stages):
    t0, full = time.time(), list_tasks(trainer.cfg)
    for name in stages:
        if name == "neighbours":
            trainer.neighbours()
            print(f"[{(time.time() - t0) / 60:6.1f} min] neighbours done", flush=True)
            continue
        for i, task in enumerate(full[name], 1):
            trainer.run(task)
            print(f"[{(time.time() - t0) / 60:6.1f} min] {name} {i}/{len(full[name])}: {task.name}", flush=True)


STAGES = ["main", "leaky", "placebo", "level", "common477", "seed", "neighbours", "tuning", "mlp"]
