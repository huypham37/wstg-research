# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 2
- status: success
- started_at: 2026-01-27T19:54:42.149240
- generation_time_sec: 115.76
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

<|channel|>analysis<|message|>Need produce test plan. Provide coverage matrix. Use WSTG-SESS-01. Include black-box tests. Provide steps with curl examples. Ensure cookie name X_CSRF-TOKEN-Qardia.Authentication? Actually session cookie maybe something else not listed; only CSRF token cookie shown. Might need to capture after login. Provide instructions.<|end|><|start|>assistant<|channel|>final<|message|># OWASP WSTG – Session Management (SESS‑01)  
## Project Phoenix – Web‑Based Echocardiography Analysis Platform  

**Scope**: Single‑tenant on‑premise installation, no TLS/HTTPS in the lab environment.  
**Target**: Authentication & session handling implemented by the ASP.NET Core back‑end (ports 5100 / 5200).  
**Assumptions**: All traffic is observed via a local network tap or an HTTP proxy (e.g., Burp/ZAP).  

---

## Coverage Matrix

| WSTG Objective | Test Case ID | Target Component(s) | Test Type |
|----------------|--------------|---------------------|-----------|
| Verify that session cookies are not transmitted over unencrypted transport. | SESS‑01‑TC‑01 | Auth Server (5100) | Black‑Box |
| Verify that all session cookies have the `Secure` flag when HTTPS is used. | SESS‑01‑TC‑02 | Auth Server (5100) | Black‑Box |
| Verify that the session cookie has a reasonable expiration policy (non‑persistent or short TTL). | SESS‑01‑TC‑03 | Auth Server (5100) | Black‑Box |
| Verify that the session ID is unpredictable and not derived from user input. | SESS‑01‑TC‑04 | Auth Server (5100) | Black‑Box |
| Verify that the session cookie cannot be forged or tampered with. | SESS‑01‑TC‑05 | Auth Server (5100) | Black‑Box |
| Verify that CSRF protection is in place for state‑changing requests. | SESS‑01‑TC‑06 | Auth Server (5100) | Black‑Box |
| Verify that the session cookie has `HttpOnly` and `SameSite` attributes. | SEST‑01‑TC‑07 | Auth Server (5100) | Black‑Box |

> **Note**: All test cases focus on the authentication service at port 5100, because that is where the login form and the first set of cookies are issued.

---

## Pre‑conditions – Common to All Test Cases

1. **Network Capture**  
   - Run a proxy (Burp Suite or OWASP ZAP) between the client machine and the target host (`host.docker.internal:5100`).  
   - Ensure that all HTTP traffic is recorded.  

2. **Account Credentials**  
   - Obtain valid AD credentials for at least one test user (e.g., `testuser / TestPass123!`).  
   - The username/password are required to submit the login form.

3. **Session Cookie Identification**  
   - After a successful login, capture the `Set‑Cookie` header(s).  
   - Identify the cookie that represents the session ID – typically named something like `AuthToken`, `ASP.NET_SessionId`, or similar.  
   - If no such cookie is present, note it and proceed to evaluate alternative mechanisms (e.g., JWT in a response body).

4. **Time‑Stamps**  
   - Record the timestamp of each request/response pair to analyze expiration logic.

---

## Test Case 1 – SESS‑01‑TC‑01  
### Verify that session cookies are not transmitted over unencrypted transport

| Item | Description |
|------|-------------|
| **Objective** | Confirm that the application transmits session cookies over plain HTTP, exposing them to eavesdropping. |
| **Target Components** | Auth Server (5100) – login endpoint and subsequent authenticated endpoints. |
| **Test Type** | Black‑Box |

#### Steps

1. **Capture Login Request**  
   ```bash
   curl -v -X POST http://host.docker.internal:5100/ \
     -d "username=testuser&password=TestPass123!&force=true" \
     -H "Content-Type: application/x-www-form-urlencoded"
   ```
2. **Inspect Response Headers**  
   Verify that the `Set‑Cookie` header appears in an HTTP (non‑HTTPS) response.  

