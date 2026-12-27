#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Subscription Tracking Platform — Uninstall Script
set -euo pipefail
PRODUCT_ID="J1K-MS-STP-005"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
./stop.sh 2>/dev/null || true
rm -rf "$DATA_DIR"
echo "Subscription Tracking Platform uninstalled."
# Copyright © Devin B. Royal. All Rights Reserved.
