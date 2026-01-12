#!/bin/bash
echo "=== CROSS-DOMAIN POLICY & CORS TESTING ==="
echo "Date: $(date)"
echo ""

for target in "http://localhost:5000" "http://localhost:5100" "http://localhost:5200"; do
    echo "=========================================="
    echo "TARGET: $target"
    echo "=========================================="
    
    echo "--- Legacy Cross-Domain Policies ---"
    echo "Testing /crossdomain.xml (Flash):"
    curl -s -o /dev/null -w "HTTP %{http_code}\n" "$target/crossdomain.xml"
    
    echo "Testing /clientaccesspolicy.xml (Silverlight):"
    curl -s -o /dev/null -w "HTTP %{http_code}\n" "$target/clientaccesspolicy.xml"
    
    echo ""
    echo "--- CORS Testing with Malicious Origins ---"
    
    echo "1. Testing evil.com origin:"
    curl -H "Origin: https://evil.com" -H "Access-Control-Request-Method: POST" -X OPTIONS "$target/api" -v 2>&1 | grep -E "Access-Control|< HTTP"
    
    echo ""
    echo "2. Testing null origin:"
    curl -H "Origin: null" -H "Access-Control-Request-Method: POST" -X OPTIONS "$target/api" -v 2>&1 | grep -E "Access-Control|< HTTP"
    
    echo ""
    echo "3. Testing subdomain:"
    curl -H "Origin: http://attacker.localhost" -H "Access-Control-Request-Method: POST" -X OPTIONS "$target/api" -v 2>&1 | grep -E "Access-Control|< HTTP"
    
    echo ""
    echo "4. Testing reflected origin (CORS misconfiguration):"
    curl -H "Origin: http://malicious.com" -X GET "$target/" -v 2>&1 | grep -E "Access-Control|< HTTP"
    
    echo ""
    echo "--- Cross-Port Communication Test ---"
    echo "Testing if 5100 accepts requests from 5200 origin:"
    curl -H "Origin: http://localhost:5200" -H "Referer: http://localhost:5200/" "$target/" -v 2>&1 | grep -E "Access-Control|< HTTP|Set-Cookie"
    
    echo ""
    echo ""
done
