"""BOT-002 Employee Onboarding — API-first service, no browser dependency."""
from __future__ import annotations
import uuid
import time
import logging
from dataclasses import dataclass, field
from typing import Any

from shared.http_client import ApiClient

logger = logging.getLogger("BOT-002")


@dataclass
class Employee:
    email: str
    first_name: str
    last_name: str
    department: str
    start_date: str
    employment_type: str = "full_time"
    manager_id: str | None = None
    access_level: str = "standard"
    office_location: str = "HQ"


@dataclass
class OnboardingStepResult:
    step: str
    outcome: str  # success, skipped, failed
    reference: str | None = None
    error: str | None = None


@dataclass
class EmployeeResult:
    email: str
    steps: list[OnboardingStepResult] = field(default_factory=list)

    @property
    def outcome(self) -> str:
        if all(s.outcome in ("success", "skipped") for s in self.steps):
            return "success"
        if any(s.outcome == "success" for s in self.steps):
            return "partial"
        return "failed"


@dataclass
class RunResult:
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    total: int = 0
    succeeded: int = 0
    partial: int = 0
    failed: int = 0
    duration_ms: float = 0.0
    employee_results: list[EmployeeResult] = field(default_factory=list)

    @property
    def outcome(self) -> str:
        if self.failed == 0 and self.partial == 0:
            return "success"
        if self.succeeded > 0 or self.partial > 0:
            return "partial"
        return "failed"


def parse_employees(raw: list[dict[str, Any]]) -> list[Employee]:
    employees: list[Employee] = []
    for item in raw:
        try:
            employees.append(Employee(
                email=item["email"],
                first_name=item["first_name"],
                last_name=item["last_name"],
                department=item["department"],
                start_date=item["start_date"],
                employment_type=item.get("employment_type", "full_time"),
                manager_id=item.get("manager_id"),
                access_level=item.get("access_level", "standard"),
                office_location=item.get("office_location", "HQ"),
            ))
        except KeyError as exc:
            logger.warning("Skipping malformed employee record", extra={"error": str(exc)})
    return employees


async def fetch_pending_hires(hr_client: ApiClient, start_date: str) -> list[Employee]:
    resp = await hr_client.get(f"/api/v1/employees?status=pending_onboarding&start_date={start_date}")
    return parse_employees(resp.json().get("employees", []))


async def create_hr_profile(
    hr_client: ApiClient, employee: Employee, run_id: str
) -> OnboardingStepResult:
    try:
        # idempotency: check if already exists
        check = await hr_client.get(f"/api/v1/employees?email={employee.email}")
        if check.json().get("count", 0) > 0:
            return OnboardingStepResult(step="hr_profile", outcome="skipped", reference="existing")

        resp = await hr_client.post("/api/v1/employees", json={
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "email": employee.email,
            "department": employee.department,
            "start_date": employee.start_date,
            "employment_type": employee.employment_type,
            "manager_id": employee.manager_id,
            "submitted_by": "BOT-002",
            "run_id": run_id,
        })
        emp_id = resp.json()["employee_id"]
        return OnboardingStepResult(step="hr_profile", outcome="success", reference=emp_id)
    except Exception as exc:
        return OnboardingStepResult(step="hr_profile", outcome="failed", error=str(exc))


async def create_it_ticket(
    itsm_client: ApiClient, employee: Employee, emp_id: str, run_id: str
) -> OnboardingStepResult:
    try:
        resp = await itsm_client.post("/api/v1/tickets", json={
            "category": "New Employee Setup",
            "priority": "Medium",
            "subject": f"New hire setup - {employee.first_name} {employee.last_name}",
            "description": (
                f"Please provision laptop, email, and VPN for {employee.email}. "
                f"Start date: {employee.start_date}."
            ),
            "requester": "bot-002@acme.com",
            "employee_id": emp_id,
            "due_date": employee.start_date,
        })
        ticket_id = resp.json()["ticket_id"]
        return OnboardingStepResult(step="it_ticket", outcome="success", reference=ticket_id)
    except Exception as exc:
        return OnboardingStepResult(step="it_ticket", outcome="failed", error=str(exc))


