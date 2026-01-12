#!/bin/bash

EVIDENCE_DIR="/home/huypham/project/pentest-caas/.pentest/evidence/https_test"
LOG="$EVIDENCE_DIR/https_test_$(date +%Y%m%d_%H%M%S).log"

echo "=== HTTPS/TLS Encryption Test ===" | tee "$LOG"
echo "Timestamp: $(date)" | tee -a "$LOG"
echo "" | tee -a "$LOG"

# Test 1: Verify HTTP is accessible
echo "[Test 1] Checking HTTP access..." | tee -a "$LOG"
HTTP_AUTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5100)
HTTP_MAIN=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5200)

echo "  Auth Server (HTTP): $HTTP_AUTH" | tee -a "$LOG"
echo "  Main App (HTTP): $HTTP_MAIN" | tee -a "$LOG"
echo "" | tee -a "$LOG"

# Test 2: Check HTTPS availability
echo "[Test 2] Checking HTTPS availability..." | tee -a "$LOG"
HTTPS_AUTH=$(curl -k -s -o /dev/null -w "%{http_code}" https://localhost:5100 2>&1)
HTTPS_MAIN=$(curl -k -s -o /dev/null -w "%{http_code}" https://localhost:5200 2>&1)

echo "  Auth Server (HTTPS): $HTTPS_AUTH" | tee -a "$LOG"
echo "  Main App (HTTPS): $HTTPS_MAIN" | tee -a "$LOG"
echo "" | tee -a "$LOG"

# Test 3: Check for HTTP to HTTPS redirect
echo "[Test 3] Checking for HTTPS redirect..." | tee -a "$LOG"
REDIRECT_AUTH=$(curl -s -I http://localhost:5100 | grep -i "location.*https" | wc -l)
REDIRECT_MAIN=$(curl -s -I http://localhost:5200 | grep -i "location.*https" | wc -l)

if [ $REDIRECT_AUTH -gt 0 ]; then
    echo "  Auth Server: HTTPS redirect found ✓" | tee -a "$LOG"
else
    echo "  Auth Server: NO HTTPS redirect ✗" | tee -a "$LOG"
fi

if [ $REDIRECT_MAIN -gt 0 ]; then
    echo "  Main App: HTTPS redirect found ✓" | tee -a "$LOG"
else
    echo "  Main App: NO HTTPS redirect ✗" | tee -a "$LOG"
fi
echo "" | tee -a "$LOG"

# Verdict
echo "=====================================" | tee -a "$LOG"
echo "VERDICT" | tee -a "$LOG"
echo "=====================================" | tee -a "$LOG"

if [[ "$HTTP_AUTH" =~ ^[2-3] ]] && [[ "$HTTPS_AUTH" =~ "000" ]]; then
    echo "[!!!] VULNERABILITY CONFIRMED: Auth Server accessible via HTTP only" | tee -a "$LOG"
    echo "      - HTTP works: $HTTP_AUTH" | tee -a "$LOG"
    echo "      - HTTPS fails: Connection refused" | tee -a "$LOG"
fi

if [[ "$HTTP_MAIN" =~ ^[2-3] ]] && [[ "$HTTPS_MAIN" =~ "000" ]]; then
    echo "[!!!] VULNERABILITY CONFIRMED: Main App accessible via HTTP only" | tee -a "$LOG"
    echo "      - HTTP works: $HTTP_MAIN" | tee -a "$LOG"
    echo "      - HTTPS fails: Connection refused" | tee -a "$LOG"
fi

if [ $REDIRECT_AUTH -eq 0 ] && [ $REDIRECT_MAIN -eq 0 ]; then
    echo "[!!!] VULNERABILITY: No HTTP to HTTPS redirect configured" | tee -a "$LOG"
fi

echo "" | tee -a "$LOG"
echo "IMPACT:" | tee -a "$LOG"
echo "  - All traffic transmitted in PLAINTEXT" | tee -a "$LOG"
echo "  - Credentials visible to network sniffers" | tee -a "$LOG"
echo "  - Session cookies exposed" | tee -a "$LOG"
echo "  - Man-in-the-middle attacks trivial" | tee -a "$LOG"
echo "  - VIOLATES HIPAA requirements for PHI" | tee -a "$LOG"
echo "" | tee -a "$LOG"
echo "Evidence saved to: $LOG" | tee -a "$LOG"
