#!/bin/bash
# Usage: scripts/tsdr-get.sh <tsdr-api-path> [outfile]
#   e.g. ts/cd/casestatus/sn78787878/info
# Reads the key from USPTO_TSDR_API_KEY, or from the file path in USPTO_TSDR_KEY_FILE.
# Never prints the key. Rate limit: 60 req/min, 4 PDF/ZIP per min (off-peak 10 PM-5 AM ET: 120 and 12).
set -euo pipefail
if [ -n "${USPTO_TSDR_API_KEY:-}" ]; then
  K="$USPTO_TSDR_API_KEY"
elif [ -n "${USPTO_TSDR_KEY_FILE:-}" ]; then
  if [ ! -f "$USPTO_TSDR_KEY_FILE" ]; then
    echo "tsdr-get.sh: USPTO_TSDR_KEY_FILE is not a readable file" >&2
    exit 1
  fi
  K="$(cat "$USPTO_TSDR_KEY_FILE")"
else
  echo "tsdr-get.sh: set USPTO_TSDR_API_KEY or USPTO_TSDR_KEY_FILE" >&2
  exit 1
fi
if [ -z "$K" ]; then
  echo "tsdr-get.sh: API key is empty" >&2
  exit 1
fi
if [ -n "${2:-}" ]; then
  curl -s -w "%{http_code}\n" -o "$2" -H "USPTO-API-KEY: $K" "https://tsdrapi.uspto.gov/$1"
else
  curl -s -H "USPTO-API-KEY: $K" "https://tsdrapi.uspto.gov/$1"
fi
