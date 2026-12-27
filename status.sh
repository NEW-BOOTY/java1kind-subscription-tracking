#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Subscription Tracking Platform — Status Script
PRODUCT_ID="J1K-MS-STP-005"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
if [ -f "$DATA_DIR/app.pid" ] && kill -0 "$(cat "$DATA_DIR/app.pid")" 2>/dev/null; then
    echo "Subscription Tracking Platform is RUNNING (PID: $(cat $DATA_DIR/app.pid))"
else
    echo "Subscription Tracking Platform is STOPPED"
fi
# Copyright © Devin B. Royal. All Rights Reserved.
