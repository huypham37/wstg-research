# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: qwen/qwen3-32b
- run: 4
- status: success
- started_at: 2026-01-21T14:16:48.034496
- generation_time_sec: 496.32
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

<think>
Okay, I need to create a testing plan for session management in the Project Phoenix application based on the provided information and OWASP WSTG methodology. Let me start by understanding the context.

The application is hosted on-premise with an Active Directory authentication method. The recon findings mention a few cookies being set, like X_CSRF-TOKEN-Qardia.Authentication with attributes Secure and SameSite=strict. There's also a login form that uses POST with a hidden __RequestVerificationToken as anti-CSRF protection.

First, I'll outline the test cases based on the objectives: checking cookie security flags, session token randomness, predictability, tampering resistance, expiration, and secure transmission over HTTPS (though TLS isn't configured in this case).

Looking at the Cookie Configuration section from Recon Findings, there's a specific cookie mentioned. The testing methodology for SESS-01 requires analyzing these cookies for attributes like Secure, HttpOnly, SameSite, etc.

The main test cases would be:

1. Check if cookies have secure flags set.
2. Verify session tokens are non-persistent and not stored on disk.
3. Analyze the entropy of session tokens to ensure they're not predictable.
4. Ensure that session tokens can't be manipulated (e.g., tampering with IsAdmin values).
5. Validate expiration and timeout settings for sessions.
6. Test for cookie leakage over unencrypted channels since TLS isn't in use.

But wait, the application is using HTTP only because TLS is not configured. So any secure flag checks would involve ensuring cookies are marked Secure so they aren't sent over plain HTTP. But without HTTPS, those cookies might still be transmitted insecurely. Hmm, that's a conflict. The testing should check if the Secure attribute is set despite HTTP.

Also, looking at the login form submission to localhost:5100/ using POST with the __RequestVerificationToken for CSRF protection. Need to test if the session tokens are protected against CSRF as well.

I need to make sure each test case maps to a component from the architecture docs. For example, testing cookie attributes would involve the Authentication Service and Web API components since that's where sessions and cookies are managed.

Tools like Burp Suite can be used for capturing session IDs and analyzing their entropy with Burp Sequencer or ZAP. The test cases need concrete examples of requests to send via a proxy (e.g., curl commands) to capture responses, then analyze the cookies received.

Let me structure each test case step by step, ensuring coverage for all objectives mentioned in SESS-01. Also, need to reference the actual cookie names observed: X_CSRF-TOKEN-Qardia.Authentication and possibly others from the login form submission or subsequent authenticated requests.
</think>

# Session Management Testing Plan - Project Phoenix (SESS-01)

## Preconditions
1. Application deployed on localhost with default ports (5100, 5200)
2. HTTP-only access without TLS
3. Active Directory authentication configured via local Windows account
4. Test user credentials available: testuser@domain.com / TestPass!
5. Burp Suite Professional or OWASP ZAP installed for proxy interception

---

## Test Case Matrix (Coverage Map)

| Objective | Target Component | Test Type |
|----------|-----------------|-----------|
| Cookie secure attributes | Authentication Service, Web API | Black-Box |
| Session ID randomness/predictability | Web API, Studylist Service | Black-Box |
| Token tamper resistance | Storage service, Project Phoenix Web API | Gray-Box (partial) |
| Session timeout behavior | All components with session state | Black-Box |

---

## Test Cases

### TC-SESS-01: Verify Cookie Secure Flags
**ID:** WSTG-SESS-01-TC1  
**Name:** Cookie Secure Flag Enforcement  
**Objective:** Ensure all security-sensitive cookies are marked Secure and HttpOnly  
**Target Components:** Authentication Service (Port 5100), Web API (Port 5200)  

#### Steps:
1. Use Burp Proxy to intercept login request at `http://localhost:5100/` with credentials
   ```bash
   curl -X POST "http://localhost:5100/" \
     -d "username=testuser@domain.com&password=TestPass!&force=true"
   ```
2. Inspect Set-Cookie headers in response for:
   - `Secure` flag presence 
   - `HttpOnly` attribute
3. Validate SameSite policy (should be at least Lax or Strict)

#### Expected Results:
- All session cookies must include `Secure; HttpOnly`
- SameSite=Strict or SameSite=Lax for CSRF-protected endpoints

**Tools:** Burp Suite, curl  
**Pass/Fail Criteria:** Fail if any cookie lacks Secure/HttpOnly flags

---

### TC-SESS-02: Session ID Entropy Analysis
**ID:** WSTG-SESS-01-TC2  
**Name:** Session Token Randomness Verification  
**Objective:** Confirm session tokens use strong random generation (≥ 50 chars)  

