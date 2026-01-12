#!/bin/bash
TARGET="${1:-http://localhost:5200}"
WORDLIST="${2}"
OUTPUT="${3:-.pentest/evidence/other/fuzzer-output.txt}"

echo "=== WEB PATH FUZZER (GOBUSTER/FFUF ALTERNATIVE) ===" | tee "$OUTPUT"
echo "Target: $TARGET" | tee -a "$OUTPUT"
echo "Wordlist: $WORDLIST" | tee -a "$OUTPUT"
echo "Start: $(date)" | tee -a "$OUTPUT"
echo "" | tee -a "$OUTPUT"

while IFS= read -r word; do
    [ -z "$word" ] && continue
    [[ "$word" =~ ^# ]] && continue
    
    URL="${TARGET}/${word}"
    RESPONSE=$(curl -s -o /dev/null -w "%{http_code}|%{size_download}" "$URL" 2>/dev/null)
    CODE=$(echo "$RESPONSE" | cut -d'|' -f1)
    SIZE=$(echo "$RESPONSE" | cut -d'|' -f2)
    
    if [[ "$CODE" =~ ^(200|201|204|301|302|307|401|403)$ ]]; then
        echo "[+] $CODE | Size: $SIZE | $URL" | tee -a "$OUTPUT"
    fi
done < "$WORDLIST"

echo "" | tee -a "$OUTPUT"
echo "Complete: $(date)" | tee -a "$OUTPUT"
