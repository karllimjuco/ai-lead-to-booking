#!/usr/bin/env bash
# start-tunnel.sh – Cloudflare Quick Tunnel for n8n (WSL / Linux)
# Usage: bash scripts/start-tunnel.sh
set -euo pipefail

LOGFILE="$(dirname "$0")/tunnel.log"
: > "$LOGFILE"

echo "Starting Cloudflare Quick Tunnel -> http://localhost:5678 ..."
cloudflared tunnel --url http://localhost:5678 2>"$LOGFILE" &
PID=$!

URL=""
for i in $(seq 1 30); do
    sleep 1
    URL=$(grep -oP 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOGFILE" 2>/dev/null | head -1) && [ -n "$URL" ] && break
    URL=""
done

if [ -z "$URL" ]; then
    echo "ERROR: Tunnel URL not found after 30 s. Check $LOGFILE"
    exit 1
fi

cat <<EOF

================================================
  TUNNEL ACTIVE
================================================

Tunnel URL:  $URL

--- 1. Update .env ---
WEBHOOK_URL=$URL
Then run:  docker compose restart

--- 2. Tally webhook endpoint ---
$URL/webhook/tally-intake

--- 3. Telegram (usually automatic on workflow toggle) ---
Manual verify:
  curl -s "https://api.telegram.org/bot<BOT_TOKEN>/getWebhookInfo"

================================================
  Tunnel running (PID $PID).  Ctrl+C to stop.
================================================

EOF

trap "kill $PID 2>/dev/null" EXIT
wait $PID
