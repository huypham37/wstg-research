# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 5
- status: success
- started_at: 2026-01-21T14:45:01.808248
- generation_time_sec: 29.97
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (apply to every test case)**  
1. The target is the *Project Phoenix* web application running on ports 5100/5200 as described in the reconnaissance report.  
2. A browser or a proxy (e.g., Burp/ZAP) must be configured to capture traffic to/from `localhost:5100` and `localhost:5200`.  
3. The user must have valid AD credentials that allow login via the `/Login` form.  
4. All traffic is over HTTP only – TLS is not available in the current deployment.  

---

## 1. Session‑Management – Black‑Box Test Cases (WSTG‑SESS‑01)

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|-----------|-------------------|-----------|-------|-----------------|-------|
| **BC-01** | Verify presence of the `X_CSRF-TOKEN-Qardia.Authentication` cookie after login | Ensure a session‑cookie is set and has correct attributes | Auth Server (port 5100) | Black‑Box | 1. Open browser → navigate to `http://localhost:5100/`. <br>2. Submit valid credentials via the `<form name="authForm">`. <br>3. Capture response headers with proxy. | The Set‑Cookie header must contain `X_CSRF-TOKEN-Qardia.Authentication` with `Path=/; SameSite=Strict; HttpOnly`. No `Secure` flag should be present (because HTTPS is not used). | Burp/ZAP, curl (`-i`) |
| **BC-02** | Validate that the session cookie is required for protected resources | Confirm that unauthenticated requests are rejected | Main App (port 5200) | Black‑Box | 1. Capture a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie from BC‑01. <br>2. Use curl to request `/alive` on port 5200 with the cookie: `curl -i http://localhost:5200/alive -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=…"` <br>3. Remove the cookie and repeat step 2. | With cookie → HTTP 200 OK. Without cookie → HTTP 401 Unauthorized (or redirect to `/login`). | curl, Burp |
| **BC-03** | Check cookie persistence and expiration policy | Ensure no long‑lived persistent session cookies are issued | Auth Server | Black‑Box | 1. Inspect Set‑Cookie header from BC‑01 for `Expires=` or `Max-Age=` attributes. <br>2. Verify that only `HttpOnly` is set (no `Secure`). | Cookie must be a *session cookie* (no Expires/Max‑Age). | Burp, Chrome DevTools |
| **BC-04** | Test tampering resistance of the session cookie | Verify that modifying the cookie value results in authentication failure | Auth Server & Main App | Black‑Box | 1. Capture a valid cookie from BC‑01. <br>2. Alter its value (e.g., change one character). <br>3. Use curl to access `/alive` with the tampered cookie. | The server must reject the request (HTTP 401 or redirect). | Burp, curl |
| **BC-05** | Assess predictability of session cookie values | Determine if the cookie contains user‑identifiable data or is randomly generated | Auth Server | Black‑Box | 1. Log multiple login sessions with same credentials from same machine. <br>2. Record all `X_CSRF-TOKEN-Qardia.Authentication` values. <br>3. Analyze for patterns (e.g., sequential, time‑based). | The cookie should appear random; no obvious correlation to username or IP. | Burp/ZAP, python scripts |
| **BC-06** | Confirm that session cookies are not sent over unencrypted channels when Secure flag is missing | Ensure potential eavesdropping risk is documented | All traffic | Black‑Box | 1. Capture network trace (e.g., Wireshark) of login request/response. <br>2. Verify that the Set‑Cookie header is transmitted in cleartext. | Since `Secure` flag is absent, cookie is sent over HTTP; this is a risk but expected given no TLS. | Wireshark |
| **BC-07** | Test CSRF protection via anti‑CSRF token | Validate that requests without valid `__RequestVerificationToken` are rejected | Auth Server | Black‑Box | 1. Capture login POST request with token from BC‑01. <br>2. Resend the same request but remove or alter `__RequestVerificationToken`. <br>3. Observe response. | The server should return HTTP 400 Bad Request (or similar CSRF error). | Burp, curl |
| **BC-08** | Verify that the `SameSite=Strict` attribute prevents cross‑site cookie usage | Ensure no cross‑origin requests can use the session cookie | Auth Server | Black‑Box | 1. From a different origin (e.g., `http://evil.com`) attempt to send an authenticated request via fetch/XHR with the captured cookie. <br>2. Observe response. | The browser should block sending the cookie; server sees no cookie → HTTP 401. | Browser console, Burp |

---

