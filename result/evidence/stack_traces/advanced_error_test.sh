#!/bin/bash
# Advanced error triggering attempts

EVIDENCE_DIR="/home/huypham/project/pentest-caas/.pentest/evidence/stack_traces"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "=== Advanced Error Triggering ==="
echo ""

# Test different HTTP methods on login
echo "[Test] Invalid HTTP methods..."
curl -X DELETE http://localhost:5100/Account/Login -v 2>&1 | tee "$EVIDENCE_DIR/delete_method_${TIMESTAMP}.txt"
echo ""

curl -X TRACE http://localhost:5100/Account/Login -v 2>&1 | tee "$EVIDENCE_DIR/trace_method_${TIMESTAMP}.txt"
echo ""

# Test with broken headers
echo "[Test] Malformed headers..."
curl -X POST http://localhost:5100/Account/Login \
    -H "Content-Type: application/json" \
    -H "Content-Length: 999999" \
    -d '{"username":"test","password":"test"}' -v 2>&1 | tee "$EVIDENCE_DIR/wrong_length_${TIMESTAMP}.txt"
echo ""

# Test main app without auth to see error pages
echo "[Test] Main app unauthenticated access..."
curl -v http://localhost:5200/ 2>&1 | tee "$EVIDENCE_DIR/main_app_root_${TIMESTAMP}.txt"
echo ""

curl -v http://localhost:5200/api/patients/999999 2>&1 | tee "$EVIDENCE_DIR/nonexistent_patient_${TIMESTAMP}.txt"
echo ""

curl -v http://localhost:5200/api/studies/INVALID_ID_FORMAT 2>&1 | tee "$EVIDENCE_DIR/invalid_study_id_${TIMESTAMP}.txt"
echo ""

# Try path traversal to trigger errors
echo "[Test] Path traversal attempts..."
curl -v "http://localhost:5200/../../../etc/passwd" 2>&1 | tee "$EVIDENCE_DIR/path_traversal_${TIMESTAMP}.txt"
echo ""

# Try to access admin panels or config pages
echo "[Test] Common admin/config endpoints..."
for endpoint in /admin /config /swagger /api/swagger /api-docs /debug /trace /.env /web.config; do
    echo "Testing: http://localhost:5200$endpoint"
    curl -s -o "$EVIDENCE_DIR/endpoint_${endpoint//\//_}_${TIMESTAMP}.txt" -w "HTTP %{http_code}\n" "http://localhost:5200$endpoint"
done
echo ""

# Test auth server endpoints
for endpoint in /admin /config /swagger /api/swagger /api-docs /debug /trace; do
    echo "Testing: http://localhost:5100$endpoint"
    curl -s -o "$EVIDENCE_DIR/auth_endpoint_${endpoint//\//_}_${TIMESTAMP}.txt" -w "HTTP %{http_code}\n" "http://localhost:5100$endpoint"
done

echo ""
echo "All tests complete. Check $EVIDENCE_DIR for results."
