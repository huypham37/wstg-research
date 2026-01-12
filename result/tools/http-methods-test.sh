#!/bin/bash
echo "=== HTTP METHODS TESTING (NMAP http-methods.nse ALTERNATIVE) ==="
echo "Date: $(date)"
echo ""

METHODS=("GET" "HEAD" "POST" "PUT" "DELETE" "CONNECT" "OPTIONS" "TRACE" "PATCH" "PROPFIND" "PROPPATCH" "MKCOL" "COPY" "MOVE" "LOCK" "UNLOCK")

for target in "http://localhost:5000" "http://localhost:5100" "http://localhost:5200"; do
    echo "=========================================="
    echo "TARGET: $target"
    echo "=========================================="
    
    for method in "${METHODS[@]}"; do
        echo -n "[$method] "
        response=$(curl -X $method -s -o /dev/null -w "%{http_code}" "$target/" 2>/dev/null)
        
        if [ "$response" = "200" ] || [ "$response" = "204" ]; then
            echo "✓ ALLOWED (HTTP $response)"
        elif [ "$response" = "405" ]; then
            echo "× NOT ALLOWED (HTTP $response)"
        elif [ "$response" = "401" ] || [ "$response" = "403" ]; then
            echo "⚠ AUTH REQUIRED (HTTP $response)"
        else
            echo "? UNKNOWN (HTTP $response)"
        fi
    done
    
    echo ""
    echo "--- OPTIONS Response ---"
    curl -X OPTIONS -v "$target/" 2>&1 | grep -E "Allow:|< HTTP"
    
    echo ""
    echo ""
done
