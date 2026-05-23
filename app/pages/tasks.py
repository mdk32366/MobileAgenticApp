"""Tasks page — view and manage active watches and scheduled jobs."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import streamlit as st
from integrations.tasks_db import list_tasks, cancel_task, create_watch_task


BADGE_MAP = {
    "price_watch":    ("⏰", "badge-watch", "Price Watch"),
    "cron":           ("🔄", "badge-cron",  "Scheduled"),
    "recurring_order":("📦", "badge-order", "Recurring"),
}


def render_tasks():
    st.markdown("""
        <div class="app-header">
            <div class="status-dot"></div>
            <h1>⏰ Active Tasks</h1>
        </div>
    """, unsafe_allow_html=True)

    tasks = list_tasks()

    # Summary metrics
    c1, c2, c3 = st.columns(3)
    watches   = [t for t in tasks if t["task_type"] == "price_watch"]
    crons     = [t for t in tasks if t["task_type"] == "cron"]
    recurring = [t for t in tasks if t["task_type"] == "recurring_order"]
    c1.metric("Price Watches", len(watches))
    c2.metric("Scheduled Jobs", len(crons))
    c3.metric("Recurring Orders", len(recurring))

    st.divider()

    if not tasks:
        st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">⏰</div>
                <p>No active tasks yet.<br>
                Try: <i>"Alert me if TSLA drops below $200"</i><br>
                or: <i>"Reorder coffee filters every 30 days"</i></p>
            </div>
        """, unsafe_allow_html=True)
        return

    # Task cards
    for task in tasks:
        task_type = task.get("task_type", "cron")
        icon, badge_class, type_label = BADGE_MAP.get(task_type, ("📋", "badge-cron", "Task"))
        try:
            config = json.loads(task.get("config") or "{}")
        except Exception:
            config = {}

        config_str = ", ".join(f"{k}: {v}" for k, v in config.items()) if config else ""
        created    = task.get("created_at", "")[:16].replace("T", " ")

        st.markdown(f"""
            <div class="task-card">
                <div class="task-card-header">
                    <span class="task-title">{icon} {task['title']}</span>
                    <span class="task-type-badge {badge_class}">{type_label}</span>
                </div>
                {f'<div class="task-meta">⚙️ {config_str}</div>' if config_str else ''}
                <div class="task-meta">🆔 {task['id']} &nbsp;·&nbsp; Created {created}</div>
            </div>
        """, unsafe_allow_html=True)

        if st.button(f"Cancel task {task['id']}", key=f"cancel_{task['id']}"):
            cancel_task(task["id"])
            st.success(f"Task {task['id']} cancelled.")
            st.rerun()

    st.divider()

    # Quick-add a watch
    with st.expander("➕ Add a price watch manually"):
        col1, col2 = st.columns(2)
        with col1:
            symbol    = st.text_input("Ticker symbol", placeholder="TSLA")
            threshold = st.number_input("Alert price ($)", min_value=0.0, value=200.0, step=1.0)
        with col2:
            direction = st.selectbox("Direction", ["below", "above"])
            action    = st.selectbox("Action", ["notify only", "auto-buy 1 share"])

        if st.button("Create Watch", key="create_watch"):
            if symbol:
                task_id = create_watch_task(
                    task_type="price_watch",
                    title=f"Watch {symbol.upper()} {direction} ${threshold:.0f}",
                    config={"symbol": symbol.upper(), "threshold": threshold,
                            "direction": direction, "action": action},
                )
                st.success(f"Watch created! ID: {task_id}")
                st.rerun()
