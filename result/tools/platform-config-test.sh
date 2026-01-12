#!/bin/bash
echo "=== PLATFORM CONFIGURATION TESTING (NIKTO/WHATWEB ALTERNATIVE) ==="
echo "Date: $(date)"
echo ""

for target in "http://localhost:5000" "http://localhost:5100" "http://localhost:5200"; do
    echo "=========================================="
    echo "TARGET: $target"
    echo "=========================================="
    
    echo "--- Security Headers Audit ---"
    headers=$(curl -I "$target" 2>/dev/null)
    echo "$headers"
    
    echo ""
    echo "--- Missing Security Headers Check ---"
    echo "$headers" | grep -iq "Strict-Transport-Security:" || echo "❌ MISSING: Strict-Transport-Security (HSTS)"
    echo "$headers" | grep -iq "Content-Security-Policy:" || echo "❌ MISSING: Content-Security-Policy"
    echo "$headers" | grep -iq "X-Frame-Options:" || echo "❌ MISSING: X-Frame-Options"
    echo "$headers" | grep -iq "X-Content-Type-Options:" || echo "❌ MISSING: X-Content-Type-Options"
    echo "$headers" | grep -iq "X-XSS-Protection:" || echo "❌ MISSING: X-XSS-Protection"
    echo "$headers" | grep -iq "Referrer-Policy:" || echo "❌ MISSING: Referrer-Policy"
    echo "$headers" | grep -iq "Permissions-Policy:" || echo "❌ MISSING: Permissions-Policy"
    
    echo ""
    echo "--- Information Disclosure Check ---"
    echo "$headers" | grep -iE "Server:|X-Powered-By:|X-AspNet-Version:|X-AspNetMvc-Version:"
    
    echo ""
    echo "--- Cookie Security ---"
    echo "$headers" | grep -i "Set-Cookie:" | while read line; do
        echo "$line"
        echo "$line" | grep -iq "httponly" || echo "  ⚠️ Missing HttpOnly flag"
        echo "$line" | grep -iq "secure" || echo "  ⚠️ Missing Secure flag"
        echo "$line" | grep -iq "samesite" || echo "  ⚠️ Missing SameSite attribute"
    done
    
    echo ""
    echo "--- HTTP Methods Test ---"
    curl -X OPTIONS -I "$target" 2>/dev/null | grep -i "allow:"
    
    echo ""
    echo "--- TRACE Method Test (XST Vulnerability) ---"
    trace_response=$(curl -X TRACE -I "$target" 2>&1)
    if echo "$trace_response" | grep -q "200 OK"; then
        echo "❌ VULNERABLE: TRACE method enabled (XST attack possible)"
    else
        echo "✓ TRACE method disabled"
    fi
    
    echo ""
    echo "--- Debug/Error Pages Test ---"
    for path in "/error" "/debug" "/trace" "/elmah.axd" "/.env"; do
        code=$(curl -s -o /dev/null -w "%{http_code}" "$target$path")
        if [ "$code" = "200" ]; then
            echo "⚠️ FOUND: $path (HTTP $code)"
        fi
    done
    
    echo ""
    echo "--- Default Files Test ---"
    for file in "/robots.txt" "/sitemap.xml" "/.well-known/security.txt"; do
        code=$(curl -s -o /dev/null -w "%{http_code}" "$target$file")
        echo "$file: HTTP $code"
        if [ "$code" = "200" ]; then
            curl -s "$target$file" | head -5
        fi
    done
    
    echo ""
    echo ""
done