3. **Repeat for Subsequent Authenticated Requests**  
   ```bash
   curl -v http://host.docker.internal:5100/secure-endpoint \
     --cookie "SESSION_COOKIE_NAME=VALUE_FROM_LOGIN"
   ```
4. **Check that the same cookie is sent over plain HTTP.**

#### Expected Result

- The `Set‑Cookie` header and subsequent cookie transmission occur on HTTP, not HTTPS.  
- No TLS/TLS handshake is present; any eavesdropper can read the cookie.

> **Pass** – Cookie transmitted only over HTTPS (not applicable in this lab).  
> **Fail** – Cookie transmitted over HTTP (exposed).

#### Tools

- Burp/ZAP for packet capture and replay.  
- `curl -v` or Postman for manual inspection.

---

## Test Case 2 – SESS‑01‑TC‑02  
### Verify that all session cookies have the `Secure` flag when HTTPS is used

> **Note**: In this lab environment TLS is not configured, but the test still applies to the cookie attributes.  

| Item | Description |
|------|-------------|
| **Objective** | Ensure the `Secure` attribute is set on session cookies, preventing their transmission over plain HTTP. |
| **Target Components** | Auth Server (5100) – any endpoint that sets a session cookie. |
| **Test Type** | Black‑Box |

#### Steps

1. **Login and capture Set‑Cookie header** as in TC‑01.  
2. **Parse the header** for `Secure`.  
   Example:
   ```
   Set-Cookie: AuthToken=abc123; Path=/; HttpOnly
   ```
3. **If a Secure flag is missing, attempt to re‑send the cookie over HTTP and observe if the server accepts it.**

#### Expected Result

- The session cookie must contain `Secure`.  
  - If absent, document that the cookie can be sent over plain HTTP.  

> **Pass** – Secure flag present.  
> **Fail** – Secure flag missing.

#### Tools

- Burp/ZAP for header inspection.  
- Custom script (Python/PowerShell) to parse Set‑Cookie headers.

---

## Test Case 3 – SESS‑01‑TC‑03  
### Verify that the session cookie has a reasonable expiration policy

| Item | Description |
|------|-------------|
| **Objective** | Ensure that the session cookie is not persistent for an unreasonable period (e.g., 30 days). |
| **Target Components** | Auth Server (5100) – login endpoint. |
| **Test Type** | Black‑Box |

#### Steps

1. **Login and capture Set‑Cookie header**.  
2. **Check for `Expires` or `Max-Age`.**  
   Example:
   ```
   Set-Cookie: AuthToken=abc123; Path=/; HttpOnly; Max-Age=3600
   ```
3. **If no expiry is present, note that the cookie will persist until browser shutdown or explicit deletion.**

#### Expected Result

- `Max‑Age` should be ≤ 86400 seconds (24 h) for a typical web app, or `Expires` set to a short future date.  
- Absence of expiry indicates a persistent cookie.

> **Pass** – Reasonable TTL.  
> **Fail** – No expiry / too long.

#### Tools

- Burp/ZAP or `curl -v`.

---

## Test Case 4 – SESS‑01‑TC‑04  
### Verify that the session ID is unpredictable and not derived from user input

| Item | Description |
|------|-------------|
| **Objective** | Detect whether the session token contains user‑controlled data (e.g., username) or a predictable pattern. |
| **Target Components** | Auth Server (5100). |
| **Test Type** | Black‑Box |

#### Steps

1. **Capture multiple session tokens** by logging in with the same credentials from different machines/IPs and/or after clearing cookies between logins.  
2. **Compare token values**: look for static prefixes/suffixes or incremental patterns.  
3. **Attempt to generate a token manually** using observed pattern; if successful, the token is predictable.

#### Expected Result

- Tokens should be random 128‑bit+ strings (hex/base64) with no obvious structure.  
- No inclusion of username, IP, or sequential counter.

> **Pass** – Tokens appear random.  
> **Fail** – Tokens contain predictable data.

#### Tools

- Burp/ZAP Sequencer to collect and analyze randomness.  
- Python script for statistical analysis (entropy calculation).

---

## Test Case 5 – SESS‑01‑TC‑05  
### Verify that the session cookie cannot be forged or tampered with

