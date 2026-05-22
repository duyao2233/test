#!/usr/bin/env bash
# Deploy to root@125.122.100.159:/root/love-test
set -euo pipefail

HOST="root@125.122.100.159"
PORT="30614"
REMOTE_DIR="/root/love-test"
ROOT="$(cd "$(dirname "$0")" && pwd)"
ARCHIVE="/tmp/love-test-deploy.tar.gz"

echo "==> Pack project"
tar -czf "$ARCHIVE" -C "$ROOT" \
  --exclude '.git' \
  --exclude '__pycache__' \
  --exclude 'data/wall.json' \
  --exclude 'data/*.tmp' \
  --exclude 'music/_temp.*' \
  --exclude 'music/NeteaseMusicClient' \
  --exclude 'music/QQMusicClient' \
  .

echo "==> Upload to ${HOST}:${REMOTE_DIR}"
ssh -p "$PORT" "$HOST" "mkdir -p /root/data /root/data/wall_uploads /root/data/her_vault_uploads ${REMOTE_DIR}/data ${REMOTE_DIR}/music"
scp -P "$PORT" "$ARCHIVE" "${HOST}:${REMOTE_DIR}/deploy.tar.gz"
ssh -p "$PORT" "$HOST" "tar -xzf ${REMOTE_DIR}/deploy.tar.gz -C ${REMOTE_DIR} && rm -f ${REMOTE_DIR}/deploy.tar.gz"

echo "==> Start unified site on :8080"
ssh -p "$PORT" "$HOST" "bash ${REMOTE_DIR}/deploy/start-site.sh"

echo "==> Ensure memorial wall passphrases (only if missing; use set_love_keys.py --force to reset)"
ssh -p "$PORT" "$HOST" "WALL_DATA_DIR=/root/data python3 ${REMOTE_DIR}/scripts/set_love_keys.py"

echo "==> Smoke test on server"
ssh -p "$PORT" "$HOST" "
  test -f /root/data/wall.json && echo 'data: /root/data/wall.json ok' || echo 'data: new empty wall'
  test -d /root/data/wall_uploads && echo 'wall uploads dir: ok' || echo 'wall uploads dir: FAIL'
  code=\$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/api/wall)
  test \"\$code\" = \"401\" && echo 'wall api protected: ok' || echo \"wall api protected: FAIL (\$code)\"
  curl -sI http://127.0.0.1:8080/memory-wall.html | grep -qi 'location:.*wall-unlock' && echo 'wall refresh needs unlock: ok' || echo 'wall refresh needs unlock: FAIL'
  code=\$(curl -s -o /dev/null -w '%{http_code}' 'http://127.0.0.1:8080/memory-wall.html?from=unlock')
  test \"\$code\" = \"200\" && echo 'wall entry after unlock: ok' || echo \"wall entry after unlock: FAIL (\$code)\"
  curl -s -o /dev/null -w 'confession: %{http_code}\n' http://127.0.0.1:8080/
  curl -s -o /dev/null -w 'wall page: %{http_code}\n' http://127.0.0.1:8080/memory-wall.html
  curl -s http://127.0.0.1:8080/ | grep -q 'journey-active' && echo 'journey-active fix: ok' || echo 'journey-active fix: MISSING'
  curl -s -o /dev/null -w 'themes css: %{http_code}\n' http://127.0.0.1:8080/confession-themes.css
  curl -s -o /dev/null -w 'ending-01: %{http_code}\n' http://127.0.0.1:8080/endings/ending-01.html
  curl -s -o /dev/null -w 'ending-10: %{http_code}\n' http://127.0.0.1:8080/endings/ending-10.html
  curl -s http://127.0.0.1:8080/ | grep -q 'modal-mask' && echo 'original confession page: ok' || echo 'original confession page: MISSING'
  python3 ${REMOTE_DIR}/scripts/print_love_keys.py 2>/dev/null || true
  curl -s -o /dev/null -w 'wall-unlock: %{http_code}\n' http://127.0.0.1:8080/wall-unlock.html
  curl -s -o /dev/null -w 'broken-404: %{http_code}\n' http://127.0.0.1:8080/broken-404.html
  curl -s http://127.0.0.1:8080/api/wall/keys | grep -q 'not exposed' && echo 'love keys api hidden: ok' || echo 'love keys api hidden: FAIL'
  curl -s http://127.0.0.1:8080/ | grep -q 'site-ui.css' && echo 'site-ui on confession: WARN (should be removed)' || echo 'site-ui removed from confession: ok'
  code=\$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/data/wall.json)
  test \"\$code\" = \"404\" && echo 'data/wall.json blocked: ok' || echo \"data/wall.json blocked: FAIL (\$code)\"
  WALL_DATA_DIR=/root/data python3 ${REMOTE_DIR}/scripts/audit_wall_auth.py http://127.0.0.1:8080 && echo 'wall auth audit: ok' || echo 'wall auth audit: FAIL'
  code=\$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/api/her-vault)
  test \"\$code\" = \"401\" && echo 'her vault api protected: ok' || echo \"her vault api protected: FAIL (\$code)\"
  curl -sI http://127.0.0.1:8080/her-vault.html | grep -qi 'location:.*her-vault-unlock' && echo 'vault refresh needs unlock: ok' || echo 'vault refresh needs unlock: FAIL'
  code=\$(curl -s -o /dev/null -w '%{http_code}' 'http://127.0.0.1:8080/her-vault.html?from=unlock')
  test \"\$code\" = \"200\" && echo 'vault entry after unlock: ok' || echo \"vault entry after unlock: FAIL (\$code)\"
  curl -s http://127.0.0.1:8080/ | grep -q 'her-vault-unlock' && echo 'vault linked on confession: ok' || echo 'vault linked on confession: FAIL'
  python3 ${REMOTE_DIR}/scripts/print_her_vault_password.py 2>/dev/null || true
  curl -s http://127.0.0.1:8080/ | grep -q 'site-nav-wall' && echo 'linkage home: ok' || echo 'linkage home: missing'
  curl -s http://127.0.0.1:8080/index.html | grep -q 'resetNoButtonForJourney' && echo 'journey click fix: ok' || echo 'journey click fix: MISSING'
  curl -s http://127.0.0.1:8080/index.html | grep -c 'journeyBtn.addEventListener.*click' | xargs -I{} test {} -eq 1 && echo 'single journey click listener: ok' || echo 'single journey click listener: FAIL'
  WALL_DATA_DIR=/root/data python3 ${REMOTE_DIR}/scripts/smoke_test_site.py http://127.0.0.1:8080 && echo 'full smoke test: ok' || echo 'full smoke test: FAIL'
  curl -s http://127.0.0.1:8080/ | grep -q 'finishJourney' && echo 'finishJourney: ok' || echo 'finishJourney: MISSING'
  curl -s http://127.0.0.1:8080/ | grep -q 'finalYesBtn' && echo 'final buttons: ok' || echo 'final buttons: missing'
  curl -s -o /dev/null -w '404 page: %{http_code}\n' http://127.0.0.1:8080/broken-404.html
  curl -s http://127.0.0.1:8080/ | grep -q 'z-index: 50' && echo 'journey z-index inline: ok' || echo 'journey z-index inline: MISSING'
"

rm -f "$ARCHIVE"
echo ""
echo "Done."
echo "  Confession:  http://125.122.100.159:8080/  (or SSH tunnel)"
echo "  Memory wall: http://125.122.100.159:8080/memory-wall.html"
echo "  SSH tunnel:  ssh -p ${PORT} -L 8080:127.0.0.1:8080 ${HOST}"
