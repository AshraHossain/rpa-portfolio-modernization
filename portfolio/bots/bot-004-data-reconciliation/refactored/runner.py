"""BOT-004 Data Reconciliation — cloud-native, event-driven, O(n log n) pandas merge."""
from __future__ import annotations
import uuid
import time
import logging
import io
import asyncio
from dataclasses import dataclass, field
from typing import Any

import pandas as pd
import asyncpg
import redis.asyncio as aioredis

from shared.http_client import ApiClient

logger = logging.getLogger("BOT-004")

REQUIRED_ERP_COLS = {"transaction_id", "gl_account", "debit", "credit",
                     "posting_date", "reference", "description"}
REQUIRED_BANK_COLS = {"date", "description", "debit", "credit", "balance", "reference_no"}


@dataclass
class RunResult:
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    erp_total: int = 0
    bank_total: int = 0
    matched: int = 0
    unmatched_erp: int = 0
    unmatched_bank: int = 0
    match_rate: float = 0.0
    duration_ms: float = 0.0

    @property
    def outcome(self) -> str:
        if self.match_rate >= 0.99:
            return "success"
        if self.match_rate >= 0.95:
            return "partial"
        return "failed"


def validate_erp_schema(df: pd.DataFrame) -> None:
    missing = REQUIRED_ERP_COLS - set(df.columns)
    if missing:
        raise ValueError(f"ERP data missing required columns: {missing}")


def validate_bank_schema(df: pd.DataFrame) -> None:
    missing = REQUIRED_BANK_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Bank data missing required columns: {missing}")


def load_erp_data(raw_records: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(raw_records)
    validate_erp_schema(df)
    df["amount"] = df["debit"].fillna(0).astype(float) - df["credit"].fillna(0).astype(float)
    df["posting_date"] = pd.to_datetime(df["posting_date"])
    df = df.rename(columns={"reference": "reference_key"})
    return df[["transaction_id", "reference_key", "amount", "posting_date", "description"]]


def load_bank_data(csv_content: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(csv_content))
    validate_bank_schema(df)
    df["amount"] = df["credit"].fillna(0).astype(float) - df["debit"].fillna(0).astype(float)
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")
    df = df.rename(columns={"reference_no": "reference_key"})
    return df[["reference_key", "amount", "date", "description"]]


def reconcile(
    erp_df: pd.DataFrame,
    bank_df: pd.DataFrame,
    tolerance: float = 0.05,
    require_reference: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """O(n log n) merge-based reconciliation. Returns (matched, unmatched_erp, unmatched_bank)."""
    if require_reference:
        erp_df = erp_df.dropna(subset=["reference_key"])
        bank_df = bank_df.dropna(subset=["reference_key"])

    merged = pd.merge(
        erp_df, bank_df,
        on="reference_key",
        how="outer",
        suffixes=("_erp", "_bank"),
        indicator=True,
    )

    both = merged[merged["_merge"] == "both"].copy()
    both["delta"] = (both["amount_erp"] - both["amount_bank"]).abs()
    matched = both[both["delta"] <= tolerance].copy()
    unmatched_both = both[both["delta"] > tolerance]

    unmatched_erp = pd.concat([
        merged[merged["_merge"] == "left_only"][["reference_key", "amount_erp"]],
        unmatched_both[["reference_key", "amount_erp"]],
    ], ignore_index=True)

    unmatched_bank = pd.concat([
        merged[merged["_merge"] == "right_only"][["reference_key", "amount_bank"]],
        unmatched_both[["reference_key", "amount_bank"]],
    ], ignore_index=True)

    return matched, unmatched_erp, unmatched_bank


async def fetch_erp_gl_entries(client: ApiClient, date_from: str, date_to: str) -> list[dict]:
    all_records: list[dict] = []
    offset = 0
    limit = 500
    while True:
        resp = await client.get(
            f"/api/v1/gl/entries?date_from={date_from}&date_to={date_to}&limit={limit}&offset={offset}"
        )
        data = resp.json()
        records = data.get("entries", [])
        all_records.extend(records)
        if len(records) < limit:
            break
        offset += limit
    return all_records


async def fetch_bank_csv(config: Any) -> str:
    """Download latest bank statement CSV from SFTP. Returns CSV content as string."""
    import asyncssh
    async with asyncssh.connect(
        config.bank_sftp_host,
        username=config.bank_sftp_user,
        client_keys=[config.bank_sftp_key_path],
        known_hosts=None,
    ) as conn:
        async with conn.start_sftp_client() as sftp:
            files = await sftp.listdir(config.bank_sftp_remote_path)
            csv_files = sorted([f for f in files if f.endswith(".csv")], reverse=True)
            if not csv_files:
                raise FileNotFoundError("No CSV files on bank SFTP")
            latest = f"{config.bank_sftp_remote_path}/{csv_files[0]}"
            async with sftp.open(latest, "r") as f:
                return await f.read()


async def publish_result_event(redis_url: str, result: RunResult) -> None:
    client = aioredis.from_url(redis_url)
    try:
        await client.xadd("rpa:recon:results", {
            "run_id": result.run_id,
            "match_rate": str(result.match_rate),
            "matched_count": str(result.matched),
            "unmatched_erp": str(result.unmatched_erp),
            "unmatched_bank": str(result.unmatched_bank),
            "outcome": result.outcome,
        }, maxlen=10_000, approximate=True)
    finally:
        await client.aclose()


async def run(config: Any, date_from: str, date_to: str) -> RunResult:
    result = RunResult()
    start = time.monotonic()
    log_extra = {"bot_id": "BOT-004", "run_id": result.run_id}

    logger.info("Starting reconciliation run",
                extra={**log_extra, "step": "start", "date_from": date_from, "date_to": date_to})

    async with ApiClient(
        base_url=config.erp_base_url,
        token_url=config.erp_token_url,
        client_id=config.erp_client_id,
        client_secret=config.erp_client_secret,
    ) as erp_client:
        erp_records, bank_csv = await asyncio.gather(
            fetch_erp_gl_entries(erp_client, date_from, date_to),
            fetch_bank_csv(config),
        )

    erp_df = load_erp_data(erp_records)
    bank_df = load_bank_data(bank_csv)
    result.erp_total = len(erp_df)
    result.bank_total = len(bank_df)

    logger.info("Data loaded",
                extra={**log_extra, "step": "load",
                       "erp_rows": result.erp_total, "bank_rows": result.bank_total})

    matched_df, unmatched_erp_df, unmatched_bank_df = reconcile(
        erp_df, bank_df,
        tolerance=config.recon_match_tolerance,
        require_reference=config.recon_require_reference,
    )

    result.matched = len(matched_df)
    result.unmatched_erp = len(unmatched_erp_df)
    result.unmatched_bank = len(unmatched_bank_df)
    result.match_rate = result.matched / result.erp_total if result.erp_total > 0 else 0.0

    logger.info("Reconciliation complete",
                extra={**log_extra, "step": "reconcile",
                       "matched": result.matched, "unmatched_erp": result.unmatched_erp,
                       "unmatched_bank": result.unmatched_bank,
                       "match_rate": f"{result.match_rate:.4f}"})

    await publish_result_event(config.redis_url, result)
    logger.info("Result event published", extra={**log_extra, "step": "publish"})

    result.duration_ms = (time.monotonic() - start) * 1000
    logger.info("Run complete",
                extra={**log_extra, "step": "complete", "outcome": result.outcome,
                       "duration_ms": result.duration_ms})
    return result
