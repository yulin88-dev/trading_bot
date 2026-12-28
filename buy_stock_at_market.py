"""Submit a market-on-open BUY order for a given symbol and quantity.

Usage:
    python3 buy_stock_at_market.py TSLA 5         # positional args
    python3 buy_stock_at_market.py --symbol TSLA --qty 5
    python3 buy_stock_at_market.py                # falls back to interactive prompts

Env vars required: ALPACA_API_KEY, ALPACA_SECRET_KEY (paper account).
"""
from __future__ import annotations

import argparse
import os
import sys

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest


def _prompt(label: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{label}{suffix}: ").strip()
        if value:
            return value
        if default is not None:
            return default


def _parse_args(argv: list[str]) -> tuple[str, int]:
    parser = argparse.ArgumentParser(
        description="Submit a market-on-open BUY order to Alpaca paper account."
    )
    parser.add_argument(
        "symbol", nargs="?", help="Ticker symbol (e.g. TSLA, BRK.B)"
    )
    parser.add_argument(
        "qty", nargs="?", type=int, help="Number of shares to buy"
    )
    parser.add_argument("--symbol", dest="symbol_opt", help="Same as positional symbol")
    parser.add_argument("--qty", dest="qty_opt", type=int, help="Same as positional qty")
    args = parser.parse_args(argv)

    symbol = args.symbol_opt or args.symbol
    qty = args.qty_opt if args.qty_opt is not None else args.qty

    if not symbol:
        symbol = _prompt("Symbol")
    if qty is None:
        qty = int(_prompt("Quantity"))

    symbol = symbol.strip().upper()
    if qty <= 0:
        raise ValueError(f"qty must be positive; got {qty}")
    return symbol, qty


def main(argv: list[str] | None = None) -> int:
    try:
        api_key = os.environ["ALPACA_API_KEY"]
        secret_key = os.environ["ALPACA_SECRET_KEY"]
    except KeyError as missing:
        print(f"error: {missing} is not set in the environment", file=sys.stderr)
        return 2

    symbol, qty = _parse_args(argv if argv is not None else sys.argv[1:])
    client = TradingClient(api_key, secret_key, paper=True)
    order = MarketOrderRequest(
        symbol=symbol,
        qty=qty,
        side=OrderSide.BUY,
        time_in_force=TimeInForce.OPG,  # market-on-open
    )
    result = client.submit_order(order)
    print(f"Order submitted: {result.id}, status: {result.status}, "
          f"symbol: {symbol}, qty: {qty}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
