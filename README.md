# Between-Province Validation and Data Leakage in District-Level Stunting Prediction in Indonesia

Final project for the Supervised Machine Learning course. This is a working title. The final title is waiting for approval by our lecturer.

**Aim:** to test how between-province validation and data leakage change the evaluation of models that predict stunting prevalence in Indonesian districts (kabupaten and kota). The analysis rules are in [`configs/protokol.md`](configs/protokol.md) (in Indonesian). They were locked before the final run of `run.py`, but after the exploratory notebooks had shown the main results. The final run therefore shows that the results are reproducible. It is not independent confirmation.

## Reproduce the results

Every step that fails prints a `STOPPED:` message that says what is missing and how to fix it.

### 1. Clone the repository
```
git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
cd Stunting-Validasi-Antarprovinsi
```

### 2. Install the libraries (skip this on Kaggle)
Use Python 3.13 (3.11 or newer works):
```
python -m venv .venv
.venv\Scripts\activate            (Windows)
source .venv/bin/activate         (Mac or Linux)
python -m pip install -r requirements.txt
```

### 3. Data
Nothing has to be downloaded by hand. The source data are in the repository, and the code builds the final dataset. `run.py` and the notebooks do this by themselves. To do it separately:
```
python -m scripts.collect_data build      build the final dataset
python -m scripts.collect_data            list all data with their official links
```
Origin and terms of use: [`data/DATA_SOURCES.md`](data/DATA_SOURCES.md).

### 4a. Run on a computer
```
python run.py --fast       check the code first, the numbers must not be used
python run.py              full run
```

### 4b. Or run on Kaggle (the environment used by the group, Python 3.13.18)
Create a notebook, turn **Internet** on, choose **Accelerator None**, and put this in one cell:
```
!git clone https://github.com/gacoanphilia/Stunting-Validasi-Antarprovinsi.git
%cd Stunting-Validasi-Antarprovinsi
!python run.py
!zip -qr /kaggle/working/results.zip reports data/processed/oof
```
Choose **Save Version > Save & Run All**, then download `results.zip`. The full run took about 2 hours.

### 5. Check the result
`reports/results_summary.md` must say that **128 of 128** numbers equal those of the notebooks.

### Notebooks (optional, exploration only)
Open them from the cloned repository: `python -m notebook notebooks/`. On Kaggle, import a notebook and turn **Internet** on. The first cell then clones this repository.

All paths are relative to the project folder. The notebooks save their output in `notebooks/outputs/`.

## run.py

| Command | Use |
|---|---|
| `python run.py` | All tables and figures |
| `python run.py --fast` | Only checks the code, the numbers must not be used |
| `python run.py --stages main leaky` | Trains only some stages |
| `python run.py --tables-only` | Builds the tables and figures again from saved predictions |

Finished tasks are saved, so an interrupted run continues in the same folder.

## Contents

| Location | Content |
|---|---|
| `run.py` | One command for all results in the paper |
| `scripts/collect_data.py` | Builds the final dataset and checks its sources. Separate from the analysis |
| `scripts/checks.py` | Messages for missing files, libraries or data |
| `scripts/preprocess.py` | Reads and checks the dataset |
| `scripts/validation.py` | Validation folds and the province cluster bootstrap |
| `scripts/train.py` | Models, tuning, and out-of-fold predictions |
| `scripts/evaluate.py` | Tables, figures, and the decision for each research question |
| `configs/` | Protocol, settings, 2023 row order, and reference numbers from the notebooks |
| `data/raw/BPS_*/` | Original CSV files from the BPS website, not edited |
| `data/tables/` | Numbers from the Ministry of Health and IKPS reports |
| `data/sources.toml` | List of all data with locations and links |
| `notebooks/` | Exploration. No numbers in the paper come from here |
| `reports/` | Tables, figures, and `results_summary.md` |

The column names in the dataset stay in Indonesian, because the file is locked by its MD5 in the protocol.

## Results

| File in `reports/tables/` | For |
|---|---|
| `table1_model_results.csv` | RQ3, all models compared with the mean |
| `table2_rq1_ridge_xgboost_gap.csv` | RQ1 |
| `table3_rq2_leakage.csv` | RQ2 |
| `table4_rq4_placebo.csv` | RQ4 |
| `s1` to `s5` | Sensitivity tests |
| `check_against_notebook.csv` | The check in section 8 of the protocol |
| `appendix_*` | Appendix, including the exploratory analysis of districts |

## Use of AI

*Draft. The authors confirm this text and fill in the table before submission.*

During the preparation of this work the authors used Claude (Anthropic) in order to write and check code, translate the code and documentation to English, search for related studies, and draft documentation. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.

| Date | Tool | Purpose | Kept or changed | Verified by |
|---|---|---|---|---|
| 27 December 2026 | Claude | Exploratory notebooks | to be filled in | to be filled in |
| 28 December 2026 | Claude | Protocol draft, `scripts/`, `run.py`, data build | to be filled in | to be filled in |
| 29 December 2026 | Claude | Check of the full run, English version of code and documentation | to be filled in | to be filled in |

## License

The [MIT License](LICENSE) covers the code. The data follow the terms of their sources, see [`data/DATA_SOURCES.md`](data/DATA_SOURCES.md).
