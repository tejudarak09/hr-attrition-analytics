"""
HR Attrition Analytics
======================
Question: Which employee groups leave most often in the IBM HR sample data,
what factors are associated with leaving, and what might attrition cost
under a clearly stated replacement-cost assumption?

Dataset: IBM HR Analytics Employee Attrition & Performance.
This is FICTIONAL sample data created by IBM data scientists (see README).
Findings describe patterns in this dataset, not a real company.

Run (Windows, from this folder):
    py -m venv .venv
    .venv\\Scripts\\activate
    pip install -r requirements.txt
    python analysis.py

Deterministic: fixed random_state=42 for the train/test split.
Outputs: outputs/*.csv, outputs/kpi_summary.json, images/*.png
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write PNG files without needing a display
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
OUTPUTS = BASE / "outputs"
IMAGES = BASE / "images"
RANDOM_STATE = 42

# Illustrative cost assumption (NOT measured in the data):
# replacement cost per leaver = this many months of that leaver's MonthlyIncome.
COST_MONTHS_MAIN = 6
COST_MONTHS_SENSITIVITY = [3, 6, 12]

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#cccccc",
        "axes.grid": True,
        "grid.color": "#e6e6e6",
        "font.size": 10,
    }
)
NAVY = "#1f3a5f"
TEAL = "#1b9aaa"
CORAL = "#ef476f"
GREY = "#8a8d93"


def load_data() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")
    # utf-8-sig strips the byte-order mark on the first column ("Age").
    df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    required = {
        "Attrition", "Department", "JobRole", "OverTime", "YearsAtCompany",
        "MonthlyIncome", "Age", "MaritalStatus", "BusinessTravel",
        "JobSatisfaction",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected columns: {sorted(missing)}")
    df["attrition_flag"] = (df["Attrition"] == "Yes").astype(int)

    # Fixed, explainable bands (not data-mined cut-offs).
    df["tenure_band"] = pd.cut(
        df["YearsAtCompany"],
        bins=[-1, 1, 3, 6, 10, np.inf],
        labels=["0-1 years", "2-3 years", "4-6 years", "7-10 years", "11+ years"],
    ).astype(str)
    df["salary_band"] = pd.cut(
        df["MonthlyIncome"],
        bins=[-1, 2999, 4999, 7999, 11999, np.inf],
        labels=["<3,000", "3,000-4,999", "5,000-7,999", "8,000-11,999", "12,000+"],
    ).astype(str)
    df["age_band"] = pd.cut(
        df["Age"],
        bins=[-1, 29, 39, 49, np.inf],
        labels=["Under 30", "30-39", "40-49", "50+"],
    ).astype(str)
    return df


def group_summary(df: pd.DataFrame, column: str, order: list[str] | None = None) -> pd.DataFrame:
    """Employees, leavers and attrition rate (%) for each value of `column`."""
    out = (
        df.groupby(column, observed=True)
        .agg(employees=("attrition_flag", "size"), leavers=("attrition_flag", "sum"))
        .reset_index()
        .rename(columns={column: "group"})
    )
    out["stayers"] = out["employees"] - out["leavers"]
    out["attrition_rate_pct"] = (100 * out["leavers"] / out["employees"]).round(2)
    if order:
        out["group"] = pd.Categorical(out["group"], categories=order, ordered=True)
        out = out.sort_values("group")
        out["group"] = out["group"].astype(str)
    else:
        out = out.sort_values("attrition_rate_pct", ascending=False)
    return out.reset_index(drop=True)


def driver_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Mean/median of numeric factors for leavers vs stayers."""
    cols = [
        "Age", "MonthlyIncome", "YearsAtCompany", "TotalWorkingYears",
        "DistanceFromHome", "NumCompaniesWorked", "YearsSinceLastPromotion",
        "JobSatisfaction", "EnvironmentSatisfaction", "WorkLifeBalance",
        "JobInvolvement", "StockOptionLevel", "TrainingTimesLastYear",
        "PercentSalaryHike",
    ]
    rows = []
    for col in cols:
        leavers = df.loc[df["attrition_flag"] == 1, col]
        stayers = df.loc[df["attrition_flag"] == 0, col]
        rows.append(
            {
                "factor": col,
                "leavers_mean": round(float(leavers.mean()), 2),
                "stayers_mean": round(float(stayers.mean()), 2),
                "leavers_median": round(float(leavers.median()), 2),
                "stayers_median": round(float(stayers.median()), 2),
                "mean_difference_leavers_minus_stayers": round(
                    float(leavers.mean() - stayers.mean()), 2
                ),
            }
        )
    return pd.DataFrame(rows)


