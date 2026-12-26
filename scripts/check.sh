#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
cd "$root" || exit 1
exec python3 scripts/security_gate.py "$@"
