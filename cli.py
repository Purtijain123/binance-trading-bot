"""
CLI entry point for the Binance Futures testnet trading bot.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from bot.client import BinanceAPIError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import OrderRequest, OrderService
from bot.validators import (
    validate_limit_order_params,
    validate_order_type,
    validate_positive_decimal,
    validate_side,
    validate_symbol,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Simplified Binance Futures Testnet trading bot.",
    )
    parser.add_argument("--symbol", required=True, help="USDT-M symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument("--base-url", default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"))
    parser.add_argument("--api-key", default=os.getenv("BINANCE_API_KEY"))
    parser.add_argument("--api-secret", default=os.getenv("BINANCE_API_SECRET"))
    parser.add_argument("--log-file", default=os.getenv("BINANCE_LOG_FILE", "logs/trading_bot.log"))
    parser.add_argument("--dry-run", action="store_true", help="Validate and print the payload without sending it")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logger = setup_logging(args.log_file)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_positive_decimal(args.quantity, "Quantity")
        price = validate_limit_order_params(order_type, args.price)

        if not args.api_key or not args.api_secret:
            raise ValueError("API key and secret are required. Set BINANCE_API_KEY and BINANCE_API_SECRET or pass them via CLI.")

        request = OrderRequest(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price)
        service = OrderService(
            BinanceFuturesClient(
                api_key=args.api_key,
                api_secret=args.api_secret,
                base_url=args.base_url,
                logger=logger,
            )
        )

        print(service.format_summary(request))
        logger.info("Validated request: %s", request)

        if args.dry_run:
            print("\nDry run enabled. No order was sent.")
            return 0

        # Sync time once to reduce timestamp-related failures.
        try:
            service.client.sync_time()
        except Exception as exc:
            logger.warning("Time sync failed, continuing with local time: %s", exc)

        result = service.place(request)
        print("\n" + service.format_result(result))
        print("\nSuccess: order placed successfully.")
        logger.info("Order placed successfully: %s", json.dumps(result.raw, indent=2))
        return 0

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        logger.exception("Unexpected failure: %s", exc)
        print(f"Failure: unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
