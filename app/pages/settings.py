"""Settings page — API keys, preferences, and account configuration."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from utils.settings_manager import load_settings, save_settings


def render_settings():
    st.markdown("""
        <div class="app-header">
            <div class="status-dot"></div>
            <h1>⚙️ Settings</h1>
        </div>
    """, unsafe_allow_html=True)

    s = load_settings()

    # ── Profile ──────────────────────────────────────────────────────────────
    st.markdown('<div class="settings-section"><h3>👤 Profile</h3>', unsafe_allow_html=True)
    user_name = st.text_input("Your name", value=s.get("user_name", ""), key="s_name")
    confirm_threshold = st.number_input(
        "Confirmation threshold ($) — require confirmation for actions above this amount",
        min_value=0, max_value=10000, value=int(s.get("confirm_threshold", 50)), key="s_threshold"
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Claude / Anthropic ───────────────────────────────────────────────────
    st.markdown('<div class="settings-section"><h3>🤖 Anthropic (Claude)</h3>', unsafe_allow_html=True)
    anthropic_key = st.text_input(
        "Anthropic API Key", value=s.get("anthropic_api_key", ""),
        type="password", key="s_anthropic",
        help="Get yours at console.anthropic.com"
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Alpaca ───────────────────────────────────────────────────────────────
    st.markdown('<div class="settings-section"><h3>📈 Alpaca (Stock Trading)</h3>', unsafe_allow_html=True)
    alpaca_key    = st.text_input("Alpaca API Key",    value=s.get("alpaca_api_key", ""),    type="password", key="s_alpaca_key")
    alpaca_secret = st.text_input("Alpaca Secret Key", value=s.get("alpaca_secret_key", ""), type="password", key="s_alpaca_secret")
    paper_trading = st.toggle("Paper trading mode (no real money)", value=s.get("paper_trading", True), key="s_paper")
    st.caption("Get free API keys at alpaca.markets — paper trading mode is recommended while testing.")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Amadeus ──────────────────────────────────────────────────────────────
    st.markdown('<div class="settings-section"><h3>✈️ Amadeus (Flights)</h3>', unsafe_allow_html=True)
    amadeus_id     = st.text_input("Amadeus Client ID",     value=s.get("amadeus_client_id", ""),     type="password", key="s_amadeus_id")
    amadeus_secret = st.text_input("Amadeus Client Secret", value=s.get("amadeus_client_secret", ""), type="password", key="s_amadeus_secret")
    st.caption("Free developer account at developers.amadeus.com (2,000 calls/month).")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Google Workspace ─────────────────────────────────────────────────────
    st.markdown('<div class="settings-section"><h3>📬 Google (Drive + Gmail)</h3>', unsafe_allow_html=True)
    google_creds = st.text_area(
        "Google Service Account JSON",
        value=s.get("google_credentials_json", ""),
        height=120, key="s_google",
        help="Paste the contents of your service account JSON file here.",
        placeholder='{"type": "service_account", "project_id": "...", ...}'
    )
    gmail_recipient = st.text_input(
        "Delivery email address",
        value=s.get("gmail_recipient", ""),
        placeholder="you@gmail.com", key="s_gmail",
        help="Artifact delivery emails will be sent here."
    )
    st.caption("See HOSTING.md for step-by-step Google service account setup.")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Save ─────────────────────────────────────────────────────────────────
    if st.button("💾 Save Settings", key="save_settings"):
        new_settings = {
            "user_name":              user_name,
            "confirm_threshold":      confirm_threshold,
            "anthropic_api_key":      anthropic_key,
            "alpaca_api_key":         alpaca_key,
            "alpaca_secret_key":      alpaca_secret,
            "paper_trading":          paper_trading,
            "amadeus_client_id":      amadeus_id,
            "amadeus_client_secret":  amadeus_secret,
            "google_credentials_json":google_creds,
            "gmail_recipient":        gmail_recipient,
        }
        save_settings(new_settings)
        st.success("✅ Settings saved!")

    st.divider()

    # ── Connection status ────────────────────────────────────────────────────
    st.markdown("**Connection status**")
    checks = [
        ("🤖 Claude",    bool(s.get("anthropic_api_key"))),
        ("📈 Alpaca",    bool(s.get("alpaca_api_key") and s.get("alpaca_secret_key"))),
        ("✈️ Amadeus",   bool(s.get("amadeus_client_id") and s.get("amadeus_client_secret"))),
        ("📬 Google",    bool(s.get("google_credentials_json"))),
    ]
    cols = st.columns(len(checks))
    for col, (label, ok) in zip(cols, checks):
        col.markdown(
            f"{'✅' if ok else '⚠️'} {label}<br>"
            f"<span style='font-size:0.7rem;color:{'#22c55e' if ok else '#f59e0b'}'>"
            f"{'Connected' if ok else 'Not set'}</span>",
            unsafe_allow_html=True
        )