def run_model(df: pd.DataFrame) -> tuple[dict, pd.DataFrame, tuple[np.ndarray, np.ndarray]]:
    """Logistic regression: interpretable baseline, stratified 80/20 split."""
    numeric = [
        "Age", "DistanceFromHome", "MonthlyIncome", "TotalWorkingYears",
        "YearsAtCompany", "YearsSinceLastPromotion", "NumCompaniesWorked",
        "JobSatisfaction", "EnvironmentSatisfaction", "WorkLifeBalance",
        "JobInvolvement", "StockOptionLevel", "TrainingTimesLastYear",
    ]
    categorical = ["OverTime", "Department", "JobRole", "MaritalStatus", "BusinessTravel"]
    X = df[numeric + categorical]
    y = df["attrition_flag"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    preprocess = ColumnTransformer(
        [
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ]
    )
    # class_weight="balanced": leavers are the minority, so weight them up;
    # otherwise a model can look "accurate" by predicting almost nobody leaves.
    model = Pipeline(
        [
            ("preprocess", preprocess),
            (
                "logreg",
                LogisticRegression(
                    max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE
                ),
            ),
        ]
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()

    metrics = {
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "test_leavers": int(y_test.sum()),
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
        # Baseline: always predict the majority class ("stays").
        "majority_baseline_accuracy": round(float((y_test == 0).mean()), 4),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
    }

    feature_names = model.named_steps["preprocess"].get_feature_names_out()
    coefficients = model.named_steps["logreg"].coef_[0]
    coef_df = pd.DataFrame(
        {
            "feature": [name.split("__", 1)[-1] for name in feature_names],
            "coefficient": np.round(coefficients, 4),
            "odds_ratio": np.round(np.exp(coefficients), 4),
        }
    ).sort_values("coefficient", ascending=False).reset_index(drop=True)
    return metrics, coef_df, (y_test.to_numpy(), proba)


def save_bar_chart(summary: pd.DataFrame, title: str, filename: str, overall_rate: float) -> None:
    data = summary.sort_values("attrition_rate_pct")
    fig, ax = plt.subplots(figsize=(9, max(3.5, 0.55 * len(data))))
    bars = ax.barh(data["group"], data["attrition_rate_pct"], color=TEAL)
    ax.axvline(overall_rate, color=CORAL, linestyle="--", linewidth=1.5,
               label=f"Overall {overall_rate:.1f}%")
    for bar, rate, n in zip(bars, data["attrition_rate_pct"], data["employees"]):
        ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2,
                f"{rate:.1f}%  (n={n})", va="center", fontsize=9)
    ax.set_xlabel("Attrition rate (%)")
    ax.set_title(title, loc="left", fontweight="bold", color=NAVY)
    ax.set_xlim(0, max(data["attrition_rate_pct"]) * 1.25)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(IMAGES / filename, dpi=200)
    plt.close(fig)


def save_segment_panels(summaries: dict[str, pd.DataFrame], overall_rate: float) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, (title, summary) in zip(axes, summaries.items()):
        bars = ax.bar(summary["group"], summary["attrition_rate_pct"], color=TEAL)
        ax.axhline(overall_rate, color=CORAL, linestyle="--", linewidth=1.2)
        for bar, rate in zip(bars, summary["attrition_rate_pct"]):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.6,
                    f"{rate:.1f}%", ha="center", fontsize=9)
        ax.set_title(title, fontweight="bold", color=NAVY)
        ax.set_ylabel("Attrition rate (%)")
        ax.tick_params(axis="x", rotation=30)
        for label in ax.get_xticklabels():
            label.set_ha("right")
        ax.set_ylim(0, max(summary["attrition_rate_pct"]) * 1.25)
    fig.suptitle("Attrition by overtime, tenure and monthly-income band",
                 fontweight="bold", color=NAVY, x=0.02, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(IMAGES / "attrition_overtime_tenure_salary.png", dpi=200)
    plt.close(fig)


def save_coefficient_chart(coef_df: pd.DataFrame) -> None:
    top = pd.concat([coef_df.head(6), coef_df.tail(6)]).sort_values("coefficient")
    colors = [CORAL if value > 0 else TEAL for value in top["coefficient"]]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top["feature"], top["coefficient"], color=colors)
    ax.axvline(0, color=NAVY, linewidth=1)
    ax.set_xlabel("Logistic-regression coefficient (positive = higher predicted attrition)")
    ax.set_title("Strongest model factors (association, not causation)",
                 loc="left", fontweight="bold", color=NAVY)
    fig.tight_layout()
    fig.savefig(IMAGES / "model_top_factors.png", dpi=200)
    plt.close(fig)


