"""Bottom navigation bar — mobile-app style."""

import streamlit as st


NAV_ITEMS = [
    ("chat",          "💬", "Chat"),
    ("tasks",         "⏰", "Tasks"),
    ("orders",        "📦", "Orders"),
    ("notifications", "🔔", "Alerts"),
    ("settings",      "⚙️",  "Settings"),
]


def render_nav() -> str:
    """Render the bottom nav bar and return the active page key."""

    # Build HTML nav bar
    items_html = ""
    for key, icon, label in NAV_ITEMS:
        active_class = "active" if st.session_state.active_page == key else ""
        items_html += f"""
        <div class="nav-item {active_class}" onclick="void(0)" id="nav-{key}">
            <span class="nav-icon">{icon}</span>
            <span>{label}</span>
        </div>"""

    st.markdown(f'<div class="nav-bar">{items_html}</div>', unsafe_allow_html=True)

    # Streamlit buttons (invisible, triggered by the visible nav above via columns)
    cols = st.columns(len(NAV_ITEMS))
    for i, (key, icon, label) in enumerate(NAV_ITEMS):
        with cols[i]:
            # Tiny invisible buttons that sit behind the HTML nav icons
            if st.button(f"{icon}", key=f"nav_btn_{key}", help=label,
                         use_container_width=True):
                st.session_state.active_page = key
                st.rerun()

    return st.session_state.active_page
