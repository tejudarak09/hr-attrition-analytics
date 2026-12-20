# HR Attrition Analytics

Which employee groups leave most often, what factors are associated with
leaving, and what might that attrition cost? This project answers those
questions with Python (pandas + scikit-learn), SQL (SQLite), and a Power BI
build guide — on the IBM HR sample dataset.

> **Honest framing:** the dataset is **fictional sample data created by IBM
> data scientists**, not records of a real company. So every finding below
> is a pattern *in this dataset*. The value of the project is the method —
> segmentation, driver comparison, an interpretable model, and a clearly
> labelled cost estimate — which transfers to real HR data.

## Business question

If HR could only act on a few things to reduce attrition, where should they
look first? Specifically:

1. What is the overall attrition rate, and how does it vary by department,
   job role, overtime, tenure, and pay band?
2. How do leavers differ from stayers?
3. Can a simple, explainable model flag who is more likely to leave, and
   which factors does it rely on?
4. Under a stated assumption, what does this level of attrition cost?

## Dataset

| Item | Detail |
|---|---|
| Dataset | IBM HR Analytics Employee Attrition & Performance |
| Provenance | **Fictional data set created by IBM data scientists** (sample data, originally for IBM Watson Analytics) |
| Canonical page | https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset |
| Copy used here (no login) | https://raw.githubusercontent.com/prernagoel/IBM-Employee-Attrition-Analysis-in-Python/master/WA_Fn-UseC_-HR-Employee-Attrition.csv |
| Licence | Kaggle lists it as "Database: Open Database, Contents: Database Contents" (Open Database License, ODbL); raw CSV included unmodified with attribution — see `data/SOURCE.md` |
| File | `data/WA_Fn-UseC_-HR-Employee-Attrition.csv` |
| Size | 1,470 employees (rows), 35 columns, 0 missing values |
| Target | `Attrition` — `Yes` = left (237 employees), `No` = stayed (1,233) |
| File check | SHA-256 `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`, matching the hash documented for the same file in another public repo's source note |

## Methods

- **Segmentation:** attrition rate = leavers ÷ employees in each group, for
  department, job role, overtime, tenure band (`YearsAtCompany`: 0–1, 2–3,
  4–6, 7–10, 11+ years), monthly-income band (<3,000 / 3,000–4,999 /
  5,000–7,999 / 8,000–11,999 / 12,000+), marital status, business travel,
  age band, and job satisfaction. Group sizes are always shown next to rates.
- **Driver comparison:** mean and median of numeric factors for leavers vs
  stayers (`outputs/leavers_vs_stayers.csv`).
- **Model:** logistic regression (scikit-learn `Pipeline`): numeric features
  standardised, categorical features one-hot encoded, `class_weight="balanced"`
  because leavers are the minority. Stratified 80/20 train/test split
  (1,176 train / 294 test, `random_state=42`). Reported: accuracy, balanced
  accuracy, precision, recall, F1, ROC-AUC, confusion matrix, and a
  majority-class baseline. Coefficients are read as *association*, not causation.
- **Cost estimate (illustrative only):** replacement cost per leaver is
  **assumed** to equal 6 months of that leaver's `MonthlyIncome`, with 3- and
  12-month sensitivity scenarios. This is an assumption, not a number
  measured in the data, and the dataset does not state a currency, so
  amounts are in MonthlyIncome units.
- **SQL:** `sql/load_to_sqlite.py` loads the CSV into SQLite
  (`outputs/hr_attrition.db`) with a row-count check; `sql/queries.sql`
  reproduces every headline number in SQL.
- **Power BI:** `powerbi/DAX_MEASURES.md` + `powerbi/PBIX_BUILD_GUIDE.md`
  give the measures and click-by-click build steps. There is no `.pbix`
  file in this repo — you build it yourself from the guide, so nothing is faked.

## Findings

All numbers below come from running `analysis.py` and are stored in
`outputs/kpi_summary.json` and the `outputs/*.csv` files.

- **Overall attrition is 16.12%** — 237 of 1,470 employees left.
- **Sales Representatives leave most: 39.76%** (33 of 83), followed by
  Laboratory Technicians at 23.94% (62 of 259) and the Human Resources role
  at 23.08% (12 of 52 — small group, so treat the exact rate cautiously).
  Research Directors leave least: 2.50% (2 of 80); Managers 4.90% (5 of 102).
- **By department:** Sales 20.63% (92 of 446), Human Resources 19.05%
  (12 of 63 — again small), Research & Development 13.84% (133 of 961).
- **Overtime is the sharpest single split:** employees working overtime
  leave at **30.53%** (127 of 416) vs **10.44%** (110 of 1,054) without —
  roughly 3× the rate.
- **Early tenure is risky:** 0–1 years at the company → **34.88%** attrition
  (75 of 215), falling steadily to 8.13% at 11+ years (20 of 246). Combine
  the two risks and it gets stark: in their first two years, overtime
  employees leave at 55.07% (38 of 69) vs 25.34% (37 of 146) without
  overtime (SQL query 8).
- **Lower pay, higher attrition:** monthly income under 3,000 → **28.61%**
  (113 of 395); 12,000+ → **5.64%** (11 of 195). The pattern is not perfectly
  monotonic — the 8,000–11,999 band sits at 15.59% (29 of 186), above the
  5,000–7,999 band's 10.00% — a reminder that pay interacts with role.
  Median monthly income is 3,202 for leavers vs 5,204 for stayers.
