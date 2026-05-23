# Personal AI Agent — Hosting & Deployment Guide

Complete step-by-step instructions to go from your laptop to a live,
always-on cloud deployment accessible from your phone.

---

## Table of Contents

1. [Local Setup (VS Code)](#1-local-setup-vs-code)
2. [Get Your API Keys](#2-get-your-api-keys)
3. [Google Service Account Setup](#3-google-service-account-setup)
4. [Run with Docker Locally](#4-run-with-docker-locally)
5. [Deploy to Fly.io (Recommended)](#5-deploy-to-flyio-recommended)
6. [Deploy to Railway (Alternative)](#6-deploy-to-railway-alternative)
7. [Deploy to a VPS (DigitalOcean / Linode)](#7-deploy-to-a-vps-digitalocean--linode)
8. [Mobile Access — Add to Home Screen](#8-mobile-access--add-to-home-screen)
9. [Environment Variables Reference](#9-environment-variables-reference)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Local Setup (VS Code)

### Prerequisites
- Python 3.11+
- Docker Desktop
- VS Code with the Python extension
- Git

### Steps

```bash
# 1. Open the project in VS Code
#    File → Open Folder → select personal_ai_agent/

# 2. Create a virtual environment
python -m venv .venv

# On Mac/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your environment file
cp .env.example .env
# Open .env in VS Code and add your ANTHROPIC_API_KEY (minimum required)

# 5. Run the app
streamlit run app/main.py
```

The app opens at **http://localhost:8501**

To also run the background scheduler (for price watches):
```bash
# In a second terminal:
python scheduler/scheduler.py
```

> **VS Code tip:** Use the pre-configured launch configs in `.vscode/launch.json`.
> Press F5 and select "Run Streamlit App" or "Run Scheduler".

---

## 2. Get Your API Keys

### Anthropic (Claude) — REQUIRED
1. Go to **console.anthropic.com**
2. Sign up / log in
3. Click **API Keys** → **Create Key**
4. Copy the key starting with `sk-ant-...`
5. Paste into `.env` as `ANTHROPIC_API_KEY=sk-ant-...`

### Alpaca (Stock Trading) — Free
1. Go to **app.alpaca.markets** and create a free account
2. In the dashboard, go to **Paper Trading** (top menu)
3. Click **Generate API Key**
4. Copy both the **Key ID** and **Secret Key**
5. Add to `.env`:
   ```
   ALPACA_API_KEY=your-key-id
   ALPACA_SECRET_KEY=your-secret-key
   ALPACA_PAPER=true
   ```
> Keep `ALPACA_PAPER=true` while testing. Change to `false` only for live trading.

### Amadeus (Flights) — Free (2,000 calls/month)
1. Go to **developers.amadeus.com** and create a free account
2. Go to **My Apps** → **Create New App**
3. Copy **API Key** (Client ID) and **API Secret** (Client Secret)
4. Add to `.env`:
   ```
   AMADEUS_CLIENT_ID=your-client-id
   AMADEUS_CLIENT_SECRET=your-client-secret
   ```

---

## 3. Google Service Account Setup

This enables saving files to Google Drive and sending emails via Gmail.
Estimated time: 10 minutes.

### Step 1 — Create a Google Cloud Project
1. Go to **console.cloud.google.com**
2. Click **Select a project** → **New Project**
3. Name it `personal-ai-agent`, click **Create**
4. Make sure the new project is selected in the top bar

### Step 2 — Enable APIs
1. Go to **APIs & Services** → **Enable APIs and Services**
2. Search for and enable each of these:
   - **Google Drive API**
   - **Gmail API**
3. Click **Enable** for each

### Step 3 — Create a Service Account
1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **Service Account**
3. Name: `ai-agent-service`, click **Create and Continue**
4. Role: select **Editor**, click **Continue** → **Done**

### Step 4 — Download the JSON Key
1. Click on the service account you just created
2. Go to **Keys** tab → **Add Key** → **Create new key**
3. Choose **JSON** → **Create**
4. A `.json` file downloads automatically — keep it safe!

### Step 5 — Add to the app
**Option A (Local .env):**
```bash
# Open the downloaded JSON file, copy ALL its contents, and paste as a single line:
GOOGLE_CREDENTIALS_JSON={"type":"service_account","project_id":"..."}
```

**Option B (Settings page):**
Open the app → Settings → paste the JSON contents into "Google Service Account JSON"

### Step 6 — Share your Drive folder with the service account
1. Open **drive.google.com**
2. Create a folder named `AI Agent Deliveries`
3. Right-click → **Share**
4. Paste in the service account email (looks like `ai-agent-service@your-project.iam.gserviceaccount.com`)
5. Set permission to **Editor**, click **Send**

### Step 7 — Enable Gmail sending
Gmail API via service account requires domain-wide delegation (for G Suite) OR
using your personal OAuth. For simplest personal use:

1. In **APIs & Services** → **OAuth consent screen**: configure as External
2. Add yourself as a test user
3. In **Credentials**: create an **OAuth 2.0 Client ID** (Desktop app type)
4. Download the OAuth JSON — this replaces the service account JSON for Gmail

> **Simpler alternative:** Set `GMAIL_RECIPIENT` to your email, and the app will
> log the delivery message and Drive link to the Notifications page even if email
> sending isn't fully configured.

---

## 4. Run with Docker Locally

```bash
# 1. Make sure Docker Desktop is running

# 2. Build the image
docker compose build

# 3. Start the container (reads your .env file automatically)
docker compose up

# The app is now at http://localhost:8501
# Both Streamlit and the scheduler run inside the container.

# Stop:
docker compose down

# View logs:
docker compose logs -f

# Rebuild after code changes:
docker compose up --build
```

---

## 5. Deploy to Fly.io (Recommended)

Fly.io keeps your app **always on** (never sleeps) for ~$5/month.

### Prerequisites
```bash
# Install Fly CLI
# Mac:
brew install flyctl

# Windows (PowerShell):
iwr https://fly.io/install.ps1 -useb | iex

# Linux:
curl -L https://fly.io/install.sh | sh

# Log in:
fly auth login
```

### Deploy Steps

```bash
# 1. From the personal_ai_agent/ directory:
fly launch

# When prompted:
#   App name: personal-ai-agent (or your choice)
#   Region: pick the closest to you (dfw = Dallas, ord = Chicago, etc.)
#   Would you like to set up a Postgresql database now? No
#   Would you like to deploy now? No (we'll set secrets first)

# 2. Set your API keys as secrets (never stored in code)
fly secrets set ANTHROPIC_API_KEY=sk-ant-your-key-here
fly secrets set ALPACA_API_KEY=your-alpaca-key
fly secrets set ALPACA_SECRET_KEY=your-alpaca-secret
fly secrets set AMADEUS_CLIENT_ID=your-amadeus-id
fly secrets set AMADEUS_CLIENT_SECRET=your-amadeus-secret
fly secrets set GMAIL_RECIPIENT=you@gmail.com
fly secrets set USER_NAME="Your Name"

# For Google credentials (paste the entire JSON as one line):
fly secrets set GOOGLE_CREDENTIALS_JSON='{"type":"service_account",...}'

# 3. Create a persistent volume for the SQLite database
fly volumes create agent_data --size 1 --region dfw

# 4. Edit fly.toml to mount the volume (add this section):
# [[mounts]]
#   source = "agent_data"
#   destination = "/app/data"

# 5. Deploy!
fly deploy

# 6. Open your live app:
fly open

# Your app URL will be: https://personal-ai-agent.fly.dev
```

### Useful Fly.io commands
```bash
fly status              # Check if app is running
fly logs                # Stream live logs
fly ssh console         # SSH into the container
fly deploy              # Redeploy after code changes
fly secrets list        # See configured secrets (values hidden)
```

---

## 6. Deploy to Railway (Alternative)

Railway is even simpler but slightly pricier (~$10/month for always-on).

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Log in
railway login

# 3. From the project directory:
railway init
railway up

# 4. Set environment variables in Railway dashboard:
#    railway.app → your project → Variables → add each key

# 5. Your app URL appears in the Railway dashboard
```

---

## 7. Deploy to a VPS (DigitalOcean / Linode)

Best for full control and lowest cost (~$6/month for 1GB droplet).

```bash
# 1. Create a $6/month Ubuntu 24.04 droplet on DigitalOcean
#    (or a Nanode on Linode)

# 2. SSH into your server
ssh root@YOUR_SERVER_IP

# 3. Install Docker
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker

# 4. Install Docker Compose
apt-get install -y docker-compose-plugin

# 5. Clone your repo (or copy files via scp)
git clone https://github.com/YOUR_USERNAME/personal-ai-agent.git
cd personal-ai-agent

# 6. Create your .env file on the server
nano .env
# Paste in all your API keys, save with Ctrl+X

# 7. Start the app
docker compose up -d

# 8. App is running at http://YOUR_SERVER_IP:8501

# 9. (Optional) Set up a domain + HTTPS with Caddy:
apt-get install -y caddy
# Edit /etc/caddy/Caddyfile:
# yourdomain.com {
#     reverse_proxy localhost:8501
# }
systemctl restart caddy
# Now accessible at https://yourdomain.com
```

---

## 8. Mobile Access — Add to Home Screen

Once deployed to the cloud, access from your phone like a native app:

### iPhone (Safari)
1. Open Safari and navigate to your app URL
2. Tap the **Share** button (box with arrow at bottom)
3. Scroll down and tap **Add to Home Screen**
4. Name it "AI Agent" and tap **Add**

### Android (Chrome)
1. Open Chrome and navigate to your app URL
2. Tap the **⋮ menu** (three dots, top right)
3. Tap **Add to Home screen**
4. Confirm — the icon appears on your home screen

The app opens full-screen with no browser chrome, just like a native app.

---

## 9. Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | ✅ Yes | Claude API key from console.anthropic.com |
| `ALPACA_API_KEY` | Optional | Alpaca brokerage API key |
| `ALPACA_SECRET_KEY` | Optional | Alpaca secret key |
| `ALPACA_PAPER` | Optional | `true` for paper trading (default), `false` for live |
| `AMADEUS_CLIENT_ID` | Optional | Amadeus flight search client ID |
| `AMADEUS_CLIENT_SECRET` | Optional | Amadeus flight search client secret |
| `GOOGLE_CREDENTIALS_JSON` | Optional | Google service account JSON (for Drive + Gmail) |
| `GMAIL_RECIPIENT` | Optional | Email address to receive delivery notifications |
| `USER_NAME` | Optional | Your name (personalises Claude's greeting) |
| `CONFIRM_THRESHOLD` | Optional | $ amount requiring confirmation (default: 50) |

All variables can also be set in the app's **Settings** page instead of via env vars.
The Settings page values are stored in `data/settings.json` (persisted via Docker volume).

---

## 10. Troubleshooting

### App won't start
```bash
docker compose logs          # Check for error messages
docker compose down && docker compose up --build   # Clean rebuild
```

### "No Anthropic API key found"
- Check that `ANTHROPIC_API_KEY` is set in `.env` or via `fly secrets set`
- Or go to Settings page in the app and enter it there

### Stock prices showing "demo mode"
- Alpaca keys not set — add them in Settings or `.env`
- Make sure `ALPACA_PAPER=true` if using a paper trading account

### Google Drive upload fails
- Verify the service account JSON is valid (paste it into jsonlint.com)
- Make sure you shared your Drive folder with the service account email
- Check that Drive API and Gmail API are enabled in Google Cloud Console

### Fly.io app sleeping
- Fly.io free tier apps sleep after inactivity — upgrade to a paid plan
- Or use UptimeRobot (free) to ping your URL every 5 minutes to keep it awake:
  uptimerobot.com → Add New Monitor → HTTP → your app URL → every 5 min

### Scheduler not running price watches
- In Docker, check scheduler logs: `docker compose logs agent | grep SCHEDULER`
- Locally, make sure you started `python scheduler/scheduler.py` in a second terminal

---

*Personal AI Agent v1.0 — built with Claude, Streamlit, and ❤️*
