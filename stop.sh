#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Subscription Tracking Platform — Stop Script
PRODUCT_ID="J1K-MS-STP-005"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
if [ -f "$DATA_DIR/app.pid" ]; then
    kill "$(cat "$DATA_DIR/app.pid")" 2>/dev/null || true
    rm -f "$DATA_DIR/app.pid"
    echo "Subscription Tracking Platform stopped."
else
    echo "No running instance found."
fi
# Copyright © Devin B. Royal. All Rights Reserved.
