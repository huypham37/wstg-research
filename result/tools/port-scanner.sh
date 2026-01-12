#!/bin/bash
HOST="${1:-localhost}"
PORT_RANGE="${2:-1-65535}"
OUTPUT="${3:-.pentest/evidence/other/4.2.1-manual-port-scan.txt}"

echo "=== MANUAL PORT SCANNER (NMAP ALTERNATIVE) ===" | tee "$OUTPUT"
echo "Target: $HOST" | tee -a "$OUTPUT"
echo "Port Range: $PORT_RANGE" | tee -a "$OUTPUT"
echo "Scan Start: $(date)" | tee -a "$OUTPUT"
echo "" | tee -a "$OUTPUT"

IFS='-' read -r START END <<< "$PORT_RANGE"

echo "[*] Scanning common ports first (faster results)..." | tee -a "$OUTPUT"
COMMON_PORTS=(21 22 23 25 53 80 110 143 443 445 3306 3389 5000 5100 5200 8080 8443 9090)

for port in "${COMMON_PORTS[@]}"; do
    timeout 1 bash -c "echo >/dev/tcp/$HOST/$port" 2>/dev/null && {
        echo "[+] OPEN: $port/tcp" | tee -a "$OUTPUT"
        
        # Banner grab
        BANNER=$(timeout 2 curl -s -I "http://$HOST:$port" 2>/dev/null | head -5)
        if [ -n "$BANNER" ]; then
            echo "    Service: HTTP" | tee -a "$OUTPUT"
            echo "    Banner: $(echo "$BANNER" | grep -i 'server:' | head -1)" | tee -a "$OUTPUT"
        fi
    }
done

echo "" | tee -a "$OUTPUT"
echo "Scan Complete: $(date)" | tee -a "$OUTPUT"
