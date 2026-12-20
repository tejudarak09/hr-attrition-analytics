# Run on Windows (no Docker)

You need Python 3.10 or newer installed from https://www.python.org/downloads/
(tick "Add python.exe to PATH" during install). Everything else is local.

## 0. If you already have an old copy of this folder

Delete the old folder first so stale files don't mix with the new ones:
right-click the old `hr-attrition-analytics` folder → Delete. Then unzip
the new `hr-attrition-analytics.zip` (right-click → Extract All), for
example to `C:\CV_projects\hr-attrition-analytics`.

## 1. Open PowerShell in the project folder

Open the `hr-attrition-analytics` folder in File Explorer, click the
address bar, type `powershell`, and press Enter. The window should open
already inside the project folder. Verify:

```powershell
dir
```

You should see `analysis.py`, `README.md`, `requirements.txt`, `data`,
`sql`, `outputs`, `images`, `powerbi`.

## 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.venv\Scripts\activate
```

Your prompt should now start with `(.venv)`. If activation is blocked by
an execution-policy error, run this once and retry the activate command:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 3. Install the libraries

```powershell
pip install -r requirements.txt
```

## 4. Run the analysis

```powershell
python analysis.py
```

Expected output (numbers must match exactly — the run is deterministic):

```
Employees: 1470 | Leavers: 237 | Attrition: 16.12%
OverTime Yes: 30.53% | OverTime No: 10.44%
Model: accuracy=0.7721 (majority baseline=0.8401), ROC-AUC=0.8072, recall=0.6596, precision=0.3780
Illustrative cost (assumption: 6 months of income per leaver): 6,807,246 income units
```

This regenerates the CSVs and `kpi_summary.json` in `outputs\` and the
charts in `images\`.

## 5. Build the SQLite database and check it

```powershell
python sql/load_to_sqlite.py
```

Expected output:

```
Loaded 1470 rows into ...\outputs\hr_attrition.db
Check: leavers=237, overall attrition rate=16.12%
Check passed: SQLite row count matches the CSV.
```

Then open `outputs\hr_attrition.db` in DB Browser for SQLite
(https://sqlitebrowser.org/) and run the queries from `sql\queries.sql`
one at a time in the "Execute SQL" tab. Query 1 must return
`1470 | 237 | 16.12`.

## 6. Verify the outputs

```powershell
dir outputs
dir images
type outputs\kpi_summary.json
```

Check that `overall_attrition_rate_pct` is `16.12` and `roc_auc` is
`0.8072` in the JSON, matching the README.

## 7. Power BI (optional)

Follow `powerbi\PBIX_BUILD_GUIDE.md` and paste the measures from
`powerbi\DAX_MEASURES.md`. There is no ready-made `.pbix` file — you
build it, so you can explain every visual.

## Troubleshooting

- `py` not recognised → reinstall Python with "Add python.exe to PATH"
  ticked, then open a fresh PowerShell window.
- `python analysis.py` says a module is missing → the venv is not active
  (no `(.venv)` in the prompt). Run `.venv\Scripts\activate` again, then
  `pip install -r requirements.txt`.
- Numbers differ → check you are in the new folder, not the old copy
  (see step 0), and that `data\WA_Fn-UseC_-HR-Employee-Attrition.csv`
  was not edited.
