#!/usr/bin/env bash
# -------------------------------------------------------
# Starts the webhook receiver + ngrok tunnel together.
# Usage:
#   ./start.sh
#   WEBHOOK_BEARER_TOKEN=my-custom-token ./start.sh
# -------------------------------------------------------

export WEBHOOK_BEARER_TOKEN="${WEBHOOK_BEARER_TOKEN:-your-secret-token-here}"
PORT="${PORT:-5000}"

echo ""
echo "Starting webhook receiver on port $PORT ..."
python webhook_receiver.py &
FLASK_PID=$!

# Give Flask a moment to start before ngrok connects
sleep 2

echo "Starting ngrok tunnel ..."
ngrok http "$PORT" &
NGROK_PID=$!

# Wait a bit then show the public URL
sleep 3
echo ""
echo "------------------------------------------------------"
echo " ngrok public URL (copy this into Pandapé):"
curl -s http://localhost:4040/api/tunnels \
  | python -c "
import sys, json
try:
    data = json.load(sys.stdin)
    for t in data.get('tunnels', []):
        if t.get('proto') == 'https':
            print('  ' + t['public_url'] + '/webhook')
except Exception as e:
    print('  (could not fetch URL yet — check http://localhost:4040)')
"
echo "------------------------------------------------------"
echo ""

# Keep running until Ctrl+C
trap "kill $FLASK_PID $NGROK_PID 2>/dev/null; exit 0" SIGINT SIGTERM
wait $FLASK_PID
