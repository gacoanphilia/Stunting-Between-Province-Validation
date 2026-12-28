"""One command for every table and figure in the paper.

    python run.py                       all stages, then tables and figures
    python run.py --fast                only checks that the code works, output in data/processed/fast/
    python run.py --stages main leaky   trains selected stages only
    python run.py --tables-only         rebuilds tables and figures from saved predictions
"""
import argparse
import json
import os
import platform
from datetime import datetime, timedelta, timezone
from importlib.metadata import version

# One thread per process: folds already run in parallel, and results are easier to reproduce.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

try:
    from scripts import checks
except ImportError:
    raise SystemExit("\nSTOPPED: the scripts/ folder is missing or incomplete.\n\nClone the whole repository instead of downloading single files:\n"
                     "  git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git\n  cd Stunting-Validasi-Antarprovinsi\n  python run.py")
if __name__ == "__main__":
    checks.repo_and_libraries()

from scripts import evaluate, preprocess, train  # noqa: E402

LIBRARY = ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "torch", "matplotlib", "joblib"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", help="path to the combined CSV (default: data/raw/)")
    p.add_argument("--stages", nargs="+", choices=train.STAGES, help="train only these stages, without building tables")
    p.add_argument("--tables-only", action="store_true")
    p.add_argument("--fast", action="store_true")
    p.add_argument("--allow-other-data", action="store_true", help="only together with --fast, for testing the code")
    a = p.parse_args()
    if a.allow_other_data and not a.fast:
        p.error("--allow-other-data can only be used together with --fast")

    cfg = preprocess.read_config()
    oof, results = preprocess.ROOT / "data" / "processed" / "oof", preprocess.ROOT / "reports"
    if a.fast:
        cfg["model"] |= {"trials": 2, "mlp_seeds": [42, 43]}
        cfg["validation"]["repeats"] = 1
        cfg["inference"] |= {"bootstrap": 200, "placebo": 2}
        cfg["sensitivity"] |= {"tuning_trials": 3, "n_seeds": 2, "neighbour_repeats": 1}
        oof = results = preprocess.ROOT / "data" / "processed" / "fast"

    location = a.data if a.allow_other_data else checks.dataset(a.data)
    data, info = preprocess.load_data(cfg, location, allow_different=a.allow_other_data)
    print(f"Data: {info['file']} | MD5 {info['md5']} | 2023: {len(data[2023].y)} districts | 2022: {len(data[2022].y)} districts")
    results.mkdir(parents=True, exist_ok=True)
    trainer = train.Trainer(cfg, data, info, oof)
    if not a.tables_only:
        train.run_stages(trainer, a.stages or train.STAGES)
        environment = {"time_wib": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"), "python": platform.python_version(),
                      "library": {k: version(k) for k in LIBRARY}, "fast_mode": a.fast, **info}
        (results / "environment.json").write_text(json.dumps(environment, indent=2))
    if not a.stages:
        try:
            summary = evaluate.run(cfg, trainer, results, info, a.fast)
        except LookupError as e:
            if type(e) is not LookupError:  # KeyError and IndexError are bugs, not missing results
                raise
            checks.stop("Training results are incomplete.", str(e), "Run all stages: python run.py")
        print("\n" + summary)


if __name__ == "__main__":
    main()
