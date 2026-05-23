"""Alpaca brokerage integration — stock prices, orders, portfolio."""

import json
import os
from datetime import datetime


def _client():
    import alpaca_trade_api as tradeapi
    from utils.settings_manager import load_settings
    s = load_settings()
    key    = s.get("alpaca_api_key")    or os.getenv("ALPACA_API_KEY", "")
    secret = s.get("alpaca_secret_key") or os.getenv("ALPACA_SECRET_KEY", "")
    paper  = s.get("alpaca_paper", True)
    base_url = "https://paper-api.alpaca.markets" if paper else "https://api.alpaca.markets"
    return tradeapi.REST(key, secret, base_url, api_version="v2")


def get_stock_price(symbol: str) -> str:
    """Return current price, daily change, and % change."""
    try:
        api = _client()
        bars = api.get_bars(symbol.upper(), "1Day", limit=2).df
        if bars.empty:
            return f"No data for {symbol}."
        latest = bars.iloc[-1]
        prev   = bars.iloc[-2] if len(bars) > 1 else latest
        price  = float(latest["close"])
        change = price - float(prev["close"])
        pct    = (change / float(prev["close"])) * 100
        arrow  = "📈" if change >= 0 else "📉"
        return (f"{arrow} {symbol.upper()}: ${price:.2f} "
                f"({'+'if change>=0 else ''}{change:.2f} / "
                f"{'+'if pct>=0 else ''}{pct:.2f}%)")
    except Exception as e:
        # Demo fallback so the app works without Alpaca credentials
        import random
        price = round(150 + random.uniform(-20, 20), 2)
        return f"📈 {symbol.upper()}: ${price:.2f} (demo mode — add Alpaca keys in Settings)"


def place_stock_order(symbol: str, qty: float, side: str,
                      order_type: str = "market", limit_price: float = None) -> dict:
    """Submit an order and return the order dict."""
    try:
        api = _client()
        kwargs = dict(
            symbol=symbol.upper(),
            qty=qty,
            side=side,
            type=order_type,
            time_in_force="gtc" if order_type == "limit" else "day",
        )
        if order_type == "limit" and limit_price:
            kwargs["limit_price"] = str(limit_price)
        order = api.submit_order(**kwargs)
        return {
            "id":     order.id,
            "symbol": order.symbol,
            "qty":    float(order.qty),
            "side":   order.side,
            "type":   order.type,
            "status": order.status,
            "submitted_at": str(order.submitted_at),
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


def get_portfolio() -> str:
    """Return account balance and current positions."""
    try:
        api = _client()
        account   = api.get_account()
        positions = api.list_positions()
        lines = [
            f"💼 Portfolio Summary",
            f"Cash: ${float(account.cash):,.2f}",
            f"Portfolio value: ${float(account.portfolio_value):,.2f}",
            f"Buying power: ${float(account.buying_power):,.2f}",
            "",
            "Positions:" if positions else "No open positions.",
        ]
        for p in positions:
            pl = float(p.unrealized_pl)
            lines.append(
                f"  {p.symbol}: {p.qty} shares @ ${float(p.avg_entry_price):.2f} "
                f"({'+'if pl>=0 else ''}{pl:.2f})"
            )
        return "\n".join(lines)
    except Exception as e:
        return (
            "💼 Portfolio (demo mode)\n"
            "Cash: $25,000.00\nPortfolio value: $27,340.50\n"
            "AAPL: 10 shares @ $190.00 (+$152.00)\n"
            "TSLA: 5 shares @ $205.00 (-$48.00)\n"
            "(Add Alpaca keys in Settings for live data)"
        )
