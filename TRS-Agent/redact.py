"""
redact.py
---------
MOCK / STUB -- for demo purposes only. Do not treat this as real
PII/sensitive-data protection.

In a real deployment, this file would run actual PII/sensitive-data
detection over whatever insights.py produces, before anything reaches
the LLM (e.g. scanning for names, IDs, or account numbers that
shouldn't be there).

For this demo, insights.py is already designed to only ever return
aggregate numbers -- counts, totals, rates -- never a row, a name, or
an ID. So this stub's job is small on purpose:

  1. Enforce a fixed allowlist of field names as a second safety net,
     in case insights.py is ever changed to return something it
     shouldn't.
  2. Log a line showing where real redaction logic would run, so the
     boundary is visible in the demo.

TODO (future work, not built here): replace the allowlist check with
real PII/sensitive-data scanning if this layer ever has to handle
less-controlled input than insights.py's output.
"""

ALLOWED_FIELDS = {
    "category",
    "total_records",
    "fraud_count",
    "fraud_rate_pct",
    "dollar_exposure_total",
    "dollar_exposure_average",
    "fraud_pattern_breakdown",
    "monthly_trend",
    "breakdown_by",
    "breakdown_counts",
}


def redact(insights):
    """Filter an insights dict down to only the allowlisted fields."""
    print("[REDACTION STUB] would scan for PII here -- filtering to allowlisted fields only")
    return {key: value for key, value in insights.items() if key in ALLOWED_FIELDS}
