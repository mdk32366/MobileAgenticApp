"""
Background scheduler — runs independently of the Streamlit UI.
Start with: python scheduler/scheduler.py
In Docker, this runs as a second process alongside Streamlit.
"""

import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

from integrations.tasks_db import list_tasks, cancel_task, add_notification
from integrations.alpaca import get_stock_price, place_stock_order
from integrations.gmail import send_delivery_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [SCHEDULER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)


def check_price_watch(task: dict) -> None:
    """Evaluate a price_watch task and trigger alert if threshold crossed."""
    try:
        config    = json.loads(task.get("config") or "{}")
        symbol    = config.get("symbol", "")
        threshold = float(config.get("threshold", 0))
        direction = config.get("direction", "below")
        action    = config.get("action", "notify only")

        if not symbol:
            return

        result = get_stock_price(symbol)
        # Parse price from result string like "📈 AAPL: $215.34 ..."
        import re
        match = re.search(r"\$(\d+\.?\d*)", result)
        if not match:
            return

        price = float(match.group(1))
        triggered = (direction == "below" and price < threshold) or \
                    (direction == "above" and price > threshold)

        if triggered:
            msg = (f"🚨 Price alert! {symbol} is ${price:.2f} "
                   f"({direction} your ${threshold:.0f} threshold).")
            log.info(msg)
            add_notification({"message": msg, "type": "alert"})

            # Send email alert
            send_delivery_email(
                subject=f"🚨 Price Alert: {symbol} hit ${price:.2f}",
                body=msg,
            )

            # Auto-buy if configured
            if action == "auto-buy 1 share":
                log.info(f"Auto-buying 1 share of {symbol}")
                place_stock_order(symbol=symbol, qty=1, side="buy")

    except Exception as e:
        log.error(f"Error checking price watch {task['id']}: {e}")


def run_scheduler():
    log.info("Scheduler started. Polling every 60 seconds.")
    while True:
        try:
            tasks = list_tasks()
            for task in tasks:
                if task.get("task_type") == "price_watch":
                    check_price_watch(task)
            log.info(f"Checked {len(tasks)} tasks.")
        except Exception as e:
            log.error(f"Scheduler error: {e}")

        time.sleep(60)  # Poll every minute


if __name__ == "__main__":
    run_scheduler()
