"""
Input validation helpers.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation


SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValueError("Symbol is required.")
    normalized = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(normalized):
        raise ValueError("Symbol must be uppercase alphanumeric, e.g. BTCUSDT.")
    if not normalized.endswith("USDT"):
        raise ValueError("This tool is intended for USDT-M futures symbols (e.g. BTCUSDT).")
    return normalized


def validate_side(side: str) -> str:
    if not side:
        raise ValueError("Side is required.")
    normalized = side.strip().upper()
    if normalized not in {"BUY", "SELL"}:
        raise ValueError("Side must be BUY or SELL.")
    return normalized


def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValueError("Order type is required.")
    normalized = order_type.strip().upper()
    if normalized not in {"MARKET", "LIMIT"}:
        raise ValueError("Order type must be MARKET or LIMIT.")
    return normalized


def validate_positive_decimal(value: str, field_name: str) -> str:
    if value is None:
        raise ValueError(f"{field_name} is required.")
    try:
        decimal_value = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field_name} must be a valid number.") from None

    if decimal_value <= 0:
        raise ValueError(f"{field_name} must be greater than 0.")
    return format(decimal_value, "f")


def validate_limit_order_params(order_type: str, price: str | None) -> str | None:
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        return validate_positive_decimal(price, "Price")
    return None