- **Leavers are younger and less settled in the data:** median age 32 vs 36;
  mean years at company 5.13 vs 7.37; single employees leave at 25.53%
  (120 of 470) vs 12.48% for married; frequent travellers at 24.91%
  (69 of 277) vs 8.00% for non-travellers. Job satisfaction 1 (lowest)
  → 22.84% attrition vs 11.33% at satisfaction 4 (highest).
- **Model:** logistic regression on the held-out test set (294 employees,
  47 leavers) gives **ROC-AUC 0.807**, recall 0.660 (it catches 31 of the
  47 leavers), precision 0.378, F1 0.481, balanced accuracy 0.727, and
  accuracy 0.772. Note honestly: raw accuracy is *below* the 0.840
  majority-class baseline ("predict nobody leaves") — that baseline is
  useless for HR because it catches zero leavers, which is exactly why AUC,
  recall, and balanced accuracy are reported alongside accuracy.
- **Strongest model factors** (largest positive coefficients): Laboratory
  Technician role, Sales Representative role, frequent business travel, and
  overtime. Strongest negative (protective) associations: Research Director
  role, non-travel, no overtime, and more total working years.
- **Illustrative cost:** under the stated assumption (6 months of income
  per leaver), the 237 leavers represent **6,807,246 income units** in total,
  or 28,722.56 per leaver. Sensitivity: 3,403,623 at 3 months;
  13,614,492 at 12 months. These are scenario numbers to size the problem,
  not measured costs.

![Attrition by job role](images/attrition_by_job_role.png)

![Attrition by overtime, tenure and income band](images/attrition_overtime_tenure_salary.png)

![Strongest model factors](images/model_top_factors.png)

## Recommendations

Framed as "what HR would test first if this were real data":

1. **Fix overtime load in Sales Representative and Laboratory Technician
   teams first** — highest role attrition plus the 30.53% vs 10.44%
   overtime split. Cap sustained overtime, add headcount or rotate cover,
   and track attrition in those teams monthly.
2. **Strengthen the first two years:** structured onboarding, a named
   mentor, and check-ins at 3/6/12 months, since 0–1-year attrition is
   34.88%. Avoid loading new joiners with overtime (55.07% slice above).
3. **Review pay bands at the low end** (under 3,000 → 28.61%) against
   market rates, and investigate the 8,000–11,999 bump before assuming
   "more pay = less attrition" in a straight line.
4. **Reduce frequent-travel burden** or compensate it (travel recovery
   days, allowances): frequent travellers leave at 24.91% vs 8.00%.
5. **Use the model only as a triage signal, never an automatic decision:**
   with precision 0.378, most flagged employees would not have left.
   Pair any flag with a human conversation, and never use protected or
   personal attributes (e.g. marital status) to target individuals.

## Limitations

- **Fictional data.** Patterns were designed by IBM's data scientists, so
  effect sizes (e.g. overtime ≈ 3×) may be cleaner than real HR data.
  Nothing here proves anything about a real workforce.
- **Association, not causation.** Overtime, role, pay, and tenure move
  together; this analysis does not isolate cause and effect.
- **Snapshot, not history.** One row per employee with a yes/no outcome —
  no dates, so no true time-to-leave (survival) analysis or trend over time.
- **Small groups are noisy.** Human Resources department (n=63) and role
  (n=52) rates can swing on a handful of people; group sizes are shown
  everywhere for this reason.
- **Model is a baseline.** One logistic regression, one split, default
  0.5 threshold, no hyperparameter tuning or cross-validation. Accuracy
  below the majority baseline is expected with `class_weight="balanced"`
  and is reported openly.
- **Cost is an assumption.** 6 months of income per leaver is illustrative;
  real replacement cost varies by role and includes hiring, training, and
  lost productivity. Currency is not stated in the dataset.
- Constant columns (`EmployeeCount`, `Over18`, `StandardHours`) carry no
  signal and were excluded from the model, along with ID/rate columns not
  needed for the question.

## How to run

Windows, no Docker — full click-by-click steps in `RUN_ON_WINDOWS.md`:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python analysis.py
python sql/load_to_sqlite.py
```

`analysis.py` regenerates everything in `outputs/` and `images/`
deterministically (`random_state=42`). Verify the printed headline numbers
match `outputs/kpi_summary.json`.

## Project structure

```
hr-attrition-analytics/
├── README.md                  <- this file
├── RUN_ON_WINDOWS.md          <- exact Windows commands + verification
├── INTERVIEW_QA.md            <- 12 short, speak-ready Q&A
├── analysis.py                <- full Python analysis (deterministic)
├── requirements.txt
├── .gitignore
├── data/
│   ├── WA_Fn-UseC_-HR-Employee-Attrition.csv   <- raw data, unmodified
│   └── SOURCE.md              <- provenance, licence, SHA-256
├── sql/
│   ├── load_to_sqlite.py      <- CSV -> SQLite loader + row-count check
│   └── queries.sql            <- 9 SQLite queries reproducing the findings
├── outputs/                   <- generated CSVs + kpi_summary.json
├── images/                    <- generated charts (5 PNGs)
└── powerbi/
    ├── DAX_MEASURES.md        <- copy-paste DAX measures
    └── PBIX_BUILD_GUIDE.md    <- build the dashboard yourself (no fake .pbix)
```

## Skills demonstrated

Python (pandas, matplotlib), scikit-learn logistic regression with proper
train/test evaluation, SQL (SQLite aggregation, `CASE` banding), Power BI
(DAX measures + dashboard design), and honest reporting of assumptions,
baselines, and limitations.
