# Power BI DAX measures — HR Attrition Analytics

Table name assumed: `employees` (rename in the formulas if your table has a
different name). Create each measure with **Modeling → New measure**, paste
the formula, and set the format noted. These measures must reproduce the
Python/SQL numbers: overall attrition **16.12%**, overtime Yes **30.53%**,
overtime No **10.44%**.

## Core measures

```dax
Employees = COUNTROWS(employees)
```
Format: Whole number.

```dax
Leavers =
CALCULATE(
    COUNTROWS(employees),
    employees[Attrition] = "Yes"
)
```
Format: Whole number.

```dax
Stayers =
CALCULATE(
    COUNTROWS(employees),
    employees[Attrition] = "No"
)
```
Format: Whole number.

```dax
Attrition Rate % =
DIVIDE([Leavers], [Employees])
```
Format: Percentage, 2 decimal places. (`DIVIDE` returns blank instead of an
error if a filter leaves zero employees.)

## Pay and profile measures

```dax
Avg Monthly Income = AVERAGE(employees[MonthlyIncome])
```

```dax
Median Monthly Income = MEDIAN(employees[MonthlyIncome])
```

```dax
Median Monthly Income (Leavers) =
CALCULATE(
    MEDIAN(employees[MonthlyIncome]),
    employees[Attrition] = "Yes"
)
```
Should show **3,202** with no filters.

```dax
Median Monthly Income (Stayers) =
CALCULATE(
    MEDIAN(employees[MonthlyIncome]),
    employees[Attrition] = "No"
)
```
Should show **5,204** with no filters.

```dax
Avg Years At Company = AVERAGE(employees[YearsAtCompany])
```

```dax
Avg Job Satisfaction = AVERAGE(employees[JobSatisfaction])
```

## Illustrative cost measure (assumption — label it as such on the page)

Assumption: replacement cost per leaver = 6 months of that leaver's
MonthlyIncome. This is **not** measured in the data, and the dataset does
not state a currency, so label the card "Illustrative cost (assumption:
6 months of income per leaver, income units)".

```dax
Illustrative Attrition Cost (6 months assumption) =
SUMX(
    FILTER(employees, employees[Attrition] = "Yes"),
    employees[MonthlyIncome] * 6
)
```
Format: Whole number with thousands separator. Should show **6,807,246**
with no filters.

```dax
Illustrative Cost Per Leaver =
DIVIDE([Illustrative Attrition Cost (6 months assumption)], [Leavers])
```
Should show about **28,723** with no filters.

## Calculated columns (Modeling → New column)

Tenure band — matches `analysis.py` and `sql/queries.sql` exactly:

```dax
Tenure Band =
SWITCH(
    TRUE(),
    employees[YearsAtCompany] <= 1, "0-1 years",
    employees[YearsAtCompany] <= 3, "2-3 years",
    employees[YearsAtCompany] <= 6, "4-6 years",
    employees[YearsAtCompany] <= 10, "7-10 years",
    "11+ years"
)
```

Salary band (monthly income; currency not stated in the dataset):

```dax
Salary Band =
SWITCH(
    TRUE(),
    employees[MonthlyIncome] < 3000, "<3,000",
    employees[MonthlyIncome] < 5000, "3,000-4,999",
    employees[MonthlyIncome] < 8000, "5,000-7,999",
    employees[MonthlyIncome] < 12000, "8,000-11,999",
    "12,000+"
)
```

Sort order fix: text bands sort alphabetically, which puts "11+ years"
before "2-3 years". Add sort columns and use **Column tools → Sort by
column**:

```dax
Tenure Band Sort =
SWITCH(
    employees[Tenure Band],
    "0-1 years", 1,
    "2-3 years", 2,
    "4-6 years", 3,
    "7-10 years", 4,
    "11+ years", 5
)
```

```dax
Salary Band Sort =
SWITCH(
    employees[Salary Band],
    "<3,000", 1,
    "3,000-4,999", 2,
    "5,000-7,999", 3,
    "8,000-11,999", 4,
    "12,000+", 5
)
```

## Check values (no filters applied)

| Measure | Expected |
|---|---|
| Employees | 1,470 |
| Leavers | 237 |
| Attrition Rate % | 16.12% |
| Attrition Rate % with OverTime = Yes (slicer) | 30.53% |
| Attrition Rate % with OverTime = No (slicer) | 10.44% |
| Median Monthly Income (Leavers) | 3,202 |
| Median Monthly Income (Stayers) | 5,204 |
| Illustrative Attrition Cost (6 months assumption) | 6,807,246 |

If a check value differs, the table name or a column name does not match —
fix that before building visuals on top.
