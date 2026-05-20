"""
Binance Futures Testnet API client.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests


class BinanceAPIError(RuntimeError):
    """Raised when Binance returns an API error."""


@dataclass
class OrderResult:
    raw: Dict[str, Any]

    @property
    def order_id(self) -> Any:
        return self.raw.get("orderId")

    @property
    def status(self) -> Any:
        return self.raw.get("status")

    @property
    def executed_qty(self) -> Any:
        return self.raw.get("executedQty")

    @property
    def avg_price(self) -> Any:
        return self.raw.get("avgPrice") or self.raw.get("averagePrice") or self.raw.get("priceAvg")


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        recv_window: int = 5000,
        timeout: int = 20,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required.")
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip().encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout
        self.logger = logger or logging.getLogger("trading_bot")
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})
        self._time_offset_ms = 0

    def sync_time(self) -> int:
        """Sync local clock offset against server time."""
        data = self._public_request("GET", "/fapi/v1/time")
        server_time = int(data["serverTime"])
        local_time = int(time.time() * 1000)
        self._time_offset_ms = server_time - local_time
        self.logger.info("Time synced. server_time=%s local_time=%s offset_ms=%s", server_time, local_time, self._time_offset_ms)
        return self._time_offset_ms

    def _timestamp(self) -> int:
        return int(time.time() * 1000) + self._time_offset_ms

    def _sign(self, params: Dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()

    def _public_request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        try:
            response = self.session.request(method, url, params=params, timeout=self.timeout)
            self.logger.info("PUBLIC %s %s params=%s status=%s", method, path, params, response.status_code)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            self.logger.exception("Network/public request failed: %s", exc)
            raise
        except ValueError as exc:
            self.logger.exception("Invalid JSON from public endpoint: %s", exc)
            raise

    def _signed_request(self, method: str, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        payload = dict(params)
        payload["timestamp"] = self._timestamp()
        payload["recvWindow"] = self.recv_window
        signature = self._sign(payload)
        payload["signature"] = signature

        url = f"{self.base_url}{path}"
        safe_payload = {k: v for k, v in payload.items() if k != "signature"}
        self.logger.info("SIGNED %s %s params=%s", method, path, safe_payload)

        try:
            response = self.session.request(method, url, params=payload, timeout=self.timeout)
            self.logger.info("SIGNED RESPONSE %s %s status=%s body=%s", method, path, response.status_code, response.text)
            data = response.json()
        except requests.RequestException as exc:
            self.logger.exception("Network/signed request failed: %s", exc)
            raise
        except ValueError as exc:
            self.logger.exception("Invalid JSON response from Binance: %s", exc)
            raise

        if response.status_code >= 400 or (isinstance(data, dict) and data.get("code") not in (None, 0)):
            message = data.get("msg") if isinstance(data, dict) else response.text
            raise BinanceAPIError(f"Binance API error: {message}")

        return data

    def get_exchange_info(self) -> Dict[str, Any]:
        return self._public_request("GET", "/fapi/v1/exchangeInfo")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
        new_order_resp_type: str = "RESULT",
    ) -> OrderResult:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": new_order_resp_type,
        }

        if order_type == "LIMIT":
            params["timeInForce"] = time_in_force
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price

        result = self._signed_request("POST", "/fapi/v1/order", params)
        return OrderResult(raw=result)
