"""
test_redact.py
---------------
Confirms the redaction stub only ever forwards allowlisted fields.
This is the safety net that backs up insights.py.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from redact import ALLOWED_FIELDS, redact  # noqa: E402


def test_redact_drops_fields_not_on_the_allowlist():
    # "beneficiary_name" isn't a real insights.py field, but this proves
    # the filter would strip it out if it ever showed up.
    fake_insights = {
        "category": "procurement",
        "total_records": 300,
        "beneficiary_name": "Should Never Be Here",
    }
    result = redact(fake_insights)
    assert "beneficiary_name" not in result
    assert set(result.keys()).issubset(ALLOWED_FIELDS)


def test_redact_keeps_allowed_fields():
    fake_insights = {"category": "pension", "fraud_count": 12}
    result = redact(fake_insights)
    assert result == {"category": "pension", "fraud_count": 12}
