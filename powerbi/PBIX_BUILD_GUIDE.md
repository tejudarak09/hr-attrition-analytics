# Power BI build guide — HR Attrition dashboard

There is deliberately **no `.pbix` file** in this repo. Build it yourself
with the steps below (about 20–30 minutes) so you can explain every visual
in an interview. You need Power BI Desktop (free, Microsoft Store).

The dashboard must reproduce the Python/SQL numbers: overall attrition
**16.12%** (237 of 1,470), overtime Yes **30.53%** vs No **10.44%**,
Sales Representative role **39.76%**.

## 1. Load the data

1. Open Power BI Desktop → **Get data → Text/CSV**.
2. Choose `data\WA_Fn-UseC_-HR-Employee-Attrition.csv` from this project.
3. In the preview, check the first column reads `Age` (not `ï»¿Age`).
   If it shows odd characters, set **File Origin** to `65001: Unicode
   (UTF-8)` in the preview dialog — the file starts with a byte-order mark.
4. Click **Load**. Rename the table to `employees` (right-click the table
   in the Data pane → Rename) so the DAX in `DAX_MEASURES.md` pastes
   without edits.
5. Sanity check in Data view: 1,470 rows. `Attrition` contains only
   `Yes` / `No`.

## 2. Add measures and calculated columns

Open `DAX_MEASURES.md` and create, in order:

1. Core measures: `Employees`, `Leavers`, `Stayers`, `Attrition Rate %`
   (set `Attrition Rate %` format to Percentage, 2 decimals).
2. Pay/profile measures and the two illustrative-cost measures.
3. Calculated columns `Tenure Band`, `Salary Band`, plus their sort
   columns; then select `Tenure Band` → **Column tools → Sort by column →
   Tenure Band Sort** (same for Salary Band).

Verify with a temporary card visual: `Employees` = 1,470,
`Leavers` = 237, `Attrition Rate %` = 16.12%. Do not continue until
these match.

## 3. Page 1 — "Attrition overview"

Add a text box title: **HR Attrition Analytics — IBM sample data
(fictional)**. Keep that subtitle visible; it is the honest framing.

KPI cards (top row, Card visuals):
- `Employees` (1,470)
- `Leavers` (237)
- `Attrition Rate %` (16.12%)
- `Illustrative Attrition Cost (6 months assumption)` (6,807,246) —
  retitle the card "Illustrative cost — assumption: 6 months of income
  per leaver (income units)".

Bar charts (Clustered bar chart), each with the group on the axis and
`Attrition Rate %` as the value; turn on data labels:
- **By JobRole** — expect Sales Representative on top at 39.76%.
  Sort descending by Attrition Rate %.
- **By Department** — Sales 20.63%, Human Resources 19.05%,
  Research & Development 13.84%.

Column charts:
- **By OverTime** — Yes 30.53% vs No 10.44%.
- **By Tenure Band** — 0-1 years highest at 34.88%, falling to 8.13%.
- **By Salary Band** — `<3,000` highest at 28.61%, `12,000+` lowest at
  5.64%.

Slicers (left side): `Department`, `JobRole`, `OverTime`. Test them:
select OverTime = Yes and confirm the Attrition Rate card reads 30.53%;
clear it and confirm it returns to 16.12%.

## 4. Page 2 — "Who leaves?"

- Matrix/table: rows = `JobRole`, values = `Employees`, `Leavers`,
  `Attrition Rate %`. This shows group sizes next to rates — mention in
  interviews why that matters (Human Resources role n=52 vs Laboratory
  Technician n=259).
- Column chart: `Attrition Rate %` by `BusinessTravel`
  (Travel_Frequently 24.91%, Travel_Rarely 14.96%, Non-Travel 8.00%).
- Column chart: `Attrition Rate %` by `JobSatisfaction`
  (1 → 22.84%, 4 → 11.33%).
- Cards: `Median Monthly Income (Leavers)` (3,202) next to
  `Median Monthly Income (Stayers)` (5,204).
- Text box with 3 bullet findings and 2 recommendations, copied from the
  README Findings/Recommendations sections — in your own words.

Do **not** build a visual that targets individuals by marital status or
other personal attributes. Marital status is in the data and the Python
outputs for completeness; using it to flag people would be unfair and is
called out as a limitation in the README.

## 5. Formatting and save

1. Use one accent colour for bars (e.g. teal `#1B9AAA`) and keep data
   labels on — every chart should be readable without hovering.
2. Add a footer text box: "Source: IBM HR Analytics Employee Attrition &
   Performance (fictional sample data created by IBM data scientists),
   Kaggle, Open Database License. Cost card is an illustrative assumption."
3. **File → Save as** → `hr-attrition-analytics.pbix` in the project
   folder. That file is yours; it is not committed by default because it
   is a binary you built.

## 6. Final verification checklist

- [ ] Employees 1,470 · Leavers 237 · Attrition Rate 16.12% (no filters)
- [ ] OverTime slicer: Yes → 30.53%, No → 10.44%
- [ ] JobRole chart top bar: Sales Representative 39.76%
- [ ] Tenure Band chart in correct order (0-1 → 11+), 34.88% → 8.13%
- [ ] Cost card labelled as an assumption, showing 6,807,246
- [ ] Fictional-data subtitle and source footer visible
