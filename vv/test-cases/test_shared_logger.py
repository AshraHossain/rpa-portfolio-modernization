"""Unit tests for shared JSON logger — VVP-001 UT-001."""
import json
import logging
import io
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "portfolio"))

from shared.logger import get_logger, JsonFormatter


def test_json_formatter_output_is_valid_json():
    logger = get_logger("TEST-BOT", "DEBUG")
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

    logger.info("Test message", extra={"bot_id": "TEST-BOT", "run_id": "abc-123", "step": "test"})

    output = stream.getvalue().strip()
    parsed = json.loads(output)
    assert parsed["message"] == "Test message"
    assert parsed["level"] == "INFO"
    assert parsed["bot_id"] == "TEST-BOT"
    assert parsed["run_id"] == "abc-123"
    assert parsed["step"] == "test"
    assert "timestamp" in parsed


def test_json_formatter_includes_exception_info():
    logger = get_logger("TEST-BOT-EXC", "DEBUG")
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

    try:
        raise ValueError("test error")
    except ValueError:
        logger.error("Caught exception", extra={"bot_id": "TEST-BOT-EXC"}, exc_info=True)

    output = stream.getvalue().strip()
    parsed = json.loads(output)
    assert "exception" in parsed
    assert "ValueError" in parsed["exception"]


def test_get_logger_returns_same_instance():
    logger1 = get_logger("SINGLETON-BOT")
    logger2 = get_logger("SINGLETON-BOT")
    assert logger1 is logger2


def test_logger_does_not_add_duplicate_handlers():
    logger = get_logger("DEDUP-BOT")
    initial_count = len(logger.handlers)
    get_logger("DEDUP-BOT")  # call again
    assert len(logger.handlers) == initial_count
