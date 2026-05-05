#!/usr/bin/env bash
# -------------------------------------------------------
# Starts the webhook receiver locally for development.
# Usage:
#   ./start.sh
#   WEBHOOK_BEARER_TOKEN=my-custom-token ./start.sh
# -------------------------------------------------------

export WEBHOOK_BEARER_TOKEN="${WEBHOOK_BEARER_TOKEN:-your-secret-token-here}"
PORT="${PORT:-5000}"

echo ""
echo "Starting webhook receiver on port $PORT ..."
python webhook_receiver.py
