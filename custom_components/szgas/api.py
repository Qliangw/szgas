"""Async client for the Suzhou Gas WeChat H5 API.

数据接口无状态：只需客户号 custId，无需 Cookie / 微信授权。
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

import aiohttp

from .const import (
    BASE_URL,
    PATH_CUST_INFO,
    PATH_NB_INFO,
    REFERER,
    USER_AGENT,
)

_LOGGER = logging.getLogger(__name__)


class SzgasError(Exception):
    """Base error for the Suzhou Gas integration."""


class SzgasConnectionError(SzgasError):
    """Portal unreachable or returned a server error."""


class SzgasApiError(SzgasError):
    """Portal returned an application error (bad custid etc.)."""


class SzgasApiClient:
    """Minimal stateless client: custId is the only credential."""

    def __init__(self, session: aiohttp.ClientSession, custid: str) -> None:
        self._session = session
        self.custid = custid

    async def _get(self, path: str) -> dict[str, Any]:
        url = f"{BASE_URL}{path}"
        params = {"custId": self.custid}
        headers = {
            "Accept": "application/json, text/plain, */*",
            "User-Agent": USER_AGENT,
            "Referer": REFERER,
            "X-Requested-With": "com.tencent.mm",
        }
        try:
            async with self._session.request(
                "GET",
                url,
                params=params,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                if response.status >= 500:
                    raise SzgasConnectionError(f"HTTP {response.status}")
                text = (await response.text()).strip()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise SzgasConnectionError("portal unreachable") from err

        if not text:
            raise SzgasApiError(f"{path}: empty body")
        try:
            body = json.loads(text)
        except ValueError as err:
            raise SzgasApiError(f"{path}: non-JSON body") from err
        if body.get("code") != 0:
            raise SzgasApiError(
                f"{path}: {body.get('msg') or body.get('code')}"
            )
        return body

    async def async_get_snapshot(self) -> dict[str, Any]:
        """Fetch customer info + NB daily records and normalize.

        Returns dict with keys: cust (raw), nb (raw), latest (newest NB
        record or None), yesterday (second record or None).
        """
        cust, nb = await asyncio.gather(
            self._get(PATH_CUST_INFO), self._get(PATH_NB_INFO)
        )
        records = (nb.get("records") or [])
        return {
            "cust": cust,
            "nb": nb,
            "latest": records[0] if records else None,
            "yesterday": records[1] if len(records) > 1 else None,
        }
