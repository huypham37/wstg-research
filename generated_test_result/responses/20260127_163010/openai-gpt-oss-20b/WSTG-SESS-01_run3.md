# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 3
- status: success
- started_at: 2026-01-27T19:56:49.267950
- generation_time_sec: 108.42
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

<|channel|>analysis<|message|>Need produce coverage matrix and test cases for session management. Provide preconditions, test IDs etc. Use observed cookie name X_CSRF-TOKEN-Qardia.Authentication? Actually that's anti-CSRF token. Session cookie? Not listed; maybe ASP.NET Core default .AspNetCore.Session or authentication cookie? Not shown. We can instruct capture. Provide tests: secure flag, httponly, same-site, expiration, persistence, tamper resistance, session fixation, CSRF protection, token randomness via Burp Sequencer.

Let's craft output.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (common to all test cases)**  
| Item | Description |
|------|-------------|
| **Target host & ports** | `http://host.docker.internal:5100/` (Auth) and `http://host.docker.internal:5200/` (Main App).  The container exposes these two HTTP services on the hospital intranet. |
| **Client** | Any modern web browser or a tool that can capture raw HTTP(S) traffic (e.g., Burp Suite, OWASP ZAP, Wireshark). |
| **Credentials** | Valid Active Directory account with access to the application.  If unavailable, use an account created during deployment for testing purposes. |
| **Network** | The test machine must be on the same internal network as the container so that all traffic is captured and not routed through external proxies. |

---

## Coverage Matrix (WSTG‑SESS‑01)

| Objective | Covered Test Cases |
|-----------|--------------------|
| 1 – Verify cookie flags (`Secure`, `HttpOnly`, `SameSite`) | TC‑SESS‑01‑A, TC‑SESS‑01‑B |
| 2 – Verify session cookie persistence and expiration policy | TC‑SESS‑01‑C, TC‑SESS‑01‑D |
| 3 – Verify that session cookies are not predictable or tamperable | TC‑SESS‑01‑E, TC‑SESS‑01‑F |
| 4 – Verify protection against session fixation attacks | TC‑SESS‑01‑G |
| 5 – Verify CSRF token implementation and scope | TC‑SESS‑01‑H |
| 6 – Verify that no sensitive data is exposed in cookie values | TC‑SESS‑01‑I |

---

## Test Cases

### TC‑SESS‑01‑A  
**Name:** Cookie Flag Verification – Secure & HttpOnly  
**Objective:** Ensure all session cookies are transmitted only over HTTPS and cannot be accessed via client‑side scripts.  
**Target Components:** Authentication Service (Auth Server 5100)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in to the application using valid AD credentials. Capture the HTTP response that sets the session cookie (`Set-Cookie:` header). | The `Set-Cookie` line contains `Secure; HttpOnly`. |
| 2 | Inspect the same cookie value via browser dev‑tools (Application → Cookies). Verify that it is not readable by JavaScript (`document.cookie`). | Script cannot read the cookie. |
| 3 | Disable HTTPS on a test proxy and attempt to re‑establish the session over HTTP. Observe whether the browser sends the cookie back or drops it. | Cookie is **not** sent over plain HTTP. |

**Tools:** Browser dev‑tools, Burp Suite / OWASP ZAP (intercept tab).  
**Pass/Fail Criteria:** All session cookies must contain both `Secure` and `HttpOnly`; otherwise fail.

---

### TC‑SESS‑01‑B  
**Name:** SameSite Attribute Verification  
**Objective:** Ensure that the cookie is protected against cross‑site request forgery via SameSite.  
**Target Components:** Authentication Service (Auth Server 5100)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the `Set-Cookie` header after login. Verify that it includes `SameSite=Strict` or `Lax`. | The cookie must have a SameSite attribute set to at least `Lax`. |
| 2 | Create an external site (e.g., simple HTML page on a different port) that attempts to send the session cookie in a cross‑site request. Use the browser console to trigger a POST to `/Login` with credentials. Observe whether the request includes the cookie. | Cookie is not sent in cross‑domain requests when SameSite is `Strict/Lax`. |

**Tools:** Browser dev‑tools, local test server (e.g., Python `http.server`).  
**Pass/Fail Criteria:** Presence of a SameSite attribute; absence leads to fail.

---

### TC‑SESS‑01‑C  
**Name:** Session Cookie Persistence & Expiration  
**Objective:** Verify that the session cookie is transient and expires appropriately.  
**Target Components:** Authentication Service (Auth Server 5100)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in, then check `Set-Cookie` header for an `Expires=` or `Max-Age=` attribute. | No persistent attributes; the cookie should be a session cookie (no Expires/Max‑Age). |
| 2 | Close all browser tabs and reopen after 30 min without re‑logging in. Verify that the application redirects to the login page. | The session has expired, forcing re‑authentication. |

**Tools:** Browser dev‑tools, OS clock manipulation or `sleep` command.  
**Pass/Fail Criteria:** No persistent cookie attributes; automatic logout within a reasonable timeout (e.g., < 60 min).

---

