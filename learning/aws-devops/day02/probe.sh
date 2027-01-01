#!/usr/bin/env bash
# Read-only GET health check, never retries indefinitely.
set -u
url="${1:-http://127.0.0.1:8765/ready}"
for attempt in 1 2 3; do
  code=$(curl --noproxy '*' --silent --show-error --connect-timeout 2 --max-time 3 --output /dev/null --write-out '%{http_code}' "$url")
  rc=$?
  printf '%s attempt=%s curl_exit=%s http=%s\n' "$(date -u +%FT%TZ)" "$attempt" "$rc" "$code"
  if [[ "$rc" -eq 0 && "$code" == 200 ]]; then exit 0; fi
  if [[ "$attempt" -lt 3 ]]; then sleep 1; fi
done
exit 1