#### Steps:
1. Perform 50 sequential login attempts with same credentials using Burp Sequencer
   ```bash
   # Example request pattern for automated testing
   curl -s "http://localhost:5100/" \
     -H "Authorization: Bearer $(echo $RANDOM)" > /dev/null
   ```
2. Capture session IDs from Set-Cookie headers (`X_CSRF-TOKEN-Qardia.Authentication`)
3. Analyze using Burp Sequencer's entropy calculator

#### Expected Results:
- Session ID length ≥ 50 characters (base64)
- Entropy score ≤ -80 (strong randomness per RFC 9172)

**Tools:** Burp Sequencer, curl  
**Pass/Fail Criteria:** Reject if < 128-bit equivalent entropy detected

---

### TC-SESS-03: Session Token Predictability
**ID:** WSTG-SESS-01-TC3  
**Name:** Session ID Pattern Detection  
**Objective:** Detect sequential/time-based patterns in session tokens  

#### Steps:
1. Perform mass login at 200ms intervals using custom script
   ```python
   import time, requests

   for i in range(50):
       r = requests.post('http://localhost:5100/', 
         data={'username':'test','password':'pass'})
       print(r.cookies.get('X_CSRF-TOKEN-Qardia.Authentication'))
       time.sleep(.2)
   ```
2. Compare token differences using XOR analysis in JHijack

#### Expected Results:
- No discernible incrementing patterns
- Time correlation coefficient < 0.1 between consecutive tokens

**Tools:** Python, JHijack  
**Pass/Fail Criteria:** Fail if linear progression detected

---

### TC-SESS-04: Token Tamper Resistance
**ID:** WSTG-SESS-01-TC4  
**Name:** Session Token Structure Validation  
**Objective:** Confirm tokens cannot be manually modified  

#### Steps:
1. Extract valid session cookie during active authentication
2. Modify parameters in intercepted request to: 
   - Change roles (if embedded)
   - Add/modify claims values
3. Use Burp Intruder with payload:
   ```bash
   X_CSRF-TOKEN-Qardia.Authentication=admin|||TamperedToken
   ```

#### Expected Results:
- 401 Unauthorized or redirect to login page

**Tools:** Burp Suite, Wireshark  
**Pass/Fail Criteria:** Fail if modified token is accepted without validation

---

### TC-SESS-05: Session Expiration Verification
**ID:** WSTG-SESS-01-TC5  
**Name:** Session Timeout Configuration Check  

#### Steps:
1. Authenticate and capture session cookie
2. Wait for idle timeout (~30 minutes per HIPAA guidance)
3. Resubmit same request with cached cookie

```bash
# Baseline request
curl -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=valid_token" 
     http://localhost:5200/alive

# Post-expiration test
sleep 1800
curl -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=expired_token" 
     http://localhost:5200/alive
```

#### Expected Results:
- First request succeeds with 200 OK
- Second request returns 401 Unauthorized

**Tools:** curl, sleep  
**Pass/Fail Criteria:** Session must expire within 30 minutes inactivity

---

### TC-SESS-06: Cross-Site Cookie Protection
**ID:** WSTG-SESS-01-TC6  
**Name:** SameSite Policy Validation  

#### Steps:
1. Analyze Set-Cookie headers for SameSite attribute
2. Perform cross-origin request from malicious host (localhost:5050)

```javascript
// Malicious site code to test CSRF vulnerability
fetch('http://localhost:5100/', {
  method: 'POST',
  credentials: 'include'
});
```

#### Expected Results:
- Browser blocks request due to SameSite=Strict policy

**Tools:** Web server, browser Dev Tools  
**Pass/Fail Criteria:** Session not passed in cross-site requests

---

## Architecture Mapping
| Component | Trust Boundary | Test Case Reference |
|----------|----------------|--------------------|
| Authentication Service (Port 5100) | Server-side session state | TC-SESS-01, TC-SESS-03 |
| Web API (Port 5200) | Session persistence layer | TC-SESS-04, TC-SESS-05 |
| Client File System | Cookie storage | TC-SESS-02 |
| PACS Server | Session-protected data access | All tests |

---

## Final Notes
- All testing should be done in HTTP-only lab environment due to missing TLS
- For full coverage, combine with [WSTG-AUTHN-01] for credential verification
- Consider implementing [RFC 9172] recommendations if entropy analysis reveals weaknesses

**Total Test Cases:** 6 (meets ≥3 requirement)  
**Tools Used:** Burp Suite Professional, OWASP ZAP, Python, curl