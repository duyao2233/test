#!/usr/bin/env bash
# Run on server: /root/love-test/deploy/start-site.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="/root/data"
DATA_FILE="$DATA_DIR/wall.json"
LOG="$DIR/site.log"
PID_FILE="$DIR/site.pid"

mkdir -p "$DATA_DIR" "$DATA_DIR/wall_uploads"
SECRET_FILE="$DATA_DIR/wall_auth.secret"
if [[ ! -f "$SECRET_FILE" ]]; then
  openssl rand -hex 32 >"$SECRET_FILE" 2>/dev/null || python3 -c 'import secrets; print(secrets.token_hex(32))' >"$SECRET_FILE"
  chmod 600 "$SECRET_FILE"
fi
export WALL_AUTH_SECRET="$(tr -d '\n' <"$SECRET_FILE")"
if [[ -f "$DIR/data/wall.json" && ! -f "$DATA_FILE" ]]; then
  cp "$DIR/data/wall.json" "$DATA_FILE"
  echo "migrated wall data to $DATA_FILE"
fi

stop_old() {
  if [[ -f "$PID_FILE" ]]; then
    old="$(cat "$PID_FILE")"
    kill "$old" 2>/dev/null || true
    rm -f "$PID_FILE"
  fi
  for pid in $(pgrep -f "$DIR/serve_love_site.py" 2>/dev/null || true); do
    kill "$pid" 2>/dev/null || true
  done
  for pid in $(pgrep -f "$DIR/serve_memory_wall.py" 2>/dev/null || true); do
    kill "$pid" 2>/dev/null || true
  done
}

stop_old
sleep 0.5
nohup python3 "$DIR/serve_love_site.py" \
  --host 0.0.0.0 --port 8080 --data "$DATA_FILE" \
  >>"$LOG" 2>&1 &
echo $! >"$PID_FILE"
sleep 1.5
code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:8080/api/wall")
test "$code" = "401" || { echo "wall auth check failed: $code"; exit 1; }
echo "love site running on :8080 (pid $(cat "$PID_FILE"))"
python3 "$DIR/scripts/print_love_keys.py" 2>/dev/null || true
