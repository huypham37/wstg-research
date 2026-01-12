#!/bin/bash
TARGET="$1"
WORDLIST="$2"
OUTPUT="$3"

echo "=== ADVANCED WEB FUZZER (GOBUSTER/FFUF ALTERNATIVE) ===" | tee "$OUTPUT"
echo "Target: $TARGET" | tee -a "$OUTPUT"
echo "Wordlist: $WORDLIST ($(wc -l < "$WORDLIST") entries)" | tee -a "$OUTPUT"
echo "Start: $(date)" | tee -a "$OUTPUT"
echo "" | tee -a "$OUTPUT"

tested=0
found=0

while IFS= read -r word; do
    [ -z "$word" ] && continue
    [[ "$word" =~ ^# ]] && continue
    
    URL="${TARGET}/${word}"
    
    response=$(curl -s -o /tmp/fuzz-body.tmp -w "%{http_code}|%{size_download}|%{content_type}" "$URL" 2>/dev/null)
    code=$(echo "$response" | cut -d'|' -f1)
    size=$(echo "$response" | cut -d'|' -f2)
    ctype=$(echo "$response" | cut -d'|' -f3)
    
    tested=$((tested + 1))
    
    if [[ "$code" =~ ^(200|201|204|301|302|307|401|403|500)$ ]]; then
        found=$((found + 1))
        echo "[+] $code | Size: $size | Type: $ctype | $URL" | tee -a "$OUTPUT"
        
        if [ "$code" = "200" ] && [ "$size" -gt 0 ]; then
            body_preview=$(head -c 200 /tmp/fuzz-body.tmp | tr '\n' ' ')
            echo "    Preview: $body_preview" | tee -a "$OUTPUT"
        fi
    fi
    
    if [ $((tested % 10)) -eq 0 ]; then
        echo -ne "\r[*] Tested: $tested | Found: $found"
    fi
done < "$WORDLIST"

echo "" | tee -a "$OUTPUT"
echo "" | tee -a "$OUTPUT"
echo "=== SUMMARY ===" | tee -a "$OUTPUT"
echo "Total Tested: $tested" | tee -a "$OUTPUT"
echo "Total Found: $found" | tee -a "$OUTPUT"
echo "Complete: $(date)" | tee -a "$OUTPUT"
