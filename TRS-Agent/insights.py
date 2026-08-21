"""
insights.py
------------
Reads the fraud CSVs and turns them into small, aggregate-only summaries.

This is the ONLY file that touches the raw CSV data. Nothing in here ever
returns a single row, a name, an ID, or free text -- only counts, totals,
rates, and averages. That's what makes it safe to hand to redact.py and
then on to the LLM.

No classes here on purpose -- just plain functions. If you can read top
to bottom, you can follow the whole thing.
"""

import os
import pandas as pd

# The folder this file lives in, so it works no matter where you run
# "python main.py" from.
DATA_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_csv(filename):
    """Load one of the fraud CSVs as a pandas DataFrame."""
    path = os.path.join(DATA_DIR, filename)
    return pd.read_csv(path, parse_dates=["date"])


def _summarize(df, dollar_column, breakdown_column):
    """
    Shared aggregation logic used by all three categories below.

    df                -- the full DataFrame for one category
    dollar_column      -- which column holds the dollar amount to total/average
    breakdown_column   -- which column to break fraud counts down by
                           (e.g. "department" or "status")
    """
    total_records = len(df)
    fraud_df = df[df["is_fraud"] == True]  # noqa: E712 (explicit is clearer here)
    fraud_count = len(fraud_df)
    fraud_rate_pct = round((fraud_count / total_records) * 100, 2) if total_records else 0.0

    # Only sum/average dollar amounts on the fraudulent rows, and only
    # where the amount isn't blank.
    fraud_dollars = fraud_df[dollar_column].dropna()
    dollar_exposure_total = round(float(fraud_dollars.sum()), 2)
    dollar_exposure_average = round(float(fraud_dollars.mean()), 2) if len(fraud_dollars) else 0.0

    fraud_pattern_breakdown = fraud_df["fraud_pattern"].value_counts().to_dict()

    # Trend by month, e.g. "2026-06" -> {"total": 41, "fraud": 4}
    month_series = df["date"].dt.strftime("%Y-%m")
    monthly_trend = {}
    for month, group in df.groupby(month_series):
        monthly_trend[month] = {
            "total": len(group),
            "fraud": int((group["is_fraud"] == True).sum()),  # noqa: E712
        }

    breakdown_counts = fraud_df[breakdown_column].value_counts().to_dict()

    return {
        "total_records": total_records,
        "fraud_count": fraud_count,
        "fraud_rate_pct": fraud_rate_pct,
        "dollar_exposure_total": dollar_exposure_total,
        "dollar_exposure_average": dollar_exposure_average,
        "fraud_pattern_breakdown": fraud_pattern_breakdown,
        "monthly_trend": monthly_trend,
        "breakdown_by": breakdown_column,
        "breakdown_counts": breakdown_counts,
    }


def get_procurement_insights():
    df = _load_csv("procurement_fraud.csv")
    result = _summarize(df, dollar_column="invoice_amount", breakdown_column="department")
    result["category"] = "procurement"
    return result


def get_pension_insights():
    df = _load_csv("pension_fraud.csv")
    result = _summarize(df, dollar_column="payment_amount", breakdown_column="status")
    result["category"] = "pension"
    return result


def get_paper_insights():
    df = _load_csv("paper_fraud.csv")
    result = _summarize(df, dollar_column="amount", breakdown_column="department")
    result["category"] = "paper"
    return result


# Simple lookup table so agent.py doesn't need an if/elif chain.
CATEGORY_FUNCTIONS = {
    "procurement": get_procurement_insights,
    "pension": get_pension_insights,
    "paper": get_paper_insights,
}


if __name__ == "__main__":
    # Quick manual check: run "python insights.py" to print all three
    # summaries without going anywhere near the LLM.
    import json
    for name, func in CATEGORY_FUNCTIONS.items():
        print(f"--- {name} ---")
        print(json.dumps(func(), indent=2))
