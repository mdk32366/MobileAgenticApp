# 🤖 Personal AI Agent

A mobile-ready, always-on personal assistant powered by Claude AI.
Trade stocks, search flights, shop Amazon, and get everything delivered
to your Google Drive + Gmail — all from your phone.

## Quick Start

```bash
# 1. Copy and fill in your API keys
cp .env.example .env

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app/main.py
```

Open **http://localhost:8501** on your phone or browser.

## Features

| Capability | How |
|---|---|
| 💬 Natural language chat | Claude AI interprets every command |
| 📈 Stock trading | Alpaca API (free, paper + live) |
| ✈️ Flight search | Amadeus API (free, 2,000 calls/month) |
| 📦 Amazon search | Lightweight product search |
| ⏰ Price watches | Background scheduler, runs 24/7 |
| 📬 Google Drive delivery | Auto-upload artifacts to Drive |
| 📧 Gmail notifications | Delivery emails with Drive links |
| 🐳 Fully Dockerized | Single container, runs anywhere |

## Project Structure

```
personal_ai_agent/
├── app/
│   ├── main.py                  # Streamlit entry point
│   ├── components/
│   │   ├── nav.py               # Bottom navigation bar
│   │   └── styles.css           # Mobile-first dark theme
│   ├── pages/
│   │   ├── chat.py              # Main chat interface
│   │   ├── tasks.py             # Active watches & jobs
│   │   ├── orders.py            # Order history
│   │   ├── notifications.py     # Alert history
│   │   └── settings.py          # API keys & preferences
│   ├── utils/
│   │   ├── agent.py             # Claude tool use engine
│   │   └── settings_manager.py  # Settings persistence
│   └── integrations/
│       ├── alpaca.py            # Stock trading
│       ├── amadeus.py           # Flight search
│       ├── amazon.py            # Product search
│       ├── google_drive.py      # Drive upload
│       ├── gmail.py             # Email delivery
│       └── tasks_db.py          # SQLite persistence
├── scheduler/
│   └── scheduler.py             # Background price watch daemon
├── docker/
│   ├── supervisord.conf         # Runs Streamlit + scheduler together
│   └── streamlit_config.toml   # Streamlit server config
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── HOSTING.md                   # Full cloud deployment guide
```

## Deployment

See **[HOSTING.md](HOSTING.md)** for full step-by-step instructions covering:
- Local development with VS Code
- Docker (local)
- Fly.io (~$5/month, always-on, recommended)
- Railway (~$10/month)
- DigitalOcean VPS (~$6/month)
- Mobile home screen installation (iOS + Android)

## Minimum Required

Only one thing is truly required to start:
```
ANTHROPIC_API_KEY=sk-ant-...
```

Everything else (Alpaca, Amadeus, Google) works in demo mode until you add keys.
