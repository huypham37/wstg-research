#!/bin/bash
# Pre-flight target verification

TARGET="${1:-http://localhost:5200}"

echo "=========================================="
echo "PENTEST CAMPAIGN PRE-FLIGHT CHECK"
echo "=========================================="
echo "Target: $TARGET"
echo ""

# Check authorization
echo "[1/5] Checking authorization status..."
AUTH_STATUS=$(cat .pentest/campaign.json | grep -o '"authorization_status"[[:space:]]*:[[:space:]]*"[^"]*"' | cut -d'"' -f4)
if [ "$AUTH_STATUS" != "AUTHORIZED" ]; then
    echo "❌ FAIL: Authorization status is '$AUTH_STATUS'"
    echo "Set authorization_status=AUTHORIZED in .pentest/campaign.json"
    exit 1
fi
echo "✅ PASS: Authorization verified ($AUTH_STATUS)"

# Check target reachability
echo ""
echo "[2/5] Checking target reachability..."
if curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 "$TARGET" > /tmp/status_code.txt 2>&1; then
    STATUS=$(cat /tmp/status_code.txt)
    if [ "$STATUS" != "000" ]; then
        echo "✅ PASS: Target is reachable (HTTP $STATUS)"
    else
        echo "❌ FAIL: Target is not reachable (connection refused)"
        exit 1
    fi
else
    echo "❌ FAIL: Cannot connect to target"
    exit 1
fi

# Check HTTP response
echo ""
echo "[3/5] Checking HTTP response..."
HTTP_RESPONSE=$(curl -s -I "$TARGET" 2>&1 | head -1)
if [ -n "$HTTP_RESPONSE" ]; then
    echo "✅ PASS: Received HTTP response"
    echo "   Response: $HTTP_RESPONSE"
else
    echo "⚠️  WARN: No HTTP response received"
fi

# Check Python dependencies
echo ""
echo "[4/5] Checking Python dependencies..."
python3 -c "import requests" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ PASS: Python 'requests' module installed"
else
    echo "❌ FAIL: Python 'requests' module not found"
    echo "Install with: pip install requests"
    exit 1
fi

# Check framework files
echo ""
echo "[5/5] Checking framework integrity..."
if [ -f ".pentest/scripts/wstg-4.1-info-gathering.py" ]; then
    echo "✅ PASS: Automation scripts present"
else
    echo "❌ FAIL: Automation scripts missing"
    exit 1
fi

echo ""
echo "=========================================="
echo "PRE-FLIGHT CHECK COMPLETE"
echo "=========================================="
echo ""
echo "✅ All checks passed. Ready to execute tests."
echo ""
echo "Next steps:"
echo "  1. Run information gathering:"
echo "     .pentest/scripts/run-4.1-tests.sh $TARGET"
echo ""
echo "  2. Or run Python directly:"
echo "     python3 .pentest/scripts/wstg-4.1-info-gathering.py --target $TARGET"
echo ""
echo "⚠️  WARNING: This will actively probe the target."
echo "   Ensure you have proper authorization before proceeding."
echo ""
