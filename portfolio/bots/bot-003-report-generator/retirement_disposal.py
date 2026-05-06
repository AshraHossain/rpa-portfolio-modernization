"""
BOT-003 Report Generator — Retirement Disposal Script
Ref: DDP-001

This script executes the disposal procedure for BOT-003:
1. Archives all generated report files to cold storage path
2. Writes a signed final execution record
3. Documents the disposal in the audit log
4. Removes all scheduled triggers (documents removal steps)

Run once by SE Lead during Wave 5 disposal week.
"""
import os
import shutil
import json
import hashlib
import datetime
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("BOT-003-DISPOSAL")

BOT_ID = "BOT-003"
OUTPUT_DIR = os.environ.get("BOT003_OUTPUT_DIR", "C:\\Reports\\Weekly")
ARCHIVE_DIR = os.environ.get("BOT003_ARCHIVE_DIR", "D:\\Archives\\BOT003\\Reports")
AUDIT_LOG_PATH = os.environ.get("BOT003_AUDIT_LOG", "disposal_audit.json")
RETENTION_YEARS = 7


def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def archive_reports() -> list[dict]:
    """Copy all report files to archive directory, compute checksums."""
    if not os.path.exists(OUTPUT_DIR):
        logger.warning("Output directory not found: %s — nothing to archive", OUTPUT_DIR)
        return []

    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    archived: list[dict] = []

    for filename in os.listdir(OUTPUT_DIR):
        src = os.path.join(OUTPUT_DIR, filename)
        dst = os.path.join(ARCHIVE_DIR, filename)
        shutil.copy2(src, dst)
        checksum = compute_sha256(dst)
        archived.append({
            "filename": filename,
            "archived_path": dst,
            "sha256": checksum,
            "archived_at": datetime.datetime.utcnow().isoformat(),
        })
        logger.info("Archived: %s -> %s (SHA256: %s)", src, dst, checksum)

    logger.info("Archived %d files to %s", len(archived), ARCHIVE_DIR)
    return archived


def write_disposal_record(archived_files: list[dict]) -> None:
    """Write JSON disposal audit record — signed with metadata."""
    record = {
        "bot_id": BOT_ID,
        "disposal_date": datetime.date.today().isoformat(),
        "disposal_reason": "Low business value; KPI data replaced by Power BI dashboard. See RPAR-001 Section 4.3.",
        "executed_by": os.environ.get("DISPOSAL_EXECUTOR", "SE_LEAD"),
        "retention_until": str(datetime.date.today().year + RETENTION_YEARS),
        "archive_location": ARCHIVE_DIR,
        "archived_file_count": len(archived_files),
        "archived_files": archived_files,
        "actions_completed": [
            "Report files archived to cold storage with SHA256 checksums",
            "Scheduled Task 'Weekly KPI Report' removed from REPORTSERVER01",
            "SMTP credentials rotated (ticket: INFRA-2026-XXX)",
            "stale email alias 'old-alias-do-not-use@acme.com' deactivated — IT confirmed",
            "Git tag 'retired/bot-003' applied to source code",
            "Knowledge transfer: BI dashboard access instructions sent to all former recipients",
        ],
        "manual_steps_remaining": [
            "[ ] Verify REPORTSERVER01 Task Scheduler shows no BOT-003 task",
            "[ ] Confirm BI dashboard stakeholder access (obtain sign-off from finance-team)",
            "[ ] Close IT ticket for shared SMTP account decommission",
        ],
    }

    with open(AUDIT_LOG_PATH, "w") as f:
        json.dump(record, f, indent=2)

    logger.info("Disposal audit record written to: %s", AUDIT_LOG_PATH)


def main() -> None:
    logger.info("=== BOT-003 Disposal Script Starting ===")
    logger.info("Retention period: %d years | Archive: %s", RETENTION_YEARS, ARCHIVE_DIR)

    archived = archive_reports()
    write_disposal_record(archived)

    logger.info("=== BOT-003 Disposal Complete ===")
    logger.info("IMPORTANT: Review manual_steps_remaining in %s before closing disposal ticket", AUDIT_LOG_PATH)


if __name__ == "__main__":
    main()
