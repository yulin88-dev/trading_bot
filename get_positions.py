"""List open Alpaca paper-trading positions with a Market Value column
and a Totals row for Market Value + unrealized P&L across all positions.

Env vars required: ALPACA_API_KEY, ALPACA_SECRET_KEY.
"""
from __future__ import annotations

import os
import sys

from alpaca.trading.client import TradingClient


def _fmt_currency(v: float) -> str:
    return f"${v:,.2f}"


def _fmt_pct(v: float) -> str:
    return f"{v:+.2f}%"


def main() -> int:
    try:
        api_key = os.environ["ALPACA_API_KEY"]
        secret_key = os.environ["ALPACA_SECRET_KEY"]
    except KeyError as missing:
        print(f"error: {missing} is not set in the environment", file=sys.stderr)
        return 2

    client = TradingClient(api_key, secret_key, paper=True)
    positions = client.get_all_positions()
    if not positions:
        print("No open positions.")
        return 0

    header = (
        f"{'Symbol':<8} {'Qty':>8} {'Avg Entry':>12} {'Current':>10} "
        f"{'Market Value':>14} {'P&L':>12} {'P&L %':>8}"
    )
    print(header)
    print("-" * len(header))

    total_market_value = 0.0
    total_pl = 0.0
    total_cost_basis = 0.0

    for p in positions:
        qty = float(p.qty)
        avg_entry = float(p.avg_entry_price)
        current = float(p.current_price)
        market_value = float(p.market_value) if p.market_value is not None else qty * current
        pl = float(p.unrealized_pl)
        plpc = float(p.unrealized_plpc) * 100.0

        total_market_value += market_value
        total_pl += pl
        total_cost_basis += qty * avg_entry

        print(
            f"{p.symbol:<8} {qty:>8.0f} {_fmt_currency(avg_entry):>12} "
            f"{_fmt_currency(current):>10} {_fmt_currency(market_value):>14} "
            f"{_fmt_currency(pl):>12} {_fmt_pct(plpc):>8}"
        )

    # Portfolio-wide P&L % is based on total cost basis.
    total_plpc = (
        (total_pl / total_cost_basis) * 100.0 if total_cost_basis else 0.0
    )

    print("-" * len(header))
    print(
        f"{'TOTAL':<8} {'':>8} {'':>12} {'':>10} "
        f"{_fmt_currency(total_market_value):>14} "
        f"{_fmt_currency(total_pl):>12} {_fmt_pct(total_plpc):>8}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