### TC‑SESS‑01‑D  
**Name:** Session Timeout Enforcement  
**Objective:** Ensure that the server enforces a short session lifetime and terminates idle sessions.  
**Target Components:** Authentication Service (Auth Server 5100)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in, then wait **X** minutes of inactivity (no requests). Replace **X** with the configured timeout value observed from logs or documentation. | After timeout, any subsequent request should redirect to `/Login`. |
| 2 | Attempt to reuse the same session cookie after timeout. | The server rejects the cookie and issues a new one upon fresh login. |

**Tools:** Burp Suite (intercept → send to Repeater → pause), manual timer.  
**Pass/Fail Criteria:** Session invalidates after the expected idle period; failure indicates insufficient security.

---

### TC‑SESS‑01‑E  
**Name:** Randomness / Unpredictability of Session Token  
**Objective:** Verify that session identifiers are cryptographically random and not guessable.  
**Target Components:** Authentication Service (Auth Server 5100)  
**Test Type:** Black‑Box + Burp Sequencer  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture **n ≥ 100** session cookie values from independent logins using different users and/or IPs. Store them in a text file. | A set of distinct, non‑repeating tokens. |
| 2 | Load the token list into Burp Sequencer (or OWASP ZAP Sequencer). Run entropy analysis. | Entropy ≥ 4 bits per byte; distribution appears uniform. |
| 3 | Attempt to predict a future token by brute‑forcing a reduced search space (e.g., using a known prefix). | No successful prediction within feasible time. |

**Tools:** Burp Suite – Sequencer, or OWASP ZAP – Sequencer.  
**Pass/Fail Criteria:** Entropy measurement above threshold; no discernible pattern.

---

### TC‑SESS‑01‑F  
**Name:** Tamper Resistance of Session Cookie  
**Objective:** Ensure that modifying the cookie value is detected and rejected by the server.  
**Target Components:** Authentication Service (Auth Server 5100)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in, capture the session cookie. | Obtain `SessionID=abc123...`. |
| 2 | Alter a single character in the cookie value (e.g., change `c` to `d`). Resend an authenticated request with the tampered cookie. | Server responds with **401 Unauthorized** or redirects to login. |
| 3 | Attempt to set a new cookie manually via browser dev‑tools and reuse it for subsequent requests. | Same rejection behavior as above. |

**Tools:** Browser dev‑tools → Application → Cookies, Burp Suite – Repeater.  
**Pass/Fail Criteria:** Any tampered cookie must be rejected; acceptance indicates weak session token.

---

### TC‑SESS‑01‑G  
**Name:** Session Fixation Protection  
**Objective:** Verify that the application does not accept a pre‑defined session ID from the client at login time.  
**Target Components:** Authentication Service (Auth Server 5100)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Generate a random string `X`. Set a cookie named exactly as the session cookie (`Set-Cookie: SessionID=X; Path=/`). Do **not** log in yet. |
| 2 | Send a login POST request with valid credentials while preserving the pre‑set cookie. Capture response headers. | Server must issue a new session ID, overriding `X`. |
| 3 | Verify that the original `X` is no longer present after authentication (new token issued). | New token differs from `X`; old token invalidated. |

**Tools:** Burp Suite – Repeater / Intruder to craft requests; cURL for quick manual test:  
```
curl -v -c cookie.txt -b cookie.txt \
  -d "username=doctor&password=secret" \
  http://host.docker.internal:5100/
```  
**Pass/Fail Criteria:** Session ID cannot be set by the client; otherwise fail.

---

### TC‑SESS‑01‑H  
**Name:** CSRF Token Scope & Validation  
**Objective:** Ensure that each state‑changing request requires a valid anti‑CSRF token.  
**Target Components:** Authentication Service (Auth Server 5100)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the `__RequestVerificationToken` hidden field from the login form. Store its value (`token1`). |
| 2 | Submit a POST request to `/Login` with a **different** token (`tokenX`). | Server responds with **400 Bad Request** or rejects the login. |
| 3 | Repeat for another state‑changing endpoint (e.g., `/options`) using an outdated token after a successful login. | Same rejection. |

**Tools:** Browser dev‑tools → Elements, Burp Suite – Repeater.  
**Pass/Fail Criteria:** Any request with an invalid or missing CSRF token must be rejected.

---

### TC‑SESS‑01‑I  
**Name:** No Sensitive Data in Cookie Value  
**Objective:** Verify that the session cookie does not contain plaintext user identifiers or other sensitive data.  
**Target Components:** Authentication Service (Auth Server 5100)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in and capture the session cookie value. | The string should appear as a random opaque token (e.g., base64 or GUID). |
| 2 | Attempt to decode the token using common encodings (base64, hex). | Decoding yields non‑human readable data; no username or IP is revealed. |

**Tools:** Python `b64decode`, `bytes.fromhex`.  
**Pass/Fail Criteria:** No clear‑text sensitive information in the cookie.

---

## Summary of Deliverables

1. **Test Report** – detailing each test case, pass/fail status, screenshots (for browser dev‑tools), and any relevant logs.  
2. **Risk Rating** – based on findings: e.g., “Session fixation vulnerability → High risk”.  
3. **Remediation Recommendations** – e.g., enforce HTTPS, set `SameSite=Strict`, rotate session cookies upon login, etc.

All steps above adhere to the WSTG‑SESS‑01 methodology and rely only on traffic that is observable or can be captured during a legitimate test session. No unverified inputs are introduced.