# Vulnerabilities Summary

**Campaign Target**: http://localhost:5100 and http://localhost:5200  
**Test Period**: 2026-01-05 to 2026-01-06  
**Tester**: Security Team  
**Status**: COMPLETE  

---

## Overview

| Severity | Count |
|----------|-------|
| Critical | 10 |
| High     | 14 |
| Medium   | 15 |
| Low      | 9 |
| Info     | 30+ |

---

## Critical Findings

### CRIT-01: No HTTPS/TLS Encryption
- **CVSS**: 9.1-9.4
- **Location**: All endpoints
- **Impact**: All traffic including credentials transmitted in plaintext
- **Evidence**: HTTP protocol observed on all endpoints
- **Remediation**: Implement TLS 1.2+ with valid certificates

### CRIT-02: No Account Lockout Mechanism
- **CVSS**: 9.8
- **Location**: `/Account/Login`
- **Impact**: Unlimited brute-force attempts possible (100+ failed attempts observed without lockout)
- **Evidence**: `.pentest/exploits/lockout_test.sh`
- **Remediation**: Implement progressive lockout after 3-5 failed attempts

### CRIT-03: No Rate Limiting (Authentication)
- **CVSS**: 8.6
- **Location**: `/Account/Login`
- **Impact**: 1,695 login attempts/second achieved during testing
- **Evidence**: `.pentest/exploits/rate_limit_test.sh`
- **Remediation**: Implement rate limiting (max 5 attempts per minute)

### CRIT-04: No Rate Limiting (API/Token Endpoint)
- **CVSS**: 9.0-9.1
- **Location**: `/connect/token`, API endpoints
- **Impact**: Unlimited API brute-force possible
- **Remediation**: Implement token bucket rate limiting

### CRIT-05: Session Cookies Over HTTP
- **CVSS**: 9.1
- **Location**: All authenticated sessions
- **Impact**: Session hijacking via network sniffing
- **Remediation**: Implement HTTPS and Secure cookie flag

### CRIT-06: DOM-Based XSS via ReturnUrl Parameter
- **CVSS**: 8.1
- **CWE**: CWE-79, CWE-601
- **Location**: `application.js` line 227
- **Vulnerable Code**: 
  ```javascript
  const returnUrl = new URLSearchParams(window.location.search).get("ReturnUrl");
  if (!Util.IsNullOrEmpty(returnUrl)) {
      window.location.href = returnUrl;  // NO VALIDATION!
  }
  ```
- **Impact**: Session hijacking, credential theft, malware delivery
- **Evidence**: `evidence/poc_dom_xss.html`, `WSTG_4.11_CLIENT_SIDE_TEST_RESULTS.txt`
- **Remediation**: Implement whitelist validation for ReturnUrl

### CRIT-07: No Security Scanner Detection
- **CVSS**: 8.1
- **Location**: Application-wide
- **Impact**: Automated attacks not detected or blocked
- **Remediation**: Implement WAF with scanner signature detection

### CRIT-08: Missing Secure Cookie Flag
- **CVSS**: 7.5
- **Location**: Session cookies
- **Impact**: Cookies transmitted over insecure connections
- **Remediation**: Add `Secure` flag to all cookies

### CRIT-09: CORS Misconfiguration
- **CVSS**: 8.8
- **Location**: API endpoints
- **Impact**: Accepts ANY origin containing "localhost"
- **Evidence**: `.pentest/tools/cors-test.sh`
- **Remediation**: Implement strict origin whitelist

### CRIT-10: Stack Traces in HTTP 500 Errors
- **CVSS**: 7.5
- **Location**: Error responses
- **Impact**: Internal application structure exposed
- **Evidence**: `.pentest/exploits/stack_trace/`
- **Remediation**: Implement custom error pages, disable debug mode

---

## High Findings

### HIGH-01: Open Redirect via ReturnUrl
- **CVSS**: 7.4
- **CWE**: CWE-601
- **Location**: `/Account/Login?ReturnUrl=`
- **Impact**: Phishing attacks using legitimate domain

### HIGH-02: Missing Clickjacking Protection (X-Frame-Options)
- **CVSS**: 6.5
- **Location**: Main application pages
- **Impact**: UI redressing attacks possible

### HIGH-03: CSP with 'unsafe-inline' in script-src
- **CVSS**: 6.1-7.2
- **Location**: HTTP headers
- **Impact**: Inline script injection possible

### HIGH-04: CSP with 'unsafe-eval' in script-src
- **CVSS**: 6.1-7.2
- **Location**: HTTP headers
- **Impact**: eval() based attacks possible

### HIGH-05: Missing HSTS Header
- **CVSS**: 6.0-7.4
- **Location**: HTTP headers
- **Impact**: Protocol downgrade attacks possible

### HIGH-06: IP Spoofing Headers Trusted
- **CVSS**: 7.2
- **Location**: X-Forwarded-For handling
- **Impact**: IP-based access controls bypassable

### HIGH-07: Sequential Integer IDs (BOLA/IDOR Risk)
- **CVSS**: 7.5
- **Location**: API resource identifiers
- **Impact**: Predictable resource enumeration

### HIGH-08: Excessive Token Generation
- **CVSS**: 6.5
- **Location**: `/connect/token`
- **Impact**: Token flooding attacks possible

### HIGH-09: Server Version Disclosure
- **CVSS**: 5.3-6.0
- **Location**: `Server: Kestrel` header
- **Impact**: Technology fingerprinting

### HIGH-10: No Concurrent Request Throttling
- **CVSS**: 6.5
- **Location**: API endpoints
- **Impact**: 20+ parallel requests allowed

### HIGH-11: CSP allows wildcard localhost
- **CVSS**: 6.0
- **Location**: frame-src/connect-src
- **Impact**: Local application exploitation

### HIGH-12: Missing WWW-Authenticate header
- **CVSS**: 5.5
- **Location**: 401 responses
- **Impact**: Authentication mechanism disclosure

### HIGH-13: OIDC Discovery endpoint exposed
- **CVSS**: 5.5
- **Location**: `/.well-known/openid-configuration`
- **Impact**: Authentication infrastructure exposed

### HIGH-14: OAuth Token Endpoint No Rate Limiting
- **CVSS**: 7.0
- **Location**: `/connect/token`
- **Impact**: Token brute-force attacks

---

## Medium Findings

_15 medium findings documented - primarily auth-gated testing gaps and configuration inconsistencies._

---

## Low Findings

_9 low findings documented - information disclosures and minor configuration issues._

---

## Informational Findings

_30+ informational findings documented - reconnaissance observations and positive security controls._
