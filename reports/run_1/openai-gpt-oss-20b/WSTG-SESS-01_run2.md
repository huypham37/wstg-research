# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 2
- status: success
- started_at: 2026-01-21T14:43:28.102512
- generation_time_sec: 21.42
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

<|channel|>analysis<|message|>Need produce matrix. Provide preconditions. Include at least one request example.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑Conditions (applicable to every test case)**  

| Item | Description |
|------|-------------|
| 1. Network connectivity | You must be able to reach the host on ports **5100** and **5200** from a machine that can capture HTTP traffic (e.g., via a local proxy or Wireshark). |
| 2. User credentials | A valid AD account that is known to exist in the target environment. If not available, use any placeholder user; the goal is to observe cookie handling rather than successful authentication. |
| 3. Capture tool | Burp Suite / OWASP ZAP (with session‑management/Sequencer plugin) or Wireshark for low‑level inspection. |
| 4. Browser session | A browser that allows you to view response headers and inspect cookies (`chrome://net-internals/#cookies`, `about:debugging`). |
| 5. Documentation | The **Application‑at‑test** document above, particularly the “Cookie Configuration” table. |

---

## TEST COVERAGE MATRIX

| Test ID | Objective | Target Component(s) | Trust Boundary |
|---------|-----------|---------------------|---------------|
| **T1** | Verify that all session cookies are transmitted over secure channels only (i.e., `Secure` flag). | Auth Server (5100), Main App (5200) | Auth Server / Main App |
| **T2** | Confirm that the session cookie is not persistent (no `Expires`/`Max-Age`). | Auth Server (5100) | Auth Server |
| **T3** | Validate that the session cookie has a sufficient length and entropy. | Auth Server (5100) | Auth Server |
| **T4** | Test whether the session cookie can be tampered with to elevate privileges or impersonate another user. | Auth Server (5100) | Auth Server |
| **T5** | Check that the anti‑CSRF token (`__RequestVerificationToken`) is properly bound to the session and not predictable. | Auth Server (5100) | Auth Server |
| **T6** | Verify that session termination invalidates the cookie immediately. | Auth Server (5100) | Auth Server |

---

## TEST CASES

### Test T1 – Secure Flag Presence
- **Objective**: Ensure all cookies set by the application carry the `Secure` attribute so they are only sent over HTTPS.
- **Target Components**: Auth Server (`/`, `/login`) and Main App (`/alive`).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Initiate a GET request to `http://localhost:5100/`. Capture the response headers. |
| 2 | Inspect the `Set-Cookie` header for `X_CSRF-TOKEN-Qardia.Authentication`. |
| 3 | Verify that the `Secure` flag is **absent** (since TLS is not configured). |

> **Expected Result**: The cookie *does not* contain the `Secure` attribute.  
> **Pass/Fail**: If missing → **Fail**; if present → **Pass**.

| Example Request | Tools |
|-----------------|-------|
| `curl -v http://localhost:5100/` | curl (output shows `Set-Cookie: X_CSRF-TOKEN-Qardia.Authentication=...; Path=/; HttpOnly`) |

---

### Test T2 – Non‑Persistent Cookie
- **Objective**: Confirm that the session cookie is not stored persistently on disk.
- **Target Components**: Auth Server (`/login`).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Log in using a valid AD credential. |
| 2 | Capture the `Set-Cookie` header for `X_CSRF-TOKEN-Qardia.Authentication`. |
| 3 | Verify that neither `Expires` nor `Max-Age` attributes are present. |

> **Expected Result**: The cookie is session‑only (no expiration).  
> **Pass/Fail**: If missing → **Fail**; if present → **Pass**.

| Example Request | Tools |
|-----------------|-------|
| `curl -c cookies.txt -d "username=demo&password=demo&force=true" -X POST http://localhost:5100/` | curl (check `-v` output for `Set-Cookie`) |

---

### Test T3 – Length & Entropy of Session Cookie
- **Objective**: Validate that the session cookie has at least 32 hex characters and passes a basic randomness test.
- **Target Components**: Auth Server (`/login`).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Capture several `X_CSRF-TOKEN-Qardia.Authentication` values from multiple login sessions (different users, same user). |
| 2 | Record the length of each cookie value. |
| 3 | Feed the collected values into **Burp Sequencer** or **YSEHC JHijack** to compute entropy. |

> **Expected Result**: Length ≥ 32 characters; entropy > 80 bits (or at least “high” per Burp).  
> **Pass/Fail**: If length <32 → **Fail**; if entropy low → **Fail**.

| Example Request | Tools |
|-----------------|-------|
| `curl -c cookies.txt -d "username=demo&password=demo" -X POST http://localhost:5100/` | curl + Burp Sequencer |

---

### Test T4 – Cookie Tampering & Privilege Escalation
- **Objective**: Determine if modifying the session cookie can alter authentication state or privilege level.
- **Target Components**: Auth Server (`/login`, `/admin`).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Log in as a normal user; capture `X_CSRF-TOKEN-Qardia.Authentication`. |
| 2 | Modify the cookie value (e.g., flip a bit or replace with another session token from an admin login). |
| 3 | Re‑send the request to `/admin` with the tampered cookie. |
| 4 | Observe response status code and page content. |

> **Expected Result**: Tampered cookie should be rejected; user remains unauthenticated.  
> **Pass/Fail**: If access granted → **Fail**.

| Example Request | Tools |
|-----------------|-------|
| `curl -b "X_CSRF-TOKEN-Qardia.Authentication=tamperedvalue" http://localhost:5100/admin` | curl |

---

### Test T5 – Anti‑CSRF Token Binding
- **Objective**: Verify that the CSRF token (`__RequestVerificationToken`) is bound to the session and not predictable.
- **Target Components**: Auth Server (`/login` form).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Inspect the login page source; locate `__RequestVerificationToken`. |
| 2 | Record its value across multiple sessions (different users). |
| 3 | Attempt to reuse a token from one session in another. |

> **Expected Result**: Reusing the token should fail authentication or result in a 400 Bad Request.  
> **Pass/Fail**: If reused token is accepted → **Fail**.

| Example Request | Tools |
|-----------------|-------|
| `curl -d "__RequestVerificationToken=tokenvalue&username=demo&password=demo" -X POST http://localhost:5100/` | curl |

---

### Test T6 – Session Termination
- **Objective**: Confirm that the `/logout` endpoint invalidates the session cookie immediately.
- **Target Components**: Auth Server (`/logout`).
- **Test Type**: Black‑Box

| Step | Action |
|------|--------|
| 1 | Log in; capture `X_CSRF-TOKEN-Qardia.Authentication`. |
| 2 | Call `/logout` with the cookie. |
| 3 | Attempt to access a protected resource (e.g., `/admin`) using the same cookie. |

> **Expected Result**: Access denied; cookie considered invalid.  
> **Pass/Fail**: If access still granted → **Fail**.

| Example Request | Tools |
|-----------------|-------|
| `curl -b "X_CSRF-TOKEN-Qardia.Authentication=oldtoken" http://localhost:5100/logout` followed by `curl -b "X_CSRF-TOKEN-Qardia.Authentication=oldtoken" http://localhost:5100/admin` | curl |

---

## SUMMARY

All six test cases cover the **Session Management** objectives outlined in WSTG‑SESS‑01, are strictly bounded to the documented application components, and provide concrete actionable steps with pass/fail criteria. The matrix ensures that each objective receives at least one dedicated test case.