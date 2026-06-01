"""
client.py
Low-level Binance Futures Testnet REST client.
Handles authentication (HMAC-SHA256), request dispatch, and error surfacing.
"""

import hashlib
import hmac
import os
import time
from typing import Any, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
TIMEOUT = 10  # seconds

logger = setup_logger("client")


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
    ):
        self.api_key = api_key or os.environ.get("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.environ.get("BINANCE_API_SECRET", "")

        if not self.api_key or not self.api_secret:
            raise EnvironmentError(
                "API credentials missing. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "environment variables, or pass them explicitly."
            )

        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    # ------------------------------------------------------------------
    # Auth helpers
    # ------------------------------------------------------------------

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    # ------------------------------------------------------------------
    # HTTP dispatch
    # ------------------------------------------------------------------

    def _request(self, method: str, endpoint: str, params: dict = None, signed: bool = True) -> Any:
        params = params or {}

        if signed:
            params["timestamp"] = self._timestamp()
            params["signature"] = self._sign(params)

        url = f"{BASE_URL}{endpoint}"

        logger.debug(f"→ {method.upper()} {url} | params: {self._safe_params(params)}")

        try:
            response = self.session.request(
                method,
                url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() == "POST" else None,
                timeout=TIMEOUT,
            )
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Network connection error: {e}")
            raise ConnectionError(f"Could not connect to Binance Testnet: {e}") from e
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise TimeoutError(f"Request to {url} timed out after {TIMEOUT}s.")

        logger.debug(f"← HTTP {response.status_code} | body: {response.text[:500]}")

        data = response.json()

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(code=data["code"], message=data.get("msg", "Unknown error"))

        return data

    def _safe_params(self, params: dict) -> dict:
        """Return params with signature redacted for safe logging."""
        safe = dict(params)
        if "signature" in safe:
            safe["signature"] = "***"
        return safe

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_server_time(self) -> int:
        """Fetch server time (ms). Useful for debugging clock skew."""
        data = self._request("GET", "/fapi/v1/time", signed=False)
        return data["serverTime"]

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Place a Futures order on Binance Testnet.

        Args:
            symbol:        e.g. "BTCUSDT"
            side:          "BUY" or "SELL"
            order_type:    "MARKET" or "LIMIT"
            quantity:      order quantity
            price:         required for LIMIT orders
            time_in_force: "GTC" (default), "IOC", "FOK"

        Returns:
            Raw order response dict from Binance.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price must be provided for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
