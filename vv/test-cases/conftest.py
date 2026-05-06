"""Shared pytest configuration for all V&V test cases."""
import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "asyncio: mark test as async")


# Global asyncio mode
pytest_plugins = ["pytest_asyncio"]
