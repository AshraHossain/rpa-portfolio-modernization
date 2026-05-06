"""BOT-005 Compliance Auditor — REST API replacement for Selenium scraping."""
from __future__ import annotations
import uuid
import time
import csv
import logging
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from shared.http_client import ApiClient

logger = logging.getLogger("BOT-005")


class ComplianceApiError(Exception):
    """Raised when a control cannot be retrieved from the compliance API."""


@dataclass
class ControlResult:
    control_id: str
    name: str
    status: str
    last_tested: str | None
    owner: str
    evidence_ref: str | None
    framework: str | None
    audited_at: str


@dataclass
class RunResult:
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    total: int = 0
    compliant: int = 0
    non_compliant: int = 0
    failed_fetch: int = 0
    duration_ms: float = 0.0
    control_results: list[ControlResult] = field(default_factory=list)
    errors: list[dict[str, str]] = field(default_factory=list)

    @property
    def outcome(self) -> str:
        if self.failed_fetch > 0:
            return "partial"
        if self.non_compliant > 0:
            return "success_with_findings"
        return "success"


async def fetch_control(client: ApiClient, control_id: str) -> ControlResult:
    """Fetch a single control status from compliance portal API.

    Raises ComplianceApiError on any failure — never returns error state as data.
    """
    try:
        resp = await client.get(f"/api/v2/controls/{control_id}")
        data = resp.json()["control"]
        return ControlResult(
            control_id=control_id,
            name=data["name"],
            status=data["status"],
            last_tested=data.get("last_tested"),
            owner=data.get("owner", ""),
            evidence_ref=data.get("evidence", {}).get("ref"),
            framework=data.get("framework"),
            audited_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        )
    except Exception as exc:
        raise ComplianceApiError(f"Failed to fetch {control_id}: {exc}") from exc


def write_audit_csv(results: list[ControlResult], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    today = date.today().strftime("%Y%m%d")
    out_file = output_dir / f"audit_trail_{today}.csv"

    with out_file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "control_id", "name", "status", "last_tested",
            "owner", "evidence_ref", "framework", "audited_at",
        ])
        writer.writeheader()
        for r in results:
            writer.writerow({
                "control_id": r.control_id,
                "name": r.name,
                "status": r.status,
                "last_tested": r.last_tested,
                "owner": r.owner,
                "evidence_ref": r.evidence_ref,
                "framework": r.framework,
                "audited_at": r.audited_at,
            })
    return out_file


async def run(config: Any) -> RunResult:
    result = RunResult()
    start = time.monotonic()
    log_extra = {"bot_id": "BOT-005", "run_id": result.run_id}

    control_ids: list[str] = [
        c.strip() for c in config.compliance_control_ids.split(",") if c.strip()
    ]
    result.total = len(control_ids)

    logger.info("Starting compliance audit run",
                extra={**log_extra, "step": "start", "control_count": result.total})

    async with ApiClient(
        base_url=config.compliance_portal_base_url,
        api_key=config.compliance_portal_api_key,
        api_key_header="X-Compliance-API-Key",
    ) as client:
        for control_id in control_ids:
            try:
                ctrl = await fetch_control(client, control_id)
                result.control_results.append(ctrl)

                if ctrl.status == "COMPLIANT":
                    result.compliant += 1
                else:
                    result.non_compliant += 1

                logger.info("Control fetched",
                            extra={**log_extra, "step": "fetch",
                                   "control_id": control_id, "status": ctrl.status})

            except ComplianceApiError as exc:
                # Log and track; do NOT add error state to control_results
                result.failed_fetch += 1
                result.errors.append({"control_id": control_id, "error": str(exc)})
                logger.error("Failed to fetch control — run marked partial",
                             extra={**log_extra, "step": "fetch",
                                    "control_id": control_id, "outcome": "api_error"},
                             exc_info=True)

    if result.failed_fetch > 0 and result.failed_fetch == result.total:
        raise RuntimeError("All control fetches failed — audit CSV will not be written.")

    output_path = write_audit_csv(result.control_results, Path(config.audit_output_dir))
    logger.info("Audit CSV written",
                extra={**log_extra, "step": "write_csv", "path": str(output_path)})

    result.duration_ms = (time.monotonic() - start) * 1000
    logger.info("Compliance audit complete",
                extra={**log_extra, "step": "complete", "outcome": result.outcome,
                       "compliant": result.compliant, "non_compliant": result.non_compliant,
                       "failed_fetch": result.failed_fetch, "duration_ms": result.duration_ms})
    return result
