# Between-Province Validation and Data Leakage in Evaluating Machine Learning Models for District-Level Stunting Prevalence Prediction in Indonesia

This project tests whether the evaluation of machine learning models for stunting prevalence changes when the models are tested on provinces they have never seen, and when the data contain leaky variables. The results are meant for researchers who build similar models and for people who use district-level stunting predictions.

**SUPERVISED MACHINE LEARNING FINAL PROJECT**  
**Study program**: Bachelor of Data Science, Department of Statistics, Institut Teknologi Sepuluh Nopember (ITS)  
**Semester**: Odd semester 2026/2027

**Lecturer**: Novri Suhermi, S.Si., M.Sc.

**Team members**

| No | Name |
|---|---|
| 1 | Sharliz Mayalpen Zafirah |
| 2 | Athaya Salsabila Alhen |
| 3 | Nabila Chesaria Octavia Putri |
| 4 | Amelia Widiastuti |
| 5 | Dewa Putra Yuda |
| 6 | Marvelio Jonathan Wijaya |

> **Language.** The final paper, this README, the folder documentation, the AI use log, the figure labels, and most code comments are in English. Everything else is in Indonesian. See [Why Some Parts Are in Indonesian](#why-some-parts-are-in-indonesian).
>
> Indonesian title: *Validasi Antarprovinsi dan Kebocoran Data dalam Evaluasi Model Machine Learning untuk Prediksi Prevalensi Stunting Kabupaten/Kota di Indonesia*

## Project Goal

Prediction models are usually evaluated by splitting the data at random. For regional data this can be too optimistic, because districts from the same province appear in both the training and the test data. The evaluation can also look too good when a predictor is measured on the same children as stunting, as is the case for wasting and underweight.

We compare **random validation** with **between-province validation** (leave-one-province-out: one whole province is held out while the model is trained). The main analysis uses 499 districts (*kabupaten/kota*) in 2023 and is repeated on 490 districts in 2022.

Research questions:

1. **RQ1:** Does the performance difference between Ridge and XGBoost change between random and between-province validation?
2. **RQ2:** How much does performance increase when wasting and underweight are included as predictors?
3. **RQ3:** How well do public indicators predict stunting compared with guessing the mean?
4. **RQ4:** Under random validation, are the actual province-level indicators more useful than random numbers assigned to each province?

### Main Findings

RMSE is in percentage points. Numbers in brackets are 95% confidence intervals (CI).

1. **The advantage of XGBoost shrinks in new provinces.** In 2023, the RMSE of XGBoost was 0.56 lower than that of Ridge under random validation [0.10, 1.19]. Under between-province validation the difference was no longer clear: −0.19 [−0.76, 0.44]. The change was 0.75 [0.36, 1.14] in 2023 and 0.81 [0.46, 1.14] in 2022. This does not show that Ridge is better.
2. **Leaky variables make the models look much better.** With wasting and underweight, the between-province R² of Ridge rose from 0.22 to 0.65 in 2023 and from 0.34 to 0.65 in 2022.
3. **Predictive ability in new provinces is limited.** In 2023, seven of the eight models were clearly better than guessing the mean, but their R² was only 0.19 to 0.25. XGBoost was not clearly better.
4. **Under random validation, the content of the province-level indicators cannot yet be clearly separated from province identity.** The R² of XGBoost was 0.453 with the actual indicators and up to 0.460 with random numbers per province (the highest of 20 sets). The 2022 pattern was the same: 0.515 and 0.529. The actual indicators still beat 15 and 16 of the 20 sets, so this result does not prove that the two are equivalent.

### Model Results

2023 data, 499 districts. Lower RMSE is better.

| Model | RMSE, random | RMSE, between-province | R², random | R², between-province |
|---|---|---|---|---|
| Mean | 8.43 | 8.59 | 0.00 | −0.04 |
| Province mean | 6.53 | 8.57 | 0.40 | −0.03 |
| Linear regression | 6.83 | 7.53 | 0.34 | 0.20 |
| Mixed-effects | 6.14 | 7.55 | 0.47 | 0.20 |
| Ridge | 6.84 | 7.45 | 0.34 | 0.22 |
| Lasso | 6.83 | 7.39 | 0.34 | 0.23 |
| SVR | 6.78 | 7.28 | 0.35 | 0.25 |
| Random Forest | 6.23 | 7.37 | 0.45 | 0.23 |
| XGBoost | 6.27 | 7.64 | 0.45 | 0.18 |
| MLP (mean of 5 seeds) | 6.63 | 7.59 | 0.38 | 0.19 |

- **Primary metric:** RMSE, because it has the same unit as stunting prevalence (percentage points). MAE and R² are complementary.
- **Not a model ranking.** Many differences between models are small and their CIs overlap.
- **Source of the numbers:** the full `run.py` run on Kaggle, completed on December 29, 2026. The complete tables are in [`reports/tables/`](reports/tables).

### Limitations

- The focus on validation and leakage was chosen after the 2023 results were seen. The [protocol](configs/protokol.md) fixed the rules before the final run, but it is not a preregistration.
- The 2022 data are not an independent confirmation, because most districts are the same as in 2023.
- There are only 33 to 34 provinces, so the CIs may be too narrow.
- With the five district-level indicators only, the RQ1 change in 2023 is not clear: 0.24 [−0.03, 0.57].
- Fifteen districts have no 2023 data because their survey response rate was below 70%. Thirteen of them are in the Papua region.
- The results are predictive, not causal, and do not apply to individual children.
- The list of districts with lower stunting than predicted is exploratory, not a finding.

## Project Timeline

| Date | What happened |
|---|---|
| December 5, 2026 | The project analysis started, and the team first accessed the BPS data. The original topic was positive deviance: finding districts with lower stunting than predicted |
| December 28, 2026 | The consistency test did not support that topic (p = 0.117, limit 0.05). The team changed the title and focus, fixed the protocol, and started this repository |
| December 29, 2026 | The lecturer approved the new title, and the full `run.py` run was completed |

The commit history therefore starts on December 28, 2026, and does not show the earlier work.

## Workflow

```
data/raw/BPS_* + data/tabel/
      │  collect_data.py
      ▼
final dataset
      │  preprocess.py, validation.py, train.py
      ▼
predictions (random and between-province validation)
      │  evaluate.py
      ▼
reports/  (tables and figures)
```

`run.py` runs all of these steps. The rules are fixed in `configs/`. Imputation, scaling, and tuning always use the training data only.

Details for each part: [`configs/`](configs/README.md) · [`data/`](data/README.md) · [`notebooks/`](notebooks/README.md) · [`paper/`](paper/README.md) · [`reports/`](reports/README.md) · [`scripts/`](scripts/README.md).

## Data Sources

| Data | Source | Used as |
|---|---|---|
| Stunting prevalence 2023 | [SKI 2023 Dalam Angka](https://www.badankebijakan.kemkes.go.id/ski-2023-dalam-angka/), Ministry of Health | Target, main analysis |
| Stunting prevalence 2022 | [Buku Saku SSGI 2022](https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/4855/), Ministry of Health | Target, repeated analysis |
| 5 district-level indicators | Statistics Indonesia (BPS) tables ([link to each table](data/SUMBER_DATA.md#links)) | Predictors |
| 9 province-level indicators | [IKPS Report 2022-2023](https://www.bps.go.id/id/publication/2024/12/19/b87a8f73426081075be407fe/laporan-indeks-khusus-penanganan-stunting-ikps-2022-2023.html), BPS | Predictors |

**Final dataset:** 1,423 rows and 30 columns (2022, 2023, and 2024). The file is [`data/raw/stunting_kabkota_gabungan_2022_2023_2024.csv`](data/raw/stunting_kabkota_gabungan_2022_2023_2024.csv). The code can rebuild it from the source data in this repository. The 2024 data are used only for exploration.

## Notebooks

The notebooks are for exploration only. The numbers in the paper come from `reports/`.

| Notebook | Content |
|---|---|
| [`01_eda.ipynb`](notebooks/01_eda.ipynb) | Data checks and exploration |
| [`02_modeling.ipynb`](notebooks/02_modeling.ipynb) | Model comparison, both validation schemes, leakage test, repeated analysis on 2022 |
| [`03_robustness.ipynb`](notebooks/03_robustness.ipynb) | Placebo test, seed stability, and error analysis |

## How to Run

Requirements: Git and **Python 3.13 or 3.12**. Python 3.11 and 3.14 do not work, because some libraries in `requirements.txt` are not available for them. Macs with an Intel processor are not supported by the torch version used here, so use Kaggle instead. No GPU is needed. If something is missing, the program stops with a message that starts with `BERHENTI:` (stopped) and gives the cause and the fix, in Indonesian.

1. **Clone the repository:**
```bash
git clone https://github.com/gacoanphilia/Stunting-Between-Province-Validation.git
cd Stunting-Between-Province-Validation
```

2. **Install the libraries:**
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # Mac or Linux
python -m pip install -r requirements.txt
```

3. **Data:** nothing to download. The final dataset is in `data/raw/`, and it is rebuilt automatically if the file is missing.

4. **Run:**
```bash
python run.py --cepat         # quick check of the code only, do not use the numbers
python run.py                 # full run, about 2 hours on Kaggle
python run.py --hanya-tabel   # tables and figures only, needs saved predictions in data/processed/oof/
```

5. **Check the result:** `reports/ringkasan_hasil.md` must report **128 dari 128 angka sama** (128 of 128 numbers match the notebooks).

### On Kaggle

The official results were produced on Kaggle with Python 3.13.18. Create a new notebook, turn on **Internet**, select **Accelerator None**, and fill in one cell:

```
!git clone https://github.com/gacoanphilia/Stunting-Between-Province-Validation.git
%cd Stunting-Between-Province-Validation
!python run.py
!zip -qr /kaggle/working/hasil.zip reports data/processed/oof
```

Run it with **Save Version > Save & Run All**, then download `hasil.zip`. Kaggle uses its own preinstalled libraries. If their versions have changed, the numbers can differ slightly, and `reports/ringkasan_hasil.md` will say so.

## Directory Structure

```
Stunting-Between-Province-Validation/
├── README.md             # this file
├── LOG_AI.md             # summary of AI use
├── LICENSE               # MIT license for the code
├── requirements.txt      # libraries and versions
├── run.py                # one command for all tables and figures
├── configs/              # protocol and settings
├── data/
│   ├── LISENSI_DATA.md   # terms of use for the data
│   ├── raw/              # final dataset and original BPS CSV files, not edited
│   └── tabel/            # numbers from the Ministry of Health and IKPS reports
├── notebooks/            # exploration
├── paper/                # manuscript (English in en/) and pipeline figure
├── reports/              # tables and figures produced by run.py
└── scripts/              # final pipeline
```

## Why Some Parts Are in Indonesian

The project was carried out in Indonesian, and the final paper is written in English. We did not translate the following parts, for these reasons.

| Part in Indonesian | Reason |
|---|---|
| Protocol (`configs/protokol.md`) | It was fixed and dated before the final run. A translation would no longer be the same document. An English summary is in [`configs/README.md`](configs/README.md) |
| Model code (`train.py`, `validation.py`, `preprocess.py`), including its comments | The saved predictions are tied to the exact text of these three files, so even a translated comment would force a full retraining. The comments in the other scripts are in English |
| Program messages, names in the code, file names, column names, and result tables | They are kept as they were in the official run. The file names are used by the code and referenced in the protocol and the manuscript files |
| Notebooks | They keep the original text and the saved outputs of the exploration. An English section guide is in [`notebooks/README.md`](notebooks/README.md) |
| Manuscript files in `paper/`, outside `paper/en/` | They are the checked Indonesian version on which the English paper is based |

Terms needed to read the file names and result tables:

| Indonesian | English |
|---|---|
| `tabel`, `gambar`, `lampiran` | table, figure, appendix |
| `hasil_model`, `kebocoran`, `keterlihatan_provinsi` | model results, leakage, province visibility |
| `daerah_sama`, `sepuluh_seed`, `percobaan` | same districts, ten seeds, trials |
| `ringkasan_hasil`, `lingkungan`, `cek_terhadap_notebook` | summary of results, environment, check against the notebooks |
| `acak` / `antarprovinsi` | random / between-province (validation) |
| `skema`, `tahun`, `fitur` | validation scheme, year, predictor set |
| `selisih`, `perubahan selisih` | difference (Ridge minus XGBoost), change in difference |
| `estimasi`, `perbaikan`, `penurunan` | estimate, improvement, decrease |
| `kabkota`, `provinsi`, `gabungan` | district-level, province-level, combined (predictors) |
| `tanpa_bocor`, `dengan_bocor` | without and with leaky variables |
| `plasebo`, `asli` | placebo, actual (province-level indicators) |

## License

- **Code and notebooks:** [MIT](LICENSE).
- **Data:** not covered by the MIT license. The terms of BPS and the Ministry of Health apply, see [`data/LISENSI_DATA.md`](data/LISENSI_DATA.md).
- **Tables and figures in `reports/`:** no separate license yet. When citing them, name this project and the data sources.

## AI Use Declaration

- **AI tool:** Claude (Anthropic).
- **Role of the team:** all AI use in this project was **orchestrated by the team members**. They gave the working instructions, with some of the wording drafted by Claude at their request, decided which sources had to be followed, and ordered every stage, including the log that records each interaction. They also controlled the format and content of the paper. A summary is in [`LOG_AI.md`](LOG_AI.md), and the team keeps the full log.
- **Role of the AI:** carrying out instructions and making suggestions. Suggestions that affected the analysis were used only after the team approved them, and each approval was recorded in the log or in section 10 of the protocol.

| Decided or done by the team | Assisted by Claude |
|---|---|
| Project direction: focus on the paper, notebooks for exploration only, and the logging rules | Writing and updating the log in the requested format |
| Approval of the protocol, the placebo test as RQ4, the cluster bootstrap, 5 MLP seeds, and the 30-trial tuning check | Proposing these options, explaining their weaknesses, and drafting the protocol |
| The decision that code must build all of the data and that anyone must be able to run the repository | Writing most of the code in `scripts/` and `run.py`, and helping to create the three notebooks |
| Providing the raw data, and running the notebooks and `run.py` on Kaggle | Checking the data against their sources and checking the run results |
| Choosing the title and submitting it to the lecturer (approved on December 29, 2026) | Suggesting titles, searching for previous studies, drafting the READMEs and the paper text, and translating the paper into English |
| Short answers for the discussion, conclusion, and research gap, and checking all seven chapters | Correcting those answers and turning them into draft sentences |
| Their own English text for the abstract, contributions, discussion, and conclusion | Correcting that text and polishing the language |

**Verification:**

- **Automatic:** 128 numbers from `run.py` were compared with the notebooks, and the dataset is checked with MD5. The data for the main analyses (2022 and 2023) were also compared with their original sources, and no values differed ([details](data/SUMBER_DATA.md)).
- **By the team:** the protocol and its changes were approved before the final run. The code was verified by team members on December 28, 2026.
- **Previous studies:** team members read the ten comparison studies in the original papers, for the parts that are cited. On December 30, 2026, passages from seven of them were compared with the manuscript again, and two descriptions were corrected.
- **Method references:** team members read six main and nine supporting references, for the parts that are cited.
- **Data sources and official reports:** Claude compared the 14 sources with the manuscript, and team members confirmed them on December 30, 2026.
- **Manuscript:** team members checked all seven files of the Indonesian version on December 29, 2026, and read the English translation on December 30, 2026. They then rewrote the abstract, contributions, discussion, and conclusion.

The team takes full responsibility for the entire content of this repository.

---

*This repository was prepared for the final project of the Supervised Machine Learning course.*
