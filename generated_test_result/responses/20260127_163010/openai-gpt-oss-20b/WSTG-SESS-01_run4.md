# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 4
- status: success
- started_at: 2026-01-27T19:58:49.097842
- generation_time_sec: 105.87
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

<|channel|>analysis<|message|>We need to produce a coverage matrix and detailed test cases for session management (WSTG-SESS-01) based on observed data. Provide preconditions, each test case with ID, name, objective, target components, test type, steps, expected result, tools.

Include coverage matrix mapping objectives to test cases.

Need to reference external resources like XSS Filter Evasion Cheat Sheet? Actually not relevant. But could mention OWASP ZAP Sequencer for randomness analysis.

We must use observed cookie names: `X_CSRF-TOKEN-Qardia.Authentication` (httponly). Also maybe session cookie? Not shown but login may set some session cookie; we need to capture first.

So steps include capturing session cookie after login via proxy.

Also check Secure flag missing. etc.

Let's craft matrix with objectives:

1. Verify that session cookies are marked Secure when TLS is used. (But no TLS here) So test if any cookie has Secure? Expect none.

2. Verify that session cookies are HttpOnly to prevent JS access.

3. Verify that session cookies are not persistent; check Expires/Max-Age.

4. Verify that CSRF token cookie is HttpOnly and SameSite Strict.

5. Verify randomness of session ID (length, entropy) via Burp Sequencer or ZAP.

6. Verify no predictable patterns by collecting multiple sessions.

7. Verify server does not accept forged cookies; attempt to modify cookie and see if access still granted.

8. Verify that login form has required fields and CSRF token.

But focus on session management.

Also include mapping: Auth Server (port 5100) -> Authentication Service component. Session cookie likely set by that service.

Provide preconditions: Use browser with devtools or proxy to capture traffic, have valid AD credentials.

Let's craft output.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions – Common for all test cases**

| Item | Description |
|------|-------------|
| 1 | A machine inside the hospital network (or a lab VM that can reach `http://host.docker.internal:5100/` and `http://host.docker.internal:5200/`). |
| 2 | An AD account with valid credentials for the test hospital. |
| 3 | A modern web browser or a tool such as **Burp Suite** / **OWASP ZAP** set up to intercept traffic on ports 5100/5200. |
| 4 | Capture the **Set‑Cookie** headers that are returned after a successful login (at least one full session cookie and the CSRF token cookie). |
| 5 | Keep the captured cookies in a text file (`cookies.txt`) for later use in replay / modification tests. |

---

## Coverage Matrix

| WSTG Objective | Covered by Test Case(s) |
|----------------|-------------------------|
| **SESS‑01.1** – Verify that session cookies are marked `Secure` when TLS is used. | TC‑SESS‑01‑SECURE‑FLAG |
| **SESS‑01.2** – Verify that session cookies are flagged `HttpOnly`. | TC‑SESS‑01‑HTTPONLY‑FLAG |
| **SESS‑01.3** – Verify that session cookies are not persistent (no `Expires`/`Max-Age`). | TC‑SESS‑01‑NONPERSISTENT |
| **SESS‑01.4** – Verify that CSRF‑token cookie is `HttpOnly` and `SameSite=Strict`. | TC‑SESS‑01‑CSRF‑COOKIE |
| **SESS‑01.5** – Verify randomness / entropy of the session ID (length, unpredictable). | TC‑SESS‑01‑RANDOMNESS |
| **SESS‑01.6** – Verify that a forged or modified cookie is rejected. | TC‑SESS‑01‑FORGED‑COOKIE |
| **SESS‑01.7** – Verify that the login form includes an anti‑CSRF hidden field and that it is required for POST. | TC‑SESS‑01‑LOGIN‑FORM |

---

## Test Cases

### TC‑SESS‑01‑SECURE‑FLAG  
**Objective** – Ensure session cookies are transmitted only over TLS (i.e., `Secure` flag set).  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Perform a normal login via the browser or curl to `http://host.docker.internal:5100/` with valid AD credentials. | Successful authentication, HTTP 200 and a Set‑Cookie header for the session cookie. |
| 2 | Inspect the Set‑Cookie header(s). | No `Secure` attribute should be present (because TLS is not configured). |
| 3 | Attempt to force the browser to send the session cookie over an insecure connection (e.g., by creating a local HTTPS proxy that terminates SSL and forwards to HTTP). | The cookie is still transmitted, confirming the absence of the Secure flag. |

**Pass Criteria** – No `Secure` attribute on any session cookie; note that this is expected because TLS is not configured.  
**Tools** – Browser devtools or Burp/ZAP intercept; curl:  

```
curl -v -c cookies.txt http://host.docker.internal:5100/ -d "username=demo&password=demo&force=true"
```

---

