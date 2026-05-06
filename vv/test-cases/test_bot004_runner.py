"""Unit tests for BOT-004 Data Reconciliation runner — VVP-001 UT-BOT4-001 through UT-BOT4-004."""
import pytest
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "portfolio"))

from bots.bot_004_data_reconciliation.refactored.runner import (
    validate_erp_schema, validate_bank_schema, load_bank_data, reconcile
)


# ── UT-BOT4-001: ERP schema validation ───────────────────────────────────────

def test_validate_erp_schema_raises_on_missing_column():
    df = pd.DataFrame({"transaction_id": [1], "gl_account": ["5000"]})  # missing many columns
    with pytest.raises(ValueError, match="missing required columns"):
        validate_erp_schema(df)


def test_validate_erp_schema_passes_with_all_columns():
    df = pd.DataFrame({
        "transaction_id": ["TXN-001"], "gl_account": ["5000"],
        "debit": [100.0], "credit": [None],
        "posting_date": ["2026-04-30"], "reference": ["REF-001"],
        "description": ["Test"],
    })
    validate_erp_schema(df)  # should not raise


# ── UT-BOT4-002: reconcile — all match ───────────────────────────────────────

def test_reconcile_all_match():
    erp = pd.DataFrame({
        "transaction_id": ["T1", "T2", "T3"],
        "reference_key": ["REF-001", "REF-002", "REF-003"],
        "amount": [100.00, 200.00, 300.00],
        "posting_date": pd.to_datetime(["2026-04-30"] * 3),
        "description": ["a", "b", "c"],
    })
    bank = pd.DataFrame({
        "reference_key": ["REF-001", "REF-002", "REF-003"],
        "amount": [100.00, 200.00, 300.00],
        "date": pd.to_datetime(["2026-04-30"] * 3),
        "description": ["a", "b", "c"],
    })
    matched, unmatched_erp, unmatched_bank = reconcile(erp, bank, tolerance=0.05)
    assert len(matched) == 3
    assert len(unmatched_erp) == 0
    assert len(unmatched_bank) == 0


# ── UT-BOT4-003: delta beyond tolerance goes to unmatched ────────────────────

def test_reconcile_delta_beyond_tolerance_is_unmatched():
    erp = pd.DataFrame({
        "transaction_id": ["T1"],
        "reference_key": ["REF-001"],
        "amount": [100.00],
        "posting_date": pd.to_datetime(["2026-04-30"]),
        "description": ["a"],
    })
    bank = pd.DataFrame({
        "reference_key": ["REF-001"],
        "amount": [100.10],  # delta = 0.10, tolerance = 0.05 → unmatched
        "date": pd.to_datetime(["2026-04-30"]),
        "description": ["a"],
    })
    matched, unmatched_erp, unmatched_bank = reconcile(erp, bank, tolerance=0.05)
    assert len(matched) == 0
    assert len(unmatched_erp) == 1
    assert len(unmatched_bank) == 1


def test_reconcile_delta_within_tolerance_is_matched():
    erp = pd.DataFrame({
        "transaction_id": ["T1"],
        "reference_key": ["REF-001"],
        "amount": [100.00],
        "posting_date": pd.to_datetime(["2026-04-30"]),
        "description": ["a"],
    })
    bank = pd.DataFrame({
        "reference_key": ["REF-001"],
        "amount": [100.03],  # delta = 0.03 ≤ tolerance 0.05 → matched
        "date": pd.to_datetime(["2026-04-30"]),
        "description": ["a"],
    })
    matched, _, _ = reconcile(erp, bank, tolerance=0.05)
    assert len(matched) == 1


# ── UT-BOT4-004: bank CSV schema validation ───────────────────────────────────

def test_load_bank_data_raises_on_missing_column():
    bad_csv = "date,description,debit\n04/30/2026,Payment,100.00\n"
    with pytest.raises(ValueError, match="missing required columns"):
        load_bank_data(bad_csv)


def test_load_bank_data_parses_valid_csv():
    csv = "date,description,debit,credit,balance,reference_no\n04/30/2026,Payment,100.00,,980.00,REF-001\n"
    df = load_bank_data(csv)
    assert len(df) == 1
    assert df.iloc[0]["reference_key"] == "REF-001"
    assert df.iloc[0]["amount"] == pytest.approx(-100.00)
