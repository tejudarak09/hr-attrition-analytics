-- HR Attrition Analytics -- SQLite queries
-- First build the database:  python sql/load_to_sqlite.py
-- That creates outputs/hr_attrition.db with one table: employees
-- (one row per employee; Attrition is 'Yes' = left, 'No' = stayed).
-- These queries reproduce the headline numbers from analysis.py in SQL.

-- 1. Overall attrition rate
SELECT
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees;

-- 2. Attrition by department
SELECT
    Department,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY Department
ORDER BY attrition_rate_pct DESC;

-- 3. Attrition by job role (note the group sizes -- small groups are noisy)
SELECT
    JobRole,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY JobRole
ORDER BY attrition_rate_pct DESC;

-- 4. Attrition by overtime
SELECT
    OverTime,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY OverTime
ORDER BY attrition_rate_pct DESC;

-- 5. Attrition by tenure band (YearsAtCompany)
SELECT
    CASE
        WHEN YearsAtCompany <= 1 THEN '0-1 years'
        WHEN YearsAtCompany <= 3 THEN '2-3 years'
        WHEN YearsAtCompany <= 6 THEN '4-6 years'
        WHEN YearsAtCompany <= 10 THEN '7-10 years'
        ELSE '11+ years'
    END AS tenure_band,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY tenure_band
ORDER BY MIN(YearsAtCompany);

-- 6. Attrition by monthly-income band (currency not stated in the dataset)
SELECT
    CASE
        WHEN MonthlyIncome < 3000 THEN '<3,000'
        WHEN MonthlyIncome < 5000 THEN '3,000-4,999'
        WHEN MonthlyIncome < 8000 THEN '5,000-7,999'
        WHEN MonthlyIncome < 12000 THEN '8,000-11,999'
        ELSE '12,000+'
    END AS salary_band,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY salary_band
ORDER BY MIN(MonthlyIncome);

-- 7. Leavers vs stayers: average profile
SELECT
    Attrition,
    COUNT(*) AS employees,
    ROUND(AVG(Age), 2) AS avg_age,
    ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income,
    ROUND(AVG(YearsAtCompany), 2) AS avg_years_at_company,
    ROUND(AVG(DistanceFromHome), 2) AS avg_distance_from_home,
    ROUND(AVG(JobSatisfaction), 2) AS avg_job_satisfaction
FROM employees
GROUP BY Attrition;

-- 8. Highest-risk slice: overtime + first two years at the company
SELECT
    OverTime,
    COUNT(*) AS employees,
    SUM(Attrition = 'Yes') AS leavers,
    ROUND(100.0 * SUM(Attrition = 'Yes') / COUNT(*), 2) AS attrition_rate_pct
FROM employees
WHERE YearsAtCompany <= 1
GROUP BY OverTime
ORDER BY attrition_rate_pct DESC;

-- 9. Illustrative cost of attrition.
-- ASSUMPTION (not measured in the data): replacement cost per leaver =
-- 6 months of that leaver's MonthlyIncome. Amounts are in MonthlyIncome
-- units because the dataset does not state a currency.
SELECT
    COUNT(*) AS leavers,
    SUM(MonthlyIncome) * 6 AS illustrative_total_cost_income_units,
    ROUND(AVG(MonthlyIncome) * 6, 2) AS illustrative_cost_per_leaver_income_units
FROM employees
WHERE Attrition = 'Yes';
