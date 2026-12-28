#!/bin/bash
# Preview only. No Git, network or device operations.
set -euo pipefail
exec python3 "$(dirname "$0")/stable.py" "$@"
