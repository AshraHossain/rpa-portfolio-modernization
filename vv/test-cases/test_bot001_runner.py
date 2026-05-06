"""Unit tests for BOT-001 Invoice Processor runner — VVP-001 UT-BOT1-001 through UT-BOT1-005."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "portfolio"))

from bots.bot_001_invoice_processor.refactored.runner import (
    parse_invoices, Invoice, RunResult, run
)


# ── Fixtures ─────────────────────────────────────────────────────────────────

VALID_INVOICE = {
    "invoice_id": "INV-001",
    "vendor_id": "VND-01",
    "vendor_name": "Acme Ltd",
    "amount": "1500.00",
    "currency": "USD",
    "invoice_date": "2026-04-30",
    "due_date": "2026-05-30",
}


@pytest.fixture
def mock_config():
    cfg = MagicMock()
    cfg.supplier_portal_base_url = "https://supplier.test"
    cfg.supplier_portal_token_url = "https://supplier.test/oauth/token"
    cfg.supplier_portal_client_id = "test-client"
    cfg.supplier_portal_client_secret = "test-secret"
    cfg.erp_base_url = "https://erp.test"
    cfg.erp_token_url = "https://erp.test/oauth/token"
    cfg.erp_client_id = "erp-client"
    cfg.erp_client_secret = "erp-secret"
    cfg.invoice_batch_size = 100
    return cfg


# ── UT-BOT1-001: parse valid invoices ────────────────────────────────────────

def test_parse_invoices_valid():
    raw = [VALID_INVOICE]
    result = parse_invoices(raw)
    assert len(result) == 1
    assert isinstance(result[0], Invoice)
    assert result[0].invoice_id == "INV-001"
    assert result[0].amount == 1500.00


# ── UT-BOT1-002: malformed record skipped ────────────────────────────────────

def test_parse_invoices_skips_malformed():
    bad = {"invoice_id": "INV-BAD"}  # missing required fields
    raw = [VALID_INVOICE, bad]
    result = parse_invoices(raw)
    assert len(result) == 1
    assert result[0].invoice_id == "INV-001"


# ── UT-BOT1-003: duplicate detection ─────────────────────────────────────────

@pytest.mark.asyncio
async def test_is_duplicate_returns_true_when_erp_has_record():
    from bots.bot_001_invoice_processor.refactored.runner import is_duplicate
    mock_client = AsyncMock()
    mock_client.get.return_value.json.return_value = {"count": 1}
    result = await is_duplicate(mock_client, "INV-001")
    assert result is True


@pytest.mark.asyncio
async def test_is_duplicate_returns_false_when_no_record():
    from bots.bot_001_invoice_processor.refactored.runner import is_duplicate
    mock_client = AsyncMock()
    mock_client.get.return_value.json.return_value = {"count": 0}
    result = await is_duplicate(mock_client, "INV-NEW")
    assert result is False


# ── UT-BOT1-004: successful run ───────────────────────────────────────────────

@pytest.mark.asyncio
async def test_run_all_succeed(mock_config):
    with patch("bots.bot_001_invoice_processor.refactored.runner.ApiClient") as MockClient:
        mock_instance = AsyncMock()
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        MockClient.return_value = mock_instance

        mock_instance.get.side_effect = [
            MagicMock(json=lambda: {"invoices": [VALID_INVOICE]}),  # fetch
            MagicMock(json=lambda: {"count": 0}),                   # dedup check
            MagicMock(json=lambda: {"count": 0}),                   # dedup (erp client)
        ]
        mock_instance.post.return_value.json.return_value = {"erp_ref": "ERP-001"}

        result = await run(mock_config)

    assert result.outcome == "success"
    assert result.succeeded == 1
    assert result.failed == 0


# ── UT-BOT1-005: partial run on one failure ───────────────────────────────────

@pytest.mark.asyncio
async def test_run_partial_on_one_failure(mock_config):
    with patch("bots.bot_001_invoice_processor.refactored.runner.ApiClient") as MockClient:
        mock_instance = AsyncMock()
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        MockClient.return_value = mock_instance

        invoice_2 = {**VALID_INVOICE, "invoice_id": "INV-002"}
        mock_instance.get.side_effect = [
            MagicMock(json=lambda: {"invoices": [VALID_INVOICE, invoice_2]}),
            MagicMock(json=lambda: {"count": 0}),
            MagicMock(json=lambda: {"count": 0}),
        ]
        mock_instance.post.side_effect = [
            MagicMock(json=lambda: {"erp_ref": "ERP-001"}),
            Exception("ERP timeout"),
        ]

        result = await run(mock_config)

    assert result.outcome == "partial"
    assert result.succeeded == 1
    assert result.failed == 1
    assert len(result.errors) == 1