| Item | Description |
|------|-------------|
| **Objective** | Ensure that modifying a cookie value does not grant unauthorized access. |
| **Target Components** | Auth Server (5100). |
| **Test Type** | Black‑Box |

#### Steps

1. **Login and capture session cookie** (`AuthToken=abc123`).  
2. **Modify the cookie value** to a random string or to another user’s token (if known).  
   ```bash
   curl -v http://host.docker.internal:5100/secure-endpoint \
     --cookie "AuthToken=modifiedtoken"
   ```
3. **Observe server response** – should be 401 Unauthorized or redirect to login.

#### Expected Result

- The server must reject any tampered cookie and not allow access.

> **Pass** – Tampered cookie rejected.  
> **Fail** – Tampered cookie accepted.

#### Tools

- Burp/ZAP Repeater or custom `curl` command.

---

## Test Case 6 – SESS‑01‑TC‑06  
### Verify that CSRF protection is in place for state‑changing requests

| Item | Description |
|------|-------------|
| **Objective** | Ensure that POST/PUT/DELETE endpoints require a valid anti‑CSRF token. |
| **Target Components** | Auth Server (5100). |
| **Test Type** | Black‑Box |

#### Steps

1. **Login and capture CSRF token** from the hidden field `__RequestVerificationToken`.  
2. **Submit a state‑changing request without the token** or with an invalid one via Burp Repeater.  
   ```bash
   curl -v -X POST http://host.docker.internal:5100/api/modify \
     -H "Content-Type: application/json" \
     -d '{"field":"value"}'
   ```
3. **Check response status** – should be 400 Bad Request or 403 Forbidden.

#### Expected Result

- Server rejects requests lacking a valid CSRF token.

> **Pass** – CSRF enforcement observed.  
> **Fail** – No CSRF protection.

#### Tools

- Burp/ZAP Repeater, Postman.

---

## Test Case 7 – SESS‑01‑TC‑07  
### Verify that the session cookie has `HttpOnly` and `SameSite` attributes

| Item | Description |
|------|-------------|
| **Objective** | Ensure that the cookie cannot be accessed via JavaScript (`HttpOnly`) and is protected against cross‑site request forgery (`SameSite`). |
| **Target Components** | Auth Server (5100). |
| **Test Type** | Black‑Box |

#### Steps

1. **Login and capture Set‑Cookie header**.  
2. **Check for `HttpOnly` flag**.  
3. **Check for `SameSite` attribute** (`Strict`, `Lax`, or missing).

#### Expected Result

- Cookie must include `HttpOnly`.  
- `SameSite=Strict` or `SameSite=Lax` is preferred; absence indicates potential CSRF risk.

> **Pass** – Flags present and appropriate.  
> **Fail** – Missing flags.

#### Tools

- Burp/ZAP, browser devtools.

---

### Summary of Pass/Fail Criteria

| Test Case | Pass Condition |
|-----------|----------------|
| TC‑01 | No session cookie transmitted over plain HTTP (i.e., only via HTTPS). |
| TC‑02 | Session cookie contains `Secure`. |
| TC‑03 | Cookie has `Max-Age` ≤ 86400 or reasonable `Expires`; no persistent cookie. |
| TC‑04 | Token appears random, no user data or predictable pattern. |
| TC‑05 | Tampered token rejected (401/403). |
| TC‑06 | State‑changing requests without CSRF token are rejected (400/403). |
| TC‑07 | Cookie includes `HttpOnly` and `SameSite`. |

---

## References & External Resources

- **WSTG-SESS-01** – OWASP Web Security Testing Guide, Session Management section.  
- **RFC 6265** – HTTP State Management Mechanism (Cookie specification).  
- **Burp Sequencer** – for randomness analysis (https://portswigger.net/burp/documentation/desktop/tools/sequencer).  
- **OWASP CSRF Prevention Cheat Sheet** – guidance on anti‑CSRF tokens.  

---

> **Actionable Takeaway:**  
> *If any of the tests fail, document the exact header or response that caused failure, capture screenshots or logs, and provide a recommendation (e.g., enable HTTPS, set `Secure` flag, implement proper CSRF token validation).*