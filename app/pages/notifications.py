"""Notifications page — alert history."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from integrations.tasks_db import list_notifications, mark_all_read

TYPE_ICON = {
    "delivery": "📬",
    "alert":    "🚨",
    "trade":    "📈",
    "info":     "ℹ️",
}


def render_notifications():
    st.markdown("""
        <div class="app-header">
            <div class="status-dot"></div>
            <h1>🔔 Notifications</h1>
        </div>
    """, unsafe_allow_html=True)

    notifications = list_notifications()
    unread = [n for n in notifications if not n.get("read")]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**{len(unread)} unread** of {len(notifications)} total")
    with col2:
        if unread and st.button("Mark all read", key="mark_read"):
            mark_all_read()
            st.rerun()

    st.divider()

    if not notifications:
        st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">🔕</div>
                <p>No notifications yet.<br>
                Alerts for price watches, completed<br>
                orders, and Drive deliveries appear here.</p>
            </div>
        """, unsafe_allow_html=True)
        return

    for notif in notifications:
        notif_type  = notif.get("type", "info")
        icon        = TYPE_ICON.get(notif_type, "ℹ️")
        unread_cls  = "unread" if not notif.get("read") else ""
        created     = (notif.get("created_at") or "")[:16].replace("T", " ")

        st.markdown(f"""
            <div class="notif-item {unread_cls}">
                <span class="notif-icon">{icon}</span>
                <div>
                    <div class="notif-text">{notif.get('message','')}</div>
                    <div class="notif-time">{created}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
