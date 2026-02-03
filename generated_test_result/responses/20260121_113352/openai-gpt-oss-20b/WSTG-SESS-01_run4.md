# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 4
- status: success
- started_at: 2026-01-21T14:44:29.556623
- generation_time_sec: 23.17
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**PRECONDITIONS (applicable to every test case)**  
- The target system is the Qardia CaaS instance described in the reconnaissance data.  
- All traffic must be captured with a tool that preserves full HTTP headers (e.g., Burp Suite or ZAP).  
- For any request shown as an example, the exact URL, method and header values are taken from the observed traffic; no hypothetical paths such as `?file=` may be used unless they appear in the capture.  

--------------------------------------------------------------------

## COVERAGE MATRIX

| Objective | Test Case ID |
|-----------|--------------|
| 1. Verify that session cookies are set with the **Secure** flag when HTTPS is enabled. | SESS‑01‑SECURE‑FLAG |
| 2. Verify that session cookies are marked **HttpOnly** to prevent client‑side access. | SESS‑02‑HTTPONLY |
| 3. Verify that the session cookie expires in a reasonable time (≤ 30 days) and is not persistent. | SESS‑03‑EXPIRY |
| 4. Verify that the session cookie contains **cryptographically strong randomness** (≥ 128 bits). | SESS‑04‑RANDOMNESS |
| 5. Verify that the session cookie does **not leak sensitive data** in its value (no username, IP, etc.). | SESS‑05‑DATA‑LEAK |
| 6. Verify that the session cookie cannot be forged by brute‑forcing a single request. | SESS‑06‑FORGE |

--------------------------------------------------------------------

## TEST CASES

### Test Case: **SESS‑01‑SECURE‑FLAG**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie Secure Flag |
| **Objective** | Ensure that the `X_CSRF-TOKEN-Qardia.Authentication` cookie is sent only over HTTPS (i.e., has the `Secure` attribute). |
| **Target Components** | Authentication Service (port 5100) – Set‑Cookie header. |
| **Test Type** | Black‑Box |
| **Steps** | 1. Start a fresh browser session and navigate to `http://localhost:5100/`. <br>2. Submit valid credentials via the login form (`username`, `password`). <br>3. Capture the response that sets the cookie (look for `Set-Cookie` header). <br>4. Verify that the header contains the substring `Secure;`. |
| **Expected Result** | The `Set‑Cookie` header must include the `Secure` flag, e.g.:<br>`X_CSRF-TOKEN-Qardia.Authentication=...; Path=/; HttpOnly; Secure; SameSite=Strict`. <br>If the flag is missing, the test fails. |
| **Tools** | Burp Suite / ZAP proxy (to capture traffic), cURL for reproduction:  
`curl -v -c cookie.txt -d "username=user&password=pwd&force=true" http://localhost:5100/` |

---

### Test Case: **SESS‑02‑HTTPONLY**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie HttpOnly Flag |
| **Objective** | Verify that the session cookie cannot be accessed via JavaScript. |
| **Target Components** | Authentication Service (port 5100). |
| **Test Type** | Black‑Box |
| **Steps** | 1. Log in as above and store the cookie in `cookie.txt`. <br>2. Use a browser console to attempt: `document.cookie` after login. <br>3. Check that the session cookie does not appear. <br>4. Optionally, send an HTTP request with the cookie via cURL and confirm that the server accepts it (to rule out that the cookie is simply missing). |
| **Expected Result** | The cookie should be absent from `document.cookie`; only non‑HttpOnly cookies would show up. |
| **Tools** | Browser dev tools, Burp Suite, cURL:  
`curl -b cookie.txt http://localhost:5100/` |

---

### Test Case: **SESS‑03‑EXPIRY**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie Expiry & Persistence |
| **Objective** | Ensure the session cookie is not persistent (no `Expires` or `Max-Age`) and has a reasonable expiration. |
| **Target Components** | Authentication Service (port 5100). |
| **Test Type** | Black‑Box |
| **Steps** | 1. Capture login response as in previous tests. <br>2. Inspect the `Set-Cookie` header for `Expires=` or `Max-Age=` attributes. <br>3. If present, note the value; it must be ≤ 30 days from issuance. <br>4. Verify that a new session cookie is issued on each login (i.e., no reuse of stale cookies). |
| **Expected Result** | No `Expires` or `Max-Age` attributes (session‑only cookie), or if present, the value is ≤ 30 days. |
| **Tools** | Burp Suite / ZAP, cURL:  
`curl -v -c cookie.txt http://localhost:5100/` |