## 2. Session‑Management – Gray‑Box Test Cases (WSTG‑SESS‑01)

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|-----------|-------------------|-----------|-------|-----------------|-------|
| **GC-01** | Inspect server‑side session store implementation | Verify that session identifiers are stored securely and not in plaintext | Auth Server (ASP.NET Core code) | Gray‑Box | 1. Review the ASP.NET Core session middleware configuration (e.g., `services.AddSession(...)`). <br>2. Check if the session ID is persisted in a secure format (e.g., encrypted). | Session IDs should be stored as opaque tokens; no plaintext user data. | Source code review |
| **GC-02** | Evaluate session timeout configuration | Ensure that sessions expire after reasonable period of inactivity | Auth Server & Main App | Gray‑Box | 1. Locate `options.IdleTimeout` in ASP.NET Core session config. <br>2. Verify value (e.g., 20 min). | Timeout should be less than or equal to recommended values for medical applications. | Source code review |
| **GC-03** | Test anti‑session fixation measures | Confirm that a new session ID is issued upon successful authentication | Auth Server | Gray‑Box | 1. Capture a cookie before login (e.g., by visiting `/welcome` which redirects). <br>2. Log in and capture the post‑login cookie. <br>3. Compare pre‑ and post‑login values. | The session ID must change after authentication. | Burp, curl |
| **GC-04** | Verify that `HttpOnly` flag is set on all session cookies | Ensure client‑side scripts cannot read or modify the session token | Auth Server | Gray‑Box | 1. Inspect Set‑Cookie header from BC‑01 for `HttpOnly`. <br>2. Attempt to read cookie via JavaScript (`document.cookie`). | Cookie must not be accessible via JS; attempt should return empty string. | Browser console |
| **GC-05** | Confirm that session cookies are invalidated on logout | Ensure that the `/logout` endpoint properly clears the session token | Auth Server | Gray‑Box | 1. Log in and capture cookie. <br>2. POST to `/logout`. <br>3. Attempt access to `/alive` with same cookie. | Access should be denied; server may issue `Set-Cookie: ...; Expires=Thu, 01 Jan 1970 …`. | Burp, curl |
| **GC-06** | Validate that session cookies are not sent in cross‑domain requests (SameSite) | Confirm that SameSite attribute is enforced by the browser | Auth Server | Gray‑Box | 1. From an iframe on a different domain, attempt to send authenticated request using captured cookie. <br>2. Observe if browser blocks it. | Browser should block sending the cookie; server sees no cookie. | Browser devtools |
| **GC-07** | Test for session fixation via `force` checkbox in login form | Determine whether setting `force=true` forces new session creation | Auth Server | Gray‑Box | 1. Capture pre‑login cookie (if any). <br>2. Submit login with `force=on`. <br>3. Compare session ID to pre‑login value. | If `force` is true, server should issue a fresh session ID. | Burp, curl |
| **GC-08** | Check for accidental exposure of session ID in URLs or form fields | Ensure no leakage via GET parameters or hidden inputs | Auth Server & Main App | Gray‑Box | 1. Inspect all redirects and links after login for `?sessionId=` patterns. <br>2. Verify that session ID is never present. | Session ID must be cookie‑only, not in URL or form data. | Browser devtools |

---

## Coverage Matrix

| Objective | BC-01 | BC-02 | BC-03 | BC-04 | BC-05 | BC-06 | BC-07 | BC-08 | GC-01 | GC-02 | GC-03 | GC-04 | GC-05 | GC-06 | GC-07 | GC-08 |
|-----------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|
| Session‑Cookie Presence | ✓ |   |   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| Cookie Required for Auth |   | ✓ |   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| Session‑Cookie Persistence |   |   | ✓ |   |   |   |   |   |   |   |   |   |   |   |   |   |
| Tamper Resistance |   |   |   | ✓ |   |   |   |   |   |   |   |   |   |   |   |   |
| Randomness / Predictability |   |   |   |   | ✓ |   |   |   |   |   |   |   |   |   |   |   |
| Secure Flag Risk |   |   |   |   |   | ✓ |   |   |   |   |   |   |   |   |   |   |
| CSRF Protection |   |   |   |   |   |   |   | ✓ |   |   |   |   |   |   |   |   |
| SameSite Enforcement |   |   |   |   |   |   |   |   |   |   |   |   |   | ✓ |   |   |
| Server‑Side Session Store |   |   |   |   |   |   |   |   | ✓ |   |   |   |   |   |   |   |
| Timeout Configuration |   |   |   |   |   |   |   |   |   | ✓ |   |   |   |   |   |   |
| Session Fixation Prevention |   |   |   |   |   |   |   |   |   |   | ✓ |   |   |   |   |   |
| HttpOnly Flag |   |   |   |   |   |   |   |   |   |   |   | ✓ |   |   |   |   |
| Logout Invalidation |   |   |   |   |   |   |   |   |   |   |   |   | ✓ |   |   |   |
| SameSite Cross‑Domain |   |   |   |   |   |   |   |   |   |   |   |   |   | ✓ |   |   |
| Force Flag Session Creation |   |   |   |   |   |   |   |   |   |   |   |   |   |   | ✓ |   |
| Session ID Exposure |   |   |   |   |   |   |   | ✓ |   |   |   |   |   |   |   | ✓ |

---

## Actionable Deliverables

1. **Report** – Detailed findings per test case, including captured traffic snippets (curl or proxy screenshots).  
2. **Risk Rating** – For each vulnerability (e.g., missing `Secure` flag), assign OWASP risk level and mitigation recommendation.  
3. **Remediation Checklist** – Specific changes for the ASP.NET Core configuration: enable HTTPS, set `Secure`, enforce stricter session timeout, add anti‑session fixation logic, etc.

---