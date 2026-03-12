#!/usr/bin/env bash
set -euo pipefail

printf "\n=== internet-why demo ===\n\n"
printf "1) doctor\n"
internet-why doctor || true

printf "\n2) standard run\n"
internet-why --max-runtime 8 --no-history || true

printf "\n3) JSON output\n"
internet-why --json --max-runtime 8 --no-history | head -n 40 || true

printf "\n4) redacted output\n"
internet-why --redact --max-runtime 8 --no-history || true

printf "\n=== demo complete ===\n"