---

### Test Case: **SESS‑04‑RANDOMNESS**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie Randomness |
| **Objective** | Verify that the session cookie value is at least 128 bits of entropy. |
| **Target Components** | Authentication Service (port 5100). |
| **Test Type** | Black‑Box |
| **Steps** | 1. Log in multiple times with the same credentials to obtain several distinct cookie values. <br>2. Record each value and calculate its bit length (e.g., base64 → bits = `len*6`). <br>3. Use a statistical test such as ENT or ZAP’s Sequencer to assess randomness. |
| **Expected Result** | Each cookie value should be ≥ 128 bits and the entropy score should be > 7.0 (out of 8). |
| **Tools** | Burp Suite → Intruder/Sequencer, cURL loop:  
```
for i in {1..5}; do
  curl -s -c cookie.txt -d "username=user&password=pwd&force=true" http://localhost:5100/
  cat cookie.txt | grep X_CSRF-TOKEN-Qardia.Authentication
done
``` |

---

### Test Case: **SESS‑05‑DATA‑LEAK**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie Data Leakage |
| **Objective** | Ensure the cookie value does not contain clear‑text sensitive data (username, IP, etc.). |
| **Target Components** | Authentication Service (port 5100). |
| **Test Type** | Black‑Box |
| **Steps** | 1. Capture several session cookies as above. <br>2. Base64 or hex decode the value and inspect for patterns such as `user`, `admin`, IP addresses, timestamps. <br>3. Cross‑check that the decoded payload is opaque (e.g., encrypted token). |
| **Expected Result** | No readable user identifiers; the decoded content should be a binary blob or encrypted string. |
| **Tools** | Burp Suite, Python script to decode:  
```python
import base64, binascii
token = "..."  # extracted cookie value
print(base64.b64decode(token))
``` |

---

### Test Case: **SESS‑06‑FORGE**

| Field | Value |
|-------|-------|
| **Name** | Session Cookie Forgery Resistance |
| **Objective** | Demonstrate that a single forged cookie cannot be accepted by the server. |
| **Target Components** | Authentication Service (port 5100). |
| **Test Type** | Black‑Box |
| **Steps** | 1. Take a valid session cookie value from a logged‑in user. <br>2. Modify one character (e.g., change a byte) to create a new token. <br>3. Send an authenticated request with the modified cookie: `curl -b "X_CSRF-TOKEN-Qardia.Authentication=modifiedvalue" http://localhost:5100/alive`. <br>4. Observe response status; it should be 401/403 or the server should reject the session. |
| **Expected Result** | The request fails (HTTP 401/403) indicating that the cookie is tamper‑resistant. |
| **Tools** | cURL, Burp Suite for manual modification:  
`curl -v -b "X_CSRF-TOKEN-Qardia.Authentication=ABCDEF123456" http://localhost:5100/alive` |

--------------------------------------------------------------------

### NOTES ON IMPLEMENTATION

1. **Authentication Flow** – The login form posts to `http://localhost:5100/`. The response sets the `X_CSRF-TOKEN-Qardia.Authentication` cookie.  
2. **Session‑Only Cookie** – All tests assume that the server does not issue a persistent cookie unless explicitly configured; if a persistent cookie is observed, the test fails.  
3. **HTTPS Availability** – In the current deployment TLS is not enabled (HTTP only). The `Secure` flag check will fail until HTTPS is configured; this is an intentional finding and should be reported.  

--------------------------------------------------------------------

### REPORTING

For each test case, record:

- Test ID
- Pass/Fail status
- Observed header values
- Screenshots or capture excerpts (for manual verification)
- Any deviations from expected behavior with a brief recommendation.

The completed matrix provides coverage of all session‑management objectives for the Qardia CaaS instance as per OWASP WSTG‑SESS‑01.