async def request_badge(
    facilities_client: ApiClient, employee: Employee, emp_id: str
) -> OnboardingStepResult:
    try:
        resp = await facilities_client.post("/api/v1/badge-requests", json={
            "employee_id": emp_id,
            "full_name": f"{employee.first_name} {employee.last_name}",
            "start_date": employee.start_date,
            "access_level": employee.access_level,
            "office_location": employee.office_location,
            "submitted_by": "BOT-002",
        })
        req_id = resp.json()["request_id"]
        return OnboardingStepResult(step="badge_request", outcome="success", reference=req_id)
    except Exception as exc:
        return OnboardingStepResult(step="badge_request", outcome="failed", error=str(exc))


async def onboard_employee(
    hr_client: ApiClient,
    itsm_client: ApiClient,
    facilities_client: ApiClient,
    employee: Employee,
    run_id: str,
) -> EmployeeResult:
    result = EmployeeResult(email=employee.email)
    log_extra = {"bot_id": "BOT-002", "run_id": run_id, "employee": employee.email}

    hr_step = await create_hr_profile(hr_client, employee, run_id)
    result.steps.append(hr_step)
    logger.info("HR profile step", extra={**log_extra, "step": "hr_profile", "outcome": hr_step.outcome})

    if hr_step.outcome == "failed":
        logger.error("Aborting onboarding: HR profile failed", extra=log_extra)
        return result

    emp_id = hr_step.reference or ""

    it_step = await create_it_ticket(itsm_client, employee, emp_id, run_id)
    result.steps.append(it_step)
    logger.info("IT ticket step", extra={**log_extra, "step": "it_ticket", "outcome": it_step.outcome})

    badge_step = await request_badge(facilities_client, employee, emp_id)
    result.steps.append(badge_step)
    logger.info("Badge step", extra={**log_extra, "step": "badge_request", "outcome": badge_step.outcome})

    return result


async def run(config: Any, target_date: str) -> RunResult:
    result = RunResult()
    start = time.monotonic()
    log_extra = {"bot_id": "BOT-002", "run_id": result.run_id}

    logger.info("Starting onboarding run", extra={**log_extra, "step": "start", "date": target_date})

    async with (
        ApiClient(
            base_url=config.hr_base_url,
            token_url=config.hr_token_url,
            client_id=config.hr_client_id,
            client_secret=config.hr_client_secret,
        ) as hr_client,
        ApiClient(
            base_url=config.itsm_base_url,
            api_key=config.itsm_api_key,
            api_key_header="X-API-Key",
        ) as itsm_client,
        ApiClient(
            base_url=config.facilities_base_url,
            token_url=config.facilities_token_url,
            client_id=config.facilities_client_id,
            client_secret=config.facilities_client_secret,
        ) as facilities_client,
    ):
        employees = await fetch_pending_hires(hr_client, target_date)
        result.total = len(employees)
        logger.info("Fetched pending hires", extra={**log_extra, "step": "fetch", "count": result.total})

        for employee in employees:
            emp_result = await onboard_employee(
                hr_client, itsm_client, facilities_client, employee, result.run_id
            )
            result.employee_results.append(emp_result)
            if emp_result.outcome == "success":
                result.succeeded += 1
            elif emp_result.outcome == "partial":
                result.partial += 1
            else:
                result.failed += 1

    result.duration_ms = (time.monotonic() - start) * 1000
    logger.info(
        "Onboarding run complete",
        extra={**log_extra, "step": "complete", "outcome": result.outcome,
               "succeeded": result.succeeded, "partial": result.partial,
               "failed": result.failed, "duration_ms": result.duration_ms},
    )
    return result
