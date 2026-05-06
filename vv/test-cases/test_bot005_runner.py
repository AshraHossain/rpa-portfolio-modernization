"""Unit tests for BOT-005 Compliance Auditor runner — VVP-001 UT-BOT5-001 through UT-BOT5-004."""
import pytest
import tempfile
import csv
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "portfolio"))

from bots.bot_005_compliance_audit.refactored.runner import (
    fetch_control, write_audit_csv, run, ControlResult, ComplianceApiError
)


VALID_CONTROL_RESPONSE = {
    "control": {
        "control_id": "ACCESS_CTRL_001",
        "name": "User Access Review",
        "status": "COMPLIANT",
        "last_tested": "2026-04-15",
        "owner": "security-team@acme.com",
        "evidence": {"ref": "DOC-2026-Q1-UAR"},
        "framework": "SOC2-CC6.1",
    }
}


@pytest.fixture
def mock_config():
    cfg = MagicMock()
    cfg.compliance_portal_base_url = "https://compliance.test"
    cfg.compliance_portal_api_key = "test-api-key"
    cfg.compliance_control_ids = "ACCESS_CTRL_001,DATA_ENC_001"
    cfg.audit_output_dir = tempfile.mkdtemp()
    return cfg


# ── UT-BOT5-001: API error raises ComplianceApiError ─────────────────────────

@pytest.mark.asyncio
async def test_fetch_control_raises_on_api_error():
    mock_client = AsyncMock()
    mock_client.get.side_effect = Exception("Connection refused")
    with pytest.raises(ComplianceApiError):
        await fetch_control(mock_client, "ACCESS_CTRL_001")


# ── UT-BOT5-002: valid response returns ControlResult ────────────────────────

@pytest.mark.asyncio
async def test_fetch_control_returns_correct_result():
    mock_client = AsyncMock()
    mock_client.get.return_value.json.return_value = VALID_CONTROL_RESPONSE
    result = await fetch_control(mock_client, "ACCESS_CTRL_001")
    assert isinstance(result, ControlResult)
    assert result.control_id == "ACCESS_CTRL_001"
    assert result.status == "COMPLIANT"
    assert result.owner == "security-team@acme.com"
    assert result.evidence_ref == "DOC-2026-Q1-UAR"


# ── UT-BOT5-003: partial run — error state NOT written to CSV ─────────────────

@pytest.mark.asyncio
async def test_run_partial_when_one_control_fails(mock_config):
    mock_config.compliance_control_ids = "ACCESS_CTRL_001,BAD_CTRL"

    good_response = VALID_CONTROL_RESPONSE
    error_response = Exception("404 Not Found")

    with patch("bots.bot_005_compliance_audit.refactored.runner.ApiClient") as MockClient:
        mock_instance = AsyncMock()
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        MockClient.return_value = mock_instance

        # First call succeeds, second raises
        mock_instance.get.side_effect = [
            MagicMock(json=lambda: good_response),
            error_response,
        ]

        result = await run(mock_config)

    assert result.outcome == "partial"
    assert result.compliant == 1
    assert result.failed_fetch == 1
    # Verify error state NOT in control_results
    assert len(result.control_results) == 1
    assert result.control_results[0].status == "COMPLIANT"


# ── UT-BOT5-004: write_audit_csv produces correct CSV ────────────────────────

def test_write_audit_csv_correct_output():
    results = [
        ControlResult(
            control_id="ACCESS_CTRL_001",
            name="User Access Review",
            status="COMPLIANT",
            last_tested="2026-04-15",
            owner="security@acme.com",
            evidence_ref="DOC-001",
            framework="SOC2",
            audited_at="2026-05-05T14:00:00Z",
        )
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        out_file = write_audit_csv(results, Path(tmpdir))
        assert out_file.exists()
        with out_file.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["control_id"] == "ACCESS_CTRL_001"
        assert rows[0]["status"] == "COMPLIANT"
        assert rows[0]["framework"] == "SOC2"
        # Confirm no error-state values
        assert rows[0]["status"] not in ("SCRAPE_ERROR", "API_ERROR", "UNKNOWN")
