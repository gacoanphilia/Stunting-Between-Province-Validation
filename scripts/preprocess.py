"""Reads and checks the final dataset. Nothing here learns from the data:
imputation, scaling and tuning live inside the Pipeline (scripts/train.py) and use training data only."""
import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MD5_ROW_ORDER_2023 = "bc90c4568b4c6504d2ad34c3c9bb1685"


def read_config():
    with open(ROOT / "configs" / "config.toml", "rb") as f:
        return tomllib.load(f)


def md5_file(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def find_data(cfg, path=None):
    """The dataset in data/raw/, unless another path is given with --data."""
    name = cfg["data"]["file_name"]
    p = Path(path) if path else ROOT / "data" / "raw" / name
    if p.is_file():
        return p
    raise FileNotFoundError(f"{name} not found in data/raw/. Build it with: python -m scripts.collect_data build")


@dataclass
class YearData:
    year: int
    df: pd.DataFrame
    y: np.ndarray
    group: np.ndarray


def _wrap(year, df, cfg):
    df = df.reset_index(drop=True)
    return YearData(year, df, df[cfg["data"]["target"]].to_numpy(float), df[cfg["data"]["group"]].to_numpy(str))


def load_data(cfg, path=None, allow_different=False):
    """Return {2023: main, 2022: re-test without NTT} and the file info."""
    p = find_data(cfg, path)
    md5, d = md5_file(p), cfg["data"]
    if md5 != d["md5"] and not allow_different:
        raise ValueError(f"MD5 {md5} differs from the protocol ({d['md5']}). This is not the locked dataset.")
    full = pd.read_csv(p)

    # The 2023 row order follows Notebook 02, so the validation folds are identical.
    row_order = [int(i) for i in (ROOT / "configs" / "row_order_2023.txt").read_text().split()]
    d23 = full[full["tahun"] == 2023].reset_index(drop=True).iloc[row_order]
    if hashlib.md5("|".join(d23["district_bps"]).encode()).hexdigest() != MD5_ROW_ORDER_2023:
        raise ValueError("The 2023 district order changed, so the folds would not match the notebook.")
    # NTT 2022 is excluded because its Y is a prediction, not a survey result.
    d22 = full[(full["tahun"] == 2022) & (full["y_prediksi"] != 1)]

    data = {2023: _wrap(2023, d23, cfg), 2022: _wrap(2022, d22, cfg)}
    check_data(data, cfg)
    return data, {"file": p.name, "md5": md5}


def check_data(data, cfg):
    d = cfg["data"]
    x, leaky = d["x_district"] + d["x_province"], d["leaky"]
    assert not set(x) & set(leaky), "Leaky variables must never be predictors"
    for year, (n, prov) in {2023: (499, 34), 2022: (490, 33)}.items():
        t = data[year]
        assert len(t.df) == n, f"{year}: expected {n} districts, got {len(t.df)}"
        assert len(set(t.group)) == prov, f"{year}: expected {prov} provinces, got {len(set(t.group))}"
        assert t.df["district_bps"].is_unique and not np.isnan(t.y).any()
        assert t.df[leaky].notna().all().all()
        assert (t.df.groupby(d["group"])[d["x_province"]].nunique() == 1).all().all(), "Province predictors must be constant within a province"


def common_districts(data, cfg):
    """The 477 districts with Y in both 2022 and 2023, for the sensitivity test."""
    name = set(data[2022].df["district_bps"]) & set(data[2023].df["district_bps"])
    assert len(name) == 477, f"Expected 477 districts, got {len(name)}"
    return {t: _wrap(t, v.df[v.df["district_bps"].isin(name)].sort_values("district_bps"), cfg) for t, v in data.items()}


def x_table(t, features, cfg):
    """Predictor table for one feature set. 'placebo_i' = district predictors + random numbers per province."""
    d = cfg["data"]
    column = {"combined": d["x_district"] + d["x_province"], "district": d["x_district"], "province": d["x_province"],
             "leaky": d["x_district"] + d["x_province"] + d["leaky"]}
    if features in column:
        return t.df[column[features]]
    i = int(features.removeprefix("placebo_"))
    codes, name = pd.factorize(t.group, sort=True)
    k = len(d["x_province"])
    z = np.random.default_rng(cfg["inference"]["placebo_first_seed"] + i).normal(size=(len(name), k))
    return pd.concat([t.df[d["x_district"]], pd.DataFrame(z[codes], columns=[f"noise_{j}" for j in range(k)])], axis=1)
