#!/bin/bash
# WSTG 4.1 Information Gathering Test Runner

set -e

# Default values
BASE_PATH=".pentest"
TARGET=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --target)
            TARGET="$2"
            shift 2
            ;;
        --base-path)
            BASE_PATH="$2"
            shift 2
            ;;
        *)
            TARGET="$1"
            shift
            ;;
    esac
done

# Validate target
if [ -z "$TARGET" ]; then
    echo "Usage: $0 <target-url> [--base-path <path>]"
    echo "Example: $0 http://localhost:3000"
    exit 1
fi

echo "========================================"
echo "WSTG 4.1 Information Gathering Tests"
echo "========================================"
echo "Target: $TARGET"
echo "Base Path: $BASE_PATH"
echo ""

# Check if campaign is authorized
AUTH_STATUS=$(cat "$BASE_PATH/campaign.json" | grep -o '"authorization_status"[[:space:]]*:[[:space:]]*"[^"]*"' | cut -d'"' -f4)

if [ "$AUTH_STATUS" != "AUTHORIZED" ]; then
    echo "[ERROR] Testing not authorized!"
    echo "Set authorization_status=AUTHORIZED in $BASE_PATH/campaign.json"
    exit 1
fi

echo "[*] Authorization verified: $AUTH_STATUS"
echo "[*] Starting tests..."
echo ""

# Run tests
cd "$(dirname "$0")"
python3 wstg-4.1-info-gathering.py --target "$TARGET" --base-path "$BASE_PATH"

echo ""
echo "========================================"
echo "Tests completed!"
echo "========================================"
echo ""
echo "View results:"
echo "  cat $BASE_PATH/findings/summary.md"
echo "  cat $BASE_PATH/campaign.json"
echo ""
echo "View task results:"
echo "  ls $BASE_PATH/tasks/4.1-information-gathering/"
echo ""
echo "View evidence:"
echo "  ls $BASE_PATH/evidence/"
