"""Prometheus metrics factory — produces standard bot metrics."""
from prometheus_client import Counter, Histogram, Gauge

RUNS_TOTAL = Counter(
    "rpa_bot_runs_total",
    "Total bot executions by outcome",
    ["bot_id", "outcome"],
)

RUN_DURATION = Histogram(
    "rpa_bot_run_duration_seconds",
    "Bot run duration in seconds",
    ["bot_id"],
    buckets=[1, 5, 30, 60, 300, 600, float("inf")],
)

RECORDS_PROCESSED = Counter(
    "rpa_bot_records_processed_total",
    "Total records processed",
    ["bot_id"],
)

RECORDS_FAILED = Counter(
    "rpa_bot_records_failed_total",
    "Total records that failed processing",
    ["bot_id"],
)

LAST_RUN_TIMESTAMP = Gauge(
    "rpa_bot_last_run_timestamp",
    "Unix timestamp of last completed bot run",
    ["bot_id"],
)

BOT_HEALTH = Gauge(
    "rpa_bot_health",
    "Bot health: 1=healthy, 0=degraded",
    ["bot_id"],
)
