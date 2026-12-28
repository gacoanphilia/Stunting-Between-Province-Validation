"""Data splits and uncertainty."""
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, KFold, LeaveOneGroupOut, RepeatedKFold

SCHEMES = {"random": "Random CV", "lopo": "Leave-one-province-out CV"}


def outer_folds(scheme, n, group, seed, folds, repeats):
    """List of repeats. Each repeat holds (train, test) pairs that cover every district once."""
    empty = np.zeros(n)
    if scheme == "lopo":
        return [list(LeaveOneGroupOut().split(empty, groups=group))]
    s = list(RepeatedKFold(n_splits=folds, n_repeats=repeats, random_state=seed).split(empty))
    return [s[i:i + folds] for i in range(0, len(s), folds)]


def inner_folds(scheme, seed):
    """Tuning folds, made from training data only."""
    return GroupKFold(5) if scheme == "lopo" else KFold(5, shuffle=True, random_state=seed)


def squared_error(oof, y):
    """Squared error per district, averaged over repeats."""
    return ((np.atleast_2d(oof) - y) ** 2).mean(0)


def akar(e):
    return float(np.sqrt(e.mean()))


def summarise(point, draws):
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"estimate": float(point), "ci_lo": float(lo), "ci_hi": float(hi)}


class ProvinceBootstrap:
    """Cluster bootstrap: provinces are resampled, not districts. Models are not refitted."""

    def __init__(self, group, n_boot, seed):
        self.codes, name = pd.factorize(group)
        self.counts, g = np.bincount(self.codes), len(name)
        self.b = np.random.default_rng(seed).multinomial(g, np.ones(g) / g, size=n_boot)

    def rmse(self, e):
        return np.sqrt((self.b @ np.bincount(self.codes, e)) / (self.b @ self.counts))

    def ci_rmse(self, e):
        return summarise(akar(e), self.rmse(e))

    def difference(self, a, b):
        """RMSE(a) - RMSE(b). Positive means b is better."""
        return summarise(akar(a) - akar(b), self.rmse(a) - self.rmse(b))

    def gap_change(self, a1, b1, a2, b2):
        """Gap under scheme 1 minus gap under scheme 2."""
        return summarise((akar(a1) - akar(b1)) - (akar(a2) - akar(b2)),
                       (self.rmse(a1) - self.rmse(b1)) - (self.rmse(a2) - self.rmse(b2)))

    def rmse_by_province(self, e):
        return np.sqrt(np.bincount(self.codes, e) / self.counts)


def holm(p):
    p = np.asarray(p, float)
    o, a = np.argsort(p), np.empty(len(p))
    a[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return a