def save_roc_chart(y_test: np.ndarray, proba: np.ndarray, auc: float) -> None:
    fpr, tpr, _ = roc_curve(y_test, proba)
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    ax.plot(fpr, tpr, color=TEAL, linewidth=2.5, label=f"Logistic regression (AUC = {auc:.3f})")
    ax.plot([0, 1], [0, 1], color=GREY, linestyle="--", label="Random guessing (AUC = 0.500)")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_title("ROC curve on the held-out test set", loc="left",
                 fontweight="bold", color=NAVY)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(IMAGES / "model_roc_curve.png", dpi=200)
    plt.close(fig)


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    IMAGES.mkdir(exist_ok=True)
    df = load_data()

    employees = int(len(df))
    leavers = int(df["attrition_flag"].sum())
    overall_rate = round(100 * leavers / employees, 2)

    summaries = {
        "department": group_summary(df, "Department"),
        "job_role": group_summary(df, "JobRole"),
        "overtime": group_summary(df, "OverTime", order=["No", "Yes"]),
        "tenure_band": group_summary(
            df, "tenure_band",
            order=["0-1 years", "2-3 years", "4-6 years", "7-10 years", "11+ years"],
        ),
        "salary_band": group_summary(
            df, "salary_band",
            order=["<3,000", "3,000-4,999", "5,000-7,999", "8,000-11,999", "12,000+"],
        ),
        "marital_status": group_summary(df, "MaritalStatus"),
        "business_travel": group_summary(df, "BusinessTravel"),
        "age_band": group_summary(
            df, "age_band", order=["Under 30", "30-39", "40-49", "50+"]
        ),
        "job_satisfaction": group_summary(df, "JobSatisfaction", order=[1, 2, 3, 4]),
    }
    for name, summary in summaries.items():
        summary.to_csv(OUTPUTS / f"attrition_by_{name}.csv", index=False)

    drivers = driver_comparison(df)
    drivers.to_csv(OUTPUTS / "leavers_vs_stayers.csv", index=False)

    metrics, coef_df, (y_test, proba) = run_model(df)
    coef_df.to_csv(OUTPUTS / "model_coefficients.csv", index=False)

    # Illustrative cost only: assumption stated at the top of this file.
    leaver_monthly_income_total = float(
        df.loc[df["attrition_flag"] == 1, "MonthlyIncome"].sum()
    )
    cost_scenarios = [
        {
            "assumed_replacement_cost_months_of_income": months,
            "illustrative_total_cost_income_units": round(
                leaver_monthly_income_total * months, 2
            ),
            "illustrative_cost_per_leaver_income_units": round(
                leaver_monthly_income_total * months / leavers, 2
            ),
        }
        for months in COST_MONTHS_SENSITIVITY
    ]
    pd.DataFrame(cost_scenarios).to_csv(OUTPUTS / "cost_of_attrition_scenarios.csv", index=False)
    main_cost = next(
        s for s in cost_scenarios
        if s["assumed_replacement_cost_months_of_income"] == COST_MONTHS_MAIN
    )

    def rate_of(summary: pd.DataFrame, group: str) -> float:
        return float(summary.loc[summary["group"] == group, "attrition_rate_pct"].iloc[0])

    kpi = {
        "dataset": "IBM HR Analytics Employee Attrition & Performance (fictional sample data created by IBM data scientists)",
        "employees": employees,
        "columns_in_raw_file": int(df.shape[1] - 4),  # minus derived columns added here
        "leavers": leavers,
        "stayers": employees - leavers,
        "overall_attrition_rate_pct": overall_rate,
        "missing_values_in_raw_file": int(
            pd.read_csv(DATA_FILE, encoding="utf-8-sig").isna().sum().sum()
        ),
        "highest_attrition_department": summaries["department"].iloc[0].to_dict(),
        "highest_attrition_job_role": summaries["job_role"].iloc[0].to_dict(),
        "lowest_attrition_job_role": summaries["job_role"].iloc[-1].to_dict(),
        "overtime_yes_attrition_rate_pct": rate_of(summaries["overtime"], "Yes"),
        "overtime_no_attrition_rate_pct": rate_of(summaries["overtime"], "No"),
        "tenure_0_1_years_attrition_rate_pct": rate_of(summaries["tenure_band"], "0-1 years"),
        "salary_under_3000_attrition_rate_pct": rate_of(summaries["salary_band"], "<3,000"),
        "salary_12000_plus_attrition_rate_pct": rate_of(summaries["salary_band"], "12,000+"),
        "median_monthly_income_leavers": float(
            df.loc[df["attrition_flag"] == 1, "MonthlyIncome"].median()
        ),
        "median_monthly_income_stayers": float(
            df.loc[df["attrition_flag"] == 0, "MonthlyIncome"].median()
        ),
        "median_age_leavers": float(df.loc[df["attrition_flag"] == 1, "Age"].median()),
        "median_age_stayers": float(df.loc[df["attrition_flag"] == 0, "Age"].median()),
        "model_logistic_regression": metrics,
        "model_top_positive_factors": coef_df.head(5).to_dict(orient="records"),
        "model_top_negative_factors": coef_df.tail(5).iloc[::-1].to_dict(orient="records"),
        "cost_of_attrition_illustrative": {
            "assumption": (
                f"Replacement cost per leaver assumed to equal {COST_MONTHS_MAIN} months "
                "of that leaver's MonthlyIncome. This is an assumption for illustration, "
                "not a figure measured in the dataset. Currency is not stated in the "
                "dataset, so amounts are in MonthlyIncome units."
            ),
            **main_cost,
            "sensitivity_scenarios": cost_scenarios,
        },
    }
    # JSON cannot store numpy types from to_dict(); normalise via a round-trip.
    kpi = json.loads(json.dumps(kpi, default=float))
    (OUTPUTS / "kpi_summary.json").write_text(
        json.dumps(kpi, indent=2), encoding="utf-8"
    )

    save_bar_chart(summaries["job_role"], "Attrition rate by job role",
                   "attrition_by_job_role.png", overall_rate)
    save_bar_chart(summaries["department"], "Attrition rate by department",
                   "attrition_by_department.png", overall_rate)
    save_segment_panels(
        {
            "OverTime": summaries["overtime"],
            "Tenure (YearsAtCompany)": summaries["tenure_band"],
            "Monthly income band": summaries["salary_band"],
        },
        overall_rate,
    )
    save_coefficient_chart(coef_df)
    save_roc_chart(y_test, proba, metrics["roc_auc"])

    print(f"Employees: {employees} | Leavers: {leavers} | Attrition: {overall_rate:.2f}%")
    print(
        f"OverTime Yes: {kpi['overtime_yes_attrition_rate_pct']:.2f}% | "
        f"OverTime No: {kpi['overtime_no_attrition_rate_pct']:.2f}%"
    )
    print(
        f"Model: accuracy={metrics['accuracy']:.4f} "
        f"(majority baseline={metrics['majority_baseline_accuracy']:.4f}), "
        f"ROC-AUC={metrics['roc_auc']:.4f}, recall={metrics['recall']:.4f}, "
        f"precision={metrics['precision']:.4f}"
    )
    print(
        "Illustrative cost (assumption: "
        f"{COST_MONTHS_MAIN} months of income per leaver): "
        f"{main_cost['illustrative_total_cost_income_units']:,.0f} income units"
    )
    print(f"Wrote CSVs + kpi_summary.json to {OUTPUTS} and charts to {IMAGES}")


if __name__ == "__main__":
    main()
