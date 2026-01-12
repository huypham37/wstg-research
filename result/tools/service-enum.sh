#!/bin/bash
echo "=== COMPREHENSIVE SERVICE ENUMERATION (NMAP -sV ALTERNATIVE) ==="
echo "Date: $(date)"
echo ""

for port in 5000 5100 5200 445 3389; do
    echo "=========================================="
    echo "PORT: $port/tcp"
    echo "=========================================="
    
    timeout 3 curl -v "http://localhost:$port/" 2>&1 | grep -E "^\*|^>|^<" | head -30
    
    echo ""
    echo "--- Full Headers ---"
    curl -I "http://localhost:$port/" 2>/dev/null | head -20
    
    echo ""
    echo "--- HTTP Methods Allowed ---"
    curl -X OPTIONS -v "http://localhost:$port/" 2>&1 | grep -i "allow:"
    
    echo ""
    echo "--- Robots.txt Check ---"
    curl -s "http://localhost:$port/robots.txt" | head -10
    
    echo ""
    echo ""
done
