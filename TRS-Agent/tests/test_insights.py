"""
test_insights.py
-----------------
Checks that the aggregation math in insights.py is correct.

Uses a small made-up DataFrame instead of the real CSVs, so this test
keeps working even if the CSV data changes later.
"""

import os
import sys

import pandas as pd

# Let this test file find insights.py, which lives one folder up.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from insights import _summarize  # noqa: E402


def make_test_df():
    return pd.DataFrame({
        "date": pd.to_datetime(["2026-06-01", "2026-06-15", "2026-07-01", "2026-07-10"]),
        "is_fraud": [True, False, True, False],
        "fraud_pattern": ["shell_vendor", "", "kickback", ""],
        "department": ["Admin", "Facilities", "Admin", "IT"],
        "invoice_amount": [1000.0, 500.0, 2000.0, 300.0],
    })


def test_fraud_rate():
    df = make_test_df()
    result = _summarize(df, dollar_column="invoice_amount", breakdown_column="department")
    assert result["total_records"] == 4
    assert result["fraud_count"] == 2
    assert result["fraud_rate_pct"] == 50.0


def test_dollar_exposure_only_counts_fraud_rows():
    df = make_test_df()
    result = _summarize(df, dollar_column="invoice_amount", breakdown_column="department")
    # Only the two fraud rows (1000 + 2000) should count, not the legit ones.
    assert result["dollar_exposure_total"] == 3000.0
    assert result["dollar_exposure_average"] == 1500.0


def test_pattern_breakdown():
    df = make_test_df()
    result = _summarize(df, dollar_column="invoice_amount", breakdown_column="department")
    assert result["fraud_pattern_breakdown"] == {"shell_vendor": 1, "kickback": 1}


def test_monthly_trend():
    df = make_test_df()
    result = _summarize(df, dollar_column="invoice_amount", breakdown_column="department")
    assert result["monthly_trend"]["2026-06"] == {"total": 2, "fraud": 1}
    assert result["monthly_trend"]["2026-07"] == {"total": 2, "fraud": 1}
