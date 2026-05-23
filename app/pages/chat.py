"""Chat page — main AI conversation interface."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime
import streamlit as st
from utils.settings_manager import load_settings


def render_chat():
    # Header
    st.markdown("""
        <div class="app-header">
            <div class="status-dot"></div>
            <h1>🤖 Personal AI Agent</h1>
        </div>
    """, unsafe_allow_html=True)

    settings = load_settings()

    # Quick-action chips
    st.markdown("**Quick actions:**")
    col1, col2, col3, col4 = st.columns(4)
    quick_actions = {
        col1: ("📈 Portfolio", "Show my portfolio"),
        col2: ("✈️ Flights",   "Search flights from DFW to JFK tomorrow"),
        col3: ("📦 Amazon",    "Search Amazon for coffee filters"),
        col4: ("⏰ My tasks",  "List my active tasks"),
    }
    for col, (label, prompt) in quick_actions.items():
        with col:
            if st.button(label, key=f"quick_{label}", use_container_width=True):
                st.session_state.messages.append({
                    "role": "user", "content": prompt,
                    "ts": datetime.now().strftime("%I:%M %p"),
                })
                st.session_state._pending_user_msg = prompt
                st.rerun()

    st.divider()

    # Chat history display
    if not st.session_state.messages:
        user_name = settings.get("user_name") or "there"
        st.markdown(f"""
            <div class="empty-state">
                <div class="empty-icon">👋</div>
                <p>Hi {user_name}! I'm your personal AI agent.<br>
                I can trade stocks, search flights, shop Amazon,<br>
                and save everything to your Google Drive.<br><br>
                <b>What can I help you with?</b></p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for msg in st.session_state.messages:
            role    = msg["role"]
            content = msg["content"]
            ts      = msg.get("ts", "")

            if role == "user":
                st.markdown(f"""
                    <div class="message-wrapper">
                        <div class="message-bubble message-user">{content}</div>
                        <div class="message-meta user">{ts}</div>
                    </div>
                """, unsafe_allow_html=True)
            elif role == "assistant":
                # Render markdown-style content safely
                st.markdown(f"""
                    <div class="message-wrapper">
                        <div class="message-bubble message-assistant">{content}</div>
                        <div class="message-meta">{ts}</div>
                    </div>
                """, unsafe_allow_html=True)
            elif role == "system":
                st.markdown(f"""
                    <div class="message-system">⚙️ {content}</div>
                """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # Handle pending message (from quick actions)
    if hasattr(st.session_state, "_pending_user_msg") and st.session_state._pending_user_msg:
        _process_message(st.session_state._pending_user_msg, settings)
        st.session_state._pending_user_msg = None
        st.rerun()

    # Input area
    st.markdown("<br>", unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        col_input, col_send = st.columns([5, 1])
        with col_input:
            user_input = st.text_input(
                "Message",
                placeholder="Ask me anything… buy stocks, search flights, shop Amazon…",
                label_visibility="collapsed",
                key="chat_input",
            )
        with col_send:
            submitted = st.form_submit_button("➤", use_container_width=True)

    if submitted and user_input.strip():
        ts = datetime.now().strftime("%I:%M %p")
        st.session_state.messages.append({
            "role": "user", "content": user_input.strip(), "ts": ts
        })
        _process_message(user_input.strip(), settings)
        st.rerun()

    # Clear chat button
    if st.session_state.messages:
        if st.button("🗑️ Clear chat", key="clear_chat"):
            st.session_state.messages = []
            st.rerun()


def _process_message(user_msg: str, settings: dict):
    """Call the agent and append its response to messages."""
    from utils.agent import run_agent

    # Build history in Claude format (exclude system messages)
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]  # exclude the message we just added
        if m["role"] in ("user", "assistant")
    ]

    with st.spinner("Thinking…"):
        try:
            response, updated_history = run_agent(user_msg, history, settings)
        except Exception as e:
            response = f"⚠️ Error: {str(e)}"

    ts = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({
        "role": "assistant", "content": response, "ts": ts
    })
