# scripts: Final Pipeline

This folder contains the code that produces all numbers in the paper. Everything is run through `run.py`.

> Run all commands from the main folder of the repository.
> An overview of the project and the model results is in the [main README](../README.md).

## Files

| Order | File | Purpose |
|---|---|---|
| 1 | `periksa.py` | Checks the files, libraries, and data before anything starts |
| 2 | `collect_data.py` | Builds the final dataset and checks its origin. Separate from the analysis |
| 3 | `preprocess.py` | Reads and checks the dataset. Nothing is learned from the data here |
| 4 | `validation.py` | Random and between-province folds, and the cluster bootstrap by province |
| 5 | `train.py` | Models, tuning, and out-of-fold predictions |
| 6 | `evaluate.py` | Tables, figures, and the decision for each research question |
| - | `__init__.py` | Empty file that makes this folder a Python package |

## Why Part of the Code Is in Indonesian

The comments in `run.py`, `periksa.py`, `collect_data.py`, and `evaluate.py`, and the figure labels, are in English. They were translated after the official run, which does not affect the predictions or the tables.

The comments in `train.py`, `validation.py`, and `preprocess.py` stay in Indonesian. The saved predictions are tied to the exact text of these three files, so changing even one comment makes `run.py` retrain all models.

Names in the code and program messages also stay in Indonesian. The messages are explained under [Troubleshooting](#troubleshooting).

## Technical Decisions

- **Everything that learns from data uses the training data only.** Imputation, scaling, and tuning are repeated in every fold.
- **Predictions are saved.** An interrupted run continues from the last task. Saved predictions are used only if the data, the settings, and the model code are the same.
- **The analysis reads only the final dataset,** so the data collection can be checked separately.

## Commands

| Command | Use |
|---|---|
| `python run.py` | All stages, then the tables and figures |
| `python run.py --cepat` | Quick check of the code only, saved in `data/processed/cepat/` |
| `python run.py --tahap utama bocor` | Train selected stages without creating tables |
| `python run.py --hanya-tabel` | Create the tables and figures again from the saved predictions |
| `python -m scripts.collect_data` | Show which data exist, which are missing, and their links |
| `python -m scripts.collect_data susun` | Build the final dataset |

| Stage (`--tahap`) | Used for |
|---|---|
| `utama` | Main analysis, RQ1 and RQ3 |
| `bocor` | Leaky variables, RQ2 |
| `plasebo` | Placebo test, RQ4 |
| `level` | Sensitivity: district-level predictors only, province-level predictors only, and combined |
| `sama477` | Sensitivity: the 477 districts available in both years |
| `seed` | Sensitivity: ten seeds |
| `tetangga` | Sensitivity: districts from the test province used in training |
| `tuning` | Sensitivity: 30 tuning trials |
| `mlp` | MLP with 5 seeds |

The commands for checking the data against the original sources (`unduh`, `ekstrak`, `cocokkan`, `catat`) are explained in [`data/SUMBER_DATA.md`](../data/SUMBER_DATA.md).

## Troubleshooting

The program messages are in Indonesian and start with `BERHENTI:` (stopped).

| Message or problem | Meaning and fix |
|---|---|
| `Python ... terlalu lama` | The Python version is too old. Install Python 3.13 or 3.12 |
| `pip` cannot install `numpy` or `xgboost` | The Python version does not match. Use 3.13 or 3.12, not 3.11 or 3.14 |
| PowerShell refuses to run `activate` | Skip the activation and call `.venv\Scripts\python` instead of `python` |
| `File repo tidak lengkap` | Some repository files are missing. Clone the whole repository, do not download files one by one |
| `Library Python belum lengkap` | Some libraries are missing. Run `python -m pip install -r requirements.txt` |
| `Isi dataset berbeda dari yang dikunci di protokol` | The dataset differs from the fixed version. Run `python -m scripts.collect_data susun` |
| `Hasil latih belum lengkap` | Saved predictions are missing. Run `python run.py` without `--hanya-tabel` |

---

*Back to the [main README](../README.md).*
