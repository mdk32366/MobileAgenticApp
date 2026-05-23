"""Orders page — history of all executed trades and purchases."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from integrations.tasks_db import list_orders

STATUS_STYLE = {
    "filled":    ("✅", "order-status-filled",   "#22c55e"),
    "submitted": ("⏳", "order-status-pending",  "#f59e0b"),
    "pending":   ("⏳", "order-status-pending",  "#f59e0b"),
    "canceled":  ("❌", "order-status-canceled", "#ef4444"),
    "error":     ("❌", "order-status-canceled", "#ef4444"),
}

SERVICE_ICON = {
    "alpaca":  "📈",
    "amazon":  "📦",
    "amadeus": "✈️",
}


def render_orders():
    st.markdown("""
        <div class="app-header">
            <div class="status-dot"></div>
            <h1>📦 Order History</h1>
        </div>
    """, unsafe_allow_html=True)

    orders = list_orders()

    if not orders:
        st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">📭</div>
                <p>No orders yet.<br>
                Try: <i>"Buy 1 share of AAPL"</i><br>
                or: <i>"Search Amazon for coffee"</i></p>
            </div>
        """, unsafe_allow_html=True)
        return

    # Summary
    filled  = sum(1 for o in orders if o.get("status") in ("filled", "submitted"))
    pending = sum(1 for o in orders if o.get("status") == "pending")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Orders", len(orders))
    c2.metric("Completed",    filled)
    c3.metric("Pending",      pending)

    st.divider()

    for order in orders:
        status     = order.get("status", "pending").lower()
        service    = order.get("service", "")
        icon_s, style_class, _ = STATUS_STYLE.get(status, ("⏳", "order-status-pending", "#f59e0b"))
        svc_icon   = SERVICE_ICON.get(service, "🔧")
        created    = (order.get("created_at") or "")[:16].replace("T", " ")

        st.markdown(f"""
            <div class="order-card {style_class}">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <span style="font-weight:600;font-size:0.9rem;color:#e8eaf0">
                        {svc_icon} {order.get('action','Order')}
                    </span>
                    <span style="font-size:0.75rem;color:#6b7280">{icon_s} {status.title()}</span>
                </div>
                <div class="task-meta">🆔 {order['id']} &nbsp;·&nbsp; {created} &nbsp;·&nbsp; {service.title()}</div>
            </div>
        """, unsafe_allow_html=True)
