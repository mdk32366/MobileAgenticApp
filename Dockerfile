# ── Personal AI Agent — Dockerfile ────────────────────────────────────────
# Runs Streamlit + background scheduler in a single container using supervisord

FROM python:3.11-slim

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
        supervisor \
        curl \
        && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/       ./app/
COPY scheduler/ ./scheduler/
COPY docker/    ./docker/

# Create data directory for SQLite + settings
RUN mkdir -p /app/data

# Streamlit config
RUN mkdir -p /root/.streamlit
COPY docker/streamlit_config.toml /root/.streamlit/config.toml

# Supervisord config (runs Streamlit + scheduler together)
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Start both processes via supervisord
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
