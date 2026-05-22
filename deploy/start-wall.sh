#!/usr/bin/env bash
# Run on server: /root/love-test/deploy/start-wall.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")/.." && pwd)"
pkill -f '/root/love-test/serve_memory_wall.py' 2>/dev/null || true
sleep 0.5
nohup python3 "$DIR/serve_memory_wall.py" \
  --host 0.0.0.0 --port 8081 --data "$DIR/data/wall.json" \
  >> "$DIR/wall.log" 2>&1 &
sleep 1
curl -sf "http://127.0.0.1:8081/api/wall" >/dev/null && echo "memory wall ok on :8081"
