<<<<<<< HEAD
# Binance Futures Testnet Trading Bot

A small Python 3 CLI app that places **MARKET** and **LIMIT** orders on Binance USD-M Futures Testnet, with validation, structured code, and logging.

## What it does

- Places **BUY** and **SELL** orders
- Supports **MARKET** and **LIMIT**
- Validates CLI input
- Logs requests, responses, and errors to a file
- Handles API and network errors cleanly

## Project structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  README.md
  requirements.txt
  logs/
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables:

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
export BINANCE_BASE_URL="https://testnet.binancefuture.com"
```

> Binance's official USD-M Futures docs currently show the testnet REST base URL as `https://demo-fapi.binance.com`, while your task prompt specifies `https://testnet.binancefuture.com`. The app keeps the base URL configurable so either can be used depending on the account/setup. The code defaults to the prompt's URL.

## Run examples

Market order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Limit order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

Custom log file:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market.log
```

Dry run:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

## Assumptions

- This is for **USD-M Futures** testnet only.
- Symbols are expected to be USDT-margined futures symbols such as `BTCUSDT`.
- For LIMIT orders, `timeInForce=GTC` is used by default.
- `avgPrice` may not always be returned by Binance; the app prints `N/A` when absent.
- Logs are written to `logs/trading_bot.log` by default.

## How logging works

The app logs:

- validated input
- outgoing requests
- response status / body
- exceptions and stack traces for failures

## Generating the required log files

Run one MARKET order and one LIMIT order using valid testnet credentials.  
The resulting log file will contain both request and response entries.

Example:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

## Notes

- The app uses direct REST calls via `requests`.
- Signed endpoints include `timestamp`, `recvWindow`, and an HMAC SHA256 `signature`.
- A server-time sync call is attempted before order placement to reduce timestamp errors.
=======
# binance-trading-bot
>>>>>>> 61f91b8fb09843b03816d604b53286d0be55bbe4
