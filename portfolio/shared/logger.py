"""Structured JSON logger for all bots."""
import logging
import json
import time
from typing import Any


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": record.levelname,
            "bot_id": getattr(record, "bot_id", "UNKNOWN"),
            "run_id": getattr(record, "run_id", None),
            "step": getattr(record, "step", None),
            "outcome": getattr(record, "outcome", None),
            "message": record.getMessage(),
        }
        # include any extra structured fields
        for key, val in record.__dict__.items():
            if key not in ("bot_id", "run_id", "step", "outcome",
                           "msg", "args", "levelname", "levelno", "pathname",
                           "filename", "module", "exc_info", "exc_text",
                           "stack_info", "lineno", "funcName", "created",
                           "msecs", "relativeCreated", "thread", "threadName",
                           "processName", "process", "name", "message"):
                log_entry[key] = val
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)


def get_logger(bot_id: str, log_level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(bot_id)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    return logger