### TC‑SESS‑01‑HTTPONLY‑FLAG  
**Objective** – Verify that session and CSRF cookies are `HttpOnly` to prevent JavaScript access.  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the session cookie from a successful login. | Cookie header includes `HttpOnly`. |
| 2 | In the browser console, attempt to read the cookie via `document.cookie` or via JavaScript that parses the cookie string. | The session cookie is not exposed; only non‑HttpOnly cookies would appear. |
| 3 | Verify the CSRF token cookie (`X_CSRF-TOKEN-Qardia.Authentication`) in the same way. | It should also contain `HttpOnly`. |

**Pass Criteria** – Both cookies include `HttpOnly` attribute and are invisible to client‑side scripts.  
**Tools** – Browser console, devtools; curl with `-c` to capture.  

---

### TC‑SESS‑01‑NONPERSISTENT  
**Objective** – Ensure session cookies are transient (no `Expires`/`Max-Age`).  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the Set‑Cookie header for the session cookie. | No `Expires=` or `Max-Age=` attribute should be present. |
| 2 | Close and reopen the browser, then try to access a protected page (e.g., `/admin`) without re‑logging in. | Access denied / redirect to login page. |

**Pass Criteria** – Session cookie is session‑only; user must log in again after browser restart.  
**Tools** – Browser devtools or Burp/ZAP; curl:  

```
curl -b cookies.txt http://host.docker.internal:5100/admin
```

---

### TC‑SESS‑01‑CSRF‑COOKIE  
**Objective** – Verify that the CSRF token cookie is `HttpOnly` and `SameSite=Strict`.  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the Set‑Cookie header for `X_CSRF-TOKEN-Qardia.Authentication`. | Should contain `HttpOnly` and `SameSite=Strict`. |
| 2 | Attempt a cross‑site POST from another domain using the captured CSRF cookie. | The request should be rejected or fail due to missing/invalid token. |

**Pass Criteria** – Cookie attributes are as above; server rejects forged requests without correct token.  
**Tools** – Browser devtools, Burp/ZAP; cURL:  

```
curl -b "X_CSRF-TOKEN-Qardia.Authentication=..." \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=a&password=b" \
     http://host.docker.internal:5100/
```

---

### TC‑SESS‑01‑RANDOMNESS  
**Objective** – Confirm that the session ID is sufficiently random (≥ 128 bits, no predictable pattern).  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box with tooling.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture **N ≥ 200** session cookies by performing consecutive logins from the same machine/AD account. | Session IDs vary randomly; no obvious sequential pattern. |
| 2 | Feed the captured values into **Burp Suite Sequencer** (or OWASP ZAP Sequencer) to calculate entropy. | Entropy ≈ > 6 bits per byte (≈ ≥ 128 bits total). |
| 3 | Optionally, attempt a brute‑force or pattern analysis using `hashcat`‑style scripts to see if a single input can reproduce another session ID. | No reproducible mapping found. |

**Pass Criteria** – Entropy > 6 bits/byte and no deterministic patterns.  
**Tools** – Burp Suite Sequencer, OWASP ZAP Sequencer, Python script for entropy calculation.  

---

### TC‑SESS‑01‑FORGED‑COOKIE  
**Objective** – Verify that a client cannot hijack a session by forging or modifying the cookie value.  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | After logging in, copy the session cookie value (`sessionid=...`). | Value captured. |
| 2 | Modify a single character of the cookie (e.g., flip one hex digit). | Server rejects the request or treats it as unauthenticated. |
| 3 | Create an entirely new random string that mimics the length/format of the session ID and send it in a request to a protected endpoint (`/admin`). | Access denied / redirect to login. |

**Pass Criteria** – Any alteration of the cookie invalidates the session; server does not accept forged values.  
**Tools** – Burp Suite Repeater, curl:  

```
curl -b "sessionid=modifiedvalue" http://host.docker.internal:5100/admin
```

---

### TC‑SESS‑01‑LOGIN‑FORM  
**Objective** – Ensure the login form includes a mandatory anti‑CSRF hidden field (`__RequestVerificationToken`) and that it is validated.  
**Target Components** – Authentication Service (port 5100).  
**Test Type** – Black‑Box.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the login page source. | A hidden input named `__RequestVerificationToken` is present and required. |
| 2 | Submit a POST request to `/` without this field (or with an empty value). | Server returns HTTP 400 or rejects authentication. |
| 3 | Attempt to reuse the same CSRF token from a previous session for a new login attempt. | Server rejects due to token mismatch. |

**Pass Criteria** – Login requires a valid anti‑CSRF token; missing/invalid tokens lead to failure.  
**Tools** – Browser devtools, curl:  

```
curl -v -d "username=demo&password=demo" http://host.docker.internal:5100/
```

---

### Summary

All seven test cases collectively satisfy the objectives of **WSTG‑SESS‑01** for the Project Phoenix application. They are scoped strictly to the authentication service (port 5100) and the session handling that it implements, in line with the provided architecture and traffic evidence. Each case includes concrete request examples, clear pass/fail criteria, and references to OWASP tools (Burp Sequencer, ZAP) or standard utilities (curl).