# notebooks: Exploration

This folder contains three exploratory notebooks. **The numbers in the paper do not come from here**, but from `run.py`.

> An overview of the project and the model results is in the [main README](../README.md).

## Files

| Notebook | Content | Created by | Run time on Kaggle (4 CPUs) |
|---|---|---|---|
| [`01_eda.ipynb`](01_eda.ipynb) | Integrity checks, distribution of stunting, differences between provinces, and comparison of 2022 to 2024 | Team members, assisted by Claude | Not recorded |
| [`02_modeling.ipynb`](02_modeling.ipynb) | Ten models, random and between-province validation, leakage test, and repeated analysis on 2022 | Team members, assisted by Claude | About 63 minutes |
| [`03_robustness.ipynb`](03_robustness.ipynb) | Placebo test, province visibility curve, random labels, seed stability, and error analysis | Team members, assisted by Claude | About 54 minutes |

The notebooks are independent and can be run in any order.

## Why the Notebooks Are in Indonesian

The notebooks are kept as they were when they were run on Kaggle, with their original text and saved outputs. Many comments on the results are printed by the code, so translating them would require changing the code and running everything again. The table below shows what each section contains.

| Section | `01_eda` | `02_modeling` | `03_robustness` |
|---|---|---|---|
| 0 | Setup | Setup and configuration | Setup and evaluation functions |
| 1 | Data and integrity checks | Load data | Reproducing the main results, overfitting check |
| 2 | Target: stunting prevalence | Data overview | Other model pairs, leaving out one province |
| 3 | Differences between provinces | Exploratory analysis | Placebo test, 2023 and 2022 |
| 4 | District-level predictors | Split | Province visibility curve |
| 5 | Province-level predictors | Scaling | Random labels |
| 6 | Overlap between predictors | MLP demonstration | Stability across seeds and tuning |
| 7 | Districts that are not represented | Random vs. between-province validation | Where the models fail |
| 8 | Predictors and target, 2023 | Leakage test and sensitivity | Variables the models rely on |
| 9 | Comparison of 2022, 2023, and 2024 | Interpretation | Positive deviance candidates (exploratory) |
| 10 | Summary | Positive deviance within provinces (exploratory) | Material for the paper, checklist |
| 11 | - | Repeated analysis on 2022 | - |
| 12 | - | Save results | - |

## Research Question Numbers Differ from the Protocol

The notebooks were created before the protocol, so they use the old numbers.

| In the notebooks | In the protocol and the paper |
|---|---|
| RQ2 | RQ1 |
| RQ3 | RQ2 |
| RQ1 | RQ3 |
| Placebo test | RQ4 |
| RQ4 (positive deviance) | Exploratory |

The notebooks also use names from the earlier project archive. "Notebook A" (*Notebook utama*) is `02_modeling.ipynb` and "Notebook B" is `03_robustness.ipynb`. "Notebook C" and `protokol-uji-ulang-2022.md` are not part of this repository.

## Data and Outputs

The notebooks read the dataset from `data/raw/`. If it does not exist yet, it is built automatically.

| Notebook | Output folder |
|---|---|
| 01 | `eda_outputs/` |
| 02 | `outputs_v3/` |
| 03 | `B_outputs/` |

The output folders are not uploaded to GitHub. The tables and figures remain visible inside the notebooks.

## Running the Notebooks

**On a computer,** from the main folder of the repository:

```bash
python -m notebook notebooks/
```

**On Kaggle,** turn on **Internet**. Imports are limited to 1 MB, so clear the outputs of notebooks 01 and 02 first:

```bash
python -m jupyter nbconvert --clear-output --to notebook --output 02_kaggle notebooks/02_modeling.ipynb
```

To check the code only, set `FAST_MODE` to `True` in notebook 02 or 03. Do not use the resulting numbers.

---

*Back to the [main README](../README.md).*
