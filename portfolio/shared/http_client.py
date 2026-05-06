"""Retry-enabled async HTTP client shared by all bots."""
import httpx
from tenacity import (
    retry, stop_after_attempt, wait_exponential,
    retry_if_exception_type, before_sleep_log
)
import logging
from typing import Any

logger = logging.getLogger(__name__)

_RETRYABLE = (httpx.TimeoutException, httpx.NetworkError)


class ApiClient:
    """Thin wrapper around httpx.AsyncClient with OAuth2 token management and retry."""

    def __init__(
        self,
        base_url: str,
        token_url: str | None = None,
        client_id: str | None = None,
        client_secret: str | None = None,
        api_key: str | None = None,
        api_key_header: str = "X-API-Key",
        timeout: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._token_url = token_url
        self._client_id = client_id
        self._client_secret = client_secret
        self._api_key = api_key
        self._api_key_header = api_key_header
        self._timeout = timeout
        self._token: str | None = None
        self._client = httpx.AsyncClient(timeout=timeout, verify=True)

    async def _ensure_token(self) -> None:
        if self._api_key or not self._token_url:
            return
        resp = await self._client.post(
            self._token_url,
            data={"grant_type": "client_credentials",
                  "client_id": self._client_id,
                  "client_secret": self._client_secret},
        )
        resp.raise_for_status()
        self._token = resp.json()["access_token"]

    def _headers(self) -> dict[str, str]:
        if self._api_key:
            return {self._api_key_header: self._api_key}
        return {"Authorization": f"Bearer {self._token}"}

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type(_RETRYABLE),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    async def get(self, path: str, **kwargs: Any) -> httpx.Response:
        await self._ensure_token()
        resp = await self._client.get(
            f"{self._base_url}{path}", headers=self._headers(), **kwargs
        )
        if resp.status_code == 401:
            self._token = None
            await self._ensure_token()
            resp = await self._client.get(
                f"{self._base_url}{path}", headers=self._headers(), **kwargs
            )
        resp.raise_for_status()
        return resp

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type(_RETRYABLE),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    async def post(self, path: str, **kwargs: Any) -> httpx.Response:
        await self._ensure_token()
        resp = await self._client.post(
            f"{self._base_url}{path}", headers=self._headers(), **kwargs
        )
        resp.raise_for_status()
        return resp

    async def patch(self, path: str, **kwargs: Any) -> httpx.Response:
        await self._ensure_token()
        resp = await self._client.patch(
            f"{self._base_url}{path}", headers=self._headers(), **kwargs
        )
        resp.raise_for_status()
        return resp

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "ApiClient":
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.close()
