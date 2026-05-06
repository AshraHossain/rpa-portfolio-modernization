"""Unit tests for BOT-002 Employee Onboarding runner — VVP-001 UT-BOT2-001 through UT-BOT2-003."""
import pytest
from unittest.mock import AsyncMock, MagicMock
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "portfolio"))

from bots.bot_002_employee_onboarding.refactored.runner import (
    parse_employees, onboard_employee, Employee, OnboardingStepResult
)


VALID_EMPLOYEE_RAW = {
    "email": "jane.doe@acme.com",
    "first_name": "Jane",
    "last_name": "Doe",
    "department": "Engineering",
    "start_date": "2026-05-12",
}


# ── UT-BOT2-003: parse_employees skips malformed record ──────────────────────

def test_parse_employees_skips_record_missing_email():
    bad = {"first_name": "No", "last_name": "Email"}
    good = VALID_EMPLOYEE_RAW
    result = parse_employees([good, bad])
    assert len(result) == 1
    assert result[0].email == "jane.doe@acme.com"


def test_parse_employees_valid_record():
    result = parse_employees([VALID_EMPLOYEE_RAW])
    assert len(result) == 1
    emp = result[0]
    assert isinstance(emp, Employee)
    assert emp.first_name == "Jane"
    assert emp.access_level == "standard"  # default


# ── UT-BOT2-001: HR failure aborts subsequent steps ──────────────────────────

@pytest.mark.asyncio
async def test_onboard_employee_aborts_if_hr_fails():
    emp = Employee(**{k: VALID_EMPLOYEE_RAW[k] for k in VALID_EMPLOYEE_RAW})
    hr_client = AsyncMock()
    itsm_client = AsyncMock()
    facilities_client = AsyncMock()

    # HR check returns existing=0, but create raises
    hr_client.get.return_value.json.return_value = {"count": 0}
    hr_client.post.side_effect = Exception("HR system unavailable")

    result = await onboard_employee(hr_client, itsm_client, facilities_client, emp, "run-001")

    assert result.outcome == "failed"
    assert len(result.steps) == 1
    assert result.steps[0].step == "hr_profile"
    assert result.steps[0].outcome == "failed"
    # IT and badge were NOT called
    itsm_client.post.assert_not_called()
    facilities_client.post.assert_not_called()


# ── UT-BOT2-002: all steps succeed ───────────────────────────────────────────

@pytest.mark.asyncio
async def test_onboard_employee_all_steps_succeed():
    emp = Employee(**{k: VALID_EMPLOYEE_RAW[k] for k in VALID_EMPLOYEE_RAW})
    hr_client = AsyncMock()
    itsm_client = AsyncMock()
    facilities_client = AsyncMock()

    hr_client.get.return_value.json.return_value = {"count": 0}
    hr_client.post.return_value.json.return_value = {"employee_id": "EMP-042"}
    itsm_client.post.return_value.json.return_value = {"ticket_id": "TKT-999"}
    facilities_client.post.return_value.json.return_value = {"request_id": "BADGE-007"}

    result = await onboard_employee(hr_client, itsm_client, facilities_client, emp, "run-001")

    assert result.outcome == "success"
    assert len(result.steps) == 3
    outcomes = [s.outcome for s in result.steps]
    assert all(o == "success" for o in outcomes)
    refs = [s.reference for s in result.steps]
    assert "EMP-042" in refs
    assert "TKT-999" in refs
    assert "BADGE-007" in refs


# ── Idempotency: existing HR profile is skipped, not errored ─────────────────

@pytest.mark.asyncio
async def test_onboard_employee_skips_existing_hr_profile():
    emp = Employee(**{k: VALID_EMPLOYEE_RAW[k] for k in VALID_EMPLOYEE_RAW})
    hr_client = AsyncMock()
    itsm_client = AsyncMock()
    facilities_client = AsyncMock()

    # HR says employee already exists
    hr_client.get.return_value.json.return_value = {"count": 1}
    itsm_client.post.return_value.json.return_value = {"ticket_id": "TKT-100"}
    facilities_client.post.return_value.json.return_value = {"request_id": "BADGE-010"}

    result = await onboard_employee(hr_client, itsm_client, facilities_client, emp, "run-001")

    assert result.outcome == "success"
    hr_step = next(s for s in result.steps if s.step == "hr_profile")
    assert hr_step.outcome == "skipped"
    # IT and badge still proceed even when HR is skipped
    itsm_client.post.assert_called_once()
