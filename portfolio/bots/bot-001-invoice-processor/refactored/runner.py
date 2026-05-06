"""BOT-001 Invoice Processor — core business logic (pure, testable functions)."""
from __future__ import annotations
import uuid
import time
import logging
from dataclasses import dataclass, field
from typing import Any

from shared.http_client import ApiClient

logger = logging.getLogger("BOT-001")


@dataclass
class Invoice:
    invoice_id: str
    vendor_id: str
    vendor_name: str
    amount: float
    currency: str
    invoice_date: str
    due_date: str


@dataclass
class RunResult:
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    total: int = 0
    succeeded: int = 0
    skipped_duplicate: int = 0
    failed: int = 0
    duration_ms: float = 0.0
    errors: list[dict[str, Any]] = field(default_factory=list)

    @property
    def outcome(self) -> str:
        if self.failed == 0:
            return "success"
        if self.succeeded > 0:
            return "partial"
        return "failed"


def parse_invoices(raw: list[dict[str, Any]]) -> list[Invoice]:
    """Convert raw API payload to typed Invoice objects; skip malformed records."""
    invoices: list[Invoice] = []
    for item in raw:
        try:
            invoices.append(Invoice(
                invoice_id=item["invoice_id"],
                vendor_id=item["vendor_id"],
                vendor_name=item["vendor_name"],
                amount=float(item["amount"]),
                currency=item["currency"],
                invoice_date=item["invoice_date"],
                due_date=item["due_date"],
            ))
        except (KeyError, ValueError, TypeError) as exc:
            logger.warning("Skipping malformed invoice record", extra={"error": str(exc), "raw": item})
    return invoices


async def fetch_pending_invoices(client: ApiClient, batch_size: int = 100) -> list[Invoice]:
    resp = await client.get(f"/api/v1/invoices?status=pending&limit={batch_size}")
    return parse_invoices(resp.json().get("invoices", []))


async def is_duplicate(erp_client: ApiClient, invoice_id: str) -> bool:
    resp = await erp_client.get(f"/api/v1/invoices?external_ref={invoice_id}")
    return resp.json().get("count", 0) > 0


async def post_invoice_to_erp(erp_client: ApiClient, invoice: Invoice, run_id: str) -> str:
    """Post invoice to ERP. Returns ERP reference ID."""
    payload = {
        "external_ref": invoice.invoice_id,
        "vendor_id": invoice.vendor_id,
        "amount": invoice.amount,
        "currency": invoice.currency,
        "invoice_date": invoice.invoice_date,
        "due_date": invoice.due_date,
        "gl_account": "5000",
        "submitted_by": "BOT-001",
        "run_id": run_id,
    }
    resp = await erp_client.post("/api/v1/invoices", json=payload)
    return resp.json()["erp_ref"]


async def run(config: Any) -> RunResult:
    """Main bot execution. Returns a structured RunResult."""
    result = RunResult()
    start = time.monotonic()

    log_extra = {"bot_id": "BOT-001", "run_id": result.run_id}

    logger.info("Starting invoice processor run", extra={**log_extra, "step": "start"})

    async with ApiClient(
        base_url=config.supplier_portal_base_url,
        token_url=config.supplier_portal_token_url,
        client_id=config.supplier_portal_client_id,
        client_secret=config.supplier_portal_client_secret,
    ) as supplier_client, ApiClient(
        base_url=config.erp_base_url,
        token_url=config.erp_token_url,
        client_id=config.erp_client_id,
        client_secret=config.erp_client_secret,
    ) as erp_client:

        invoices = await fetch_pending_invoices(supplier_client, config.invoice_batch_size)
        result.total = len(invoices)
        logger.info("Fetched invoices", extra={**log_extra, "step": "fetch", "count": result.total})

        for invoice in invoices:
            try:
                if await is_duplicate(erp_client, invoice.invoice_id):
                    logger.info(
                        "Skipping duplicate invoice",
                        extra={**log_extra, "step": "dedup",
                               "outcome": "skip", "invoice_id": invoice.invoice_id},
                    )
                    result.skipped_duplicate += 1
                    continue

                erp_ref = await post_invoice_to_erp(erp_client, invoice, result.run_id)
                logger.info(
                    "Posted invoice to ERP",
                    extra={**log_extra, "step": "post", "outcome": "success",
                           "invoice_id": invoice.invoice_id, "erp_ref": erp_ref,
                           "amount": invoice.amount},
                )
                result.succeeded += 1

            except Exception as exc:
                logger.error(
                    "Failed to process invoice",
                    extra={**log_extra, "step": "post", "outcome": "failure",
                           "invoice_id": invoice.invoice_id, "error": str(exc)},
                    exc_info=True,
                )
                result.failed += 1
                result.errors.append({"invoice_id": invoice.invoice_id, "error": str(exc)})

    result.duration_ms = (time.monotonic() - start) * 1000
    logger.info(
        "Invoice processor run complete",
        extra={**log_extra, "step": "complete", "outcome": result.outcome,
               "succeeded": result.succeeded, "failed": result.failed,
               "skipped": result.skipped_duplicate, "duration_ms": result.duration_ms},
    )
    return result
