"""
Personal AI Agent — Main Streamlit App
Mobile-ready, always-on automation platform powered by Claude AI.
"""

import streamlit as st
from pathlib import Path

# ── Page config (must be first Streamlit call) ─────────────────────────────
st.set_page_config(
    page_title="Personal AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"Get help": None, "Report a bug": None, "About": "Personal AI Agent v1.0"},
)

# ── Mobile-friendly CSS injection ──────────────────────────────────────────
def load_css():
    css_path = Path(__file__).parent / "components" / "styles.css"
    if css_path.exists():
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── Session state defaults ─────────────────────────────────────────────────
defaults = {
    "messages": [],
    "active_page": "chat",
    "confirmed_action": None,
    "pending_tool_call": None,
    "tasks": [],
    "orders": [],
    "notifications": [],
    "settings_saved": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Navigation ─────────────────────────────────────────────────────────────
from components.nav import render_nav
from pages.chat import render_chat
from pages.tasks import render_tasks
from pages.orders import render_orders
from pages.settings import render_settings
from pages.notifications import render_notifications

page = render_nav()

if page == "chat":
    render_chat()
elif page == "tasks":
    render_tasks()
elif page == "orders":
    render_orders()
elif page == "notifications":
    render_notifications()
elif page == "settings":
    render_settings()
