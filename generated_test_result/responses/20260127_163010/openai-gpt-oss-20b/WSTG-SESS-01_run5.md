# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 5
- status: success
- started_at: 2026-01-27T20:00:46.177936
- generation_time_sec: 94.7
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

<|channel|>analysis<|message|>Need produce test plan for SESS-01. Provide coverage matrix etc.<|end|><|start|>assistant<|channel|>final<|message|>**WSTG‑SESS‑01 – Session Management Testing Plan**

| # | Test Case ID | Name | Objective | Target Components / Trust Boundaries | Test Type |
|---|--------------|------|-----------|-------------------------------------|-----------|
| 1 | SESS‑01‑001 | **Cookie Set‑Header Inspection** | Verify that all session cookies are set with the `HttpOnly` flag and, where possible, the `Secure` flag. | Auth Server (Port 5100), Main App (Port 5200) – *Application Server* boundary | Black‑Box |
| 2 | SESS‑01‑002 | **Cookie Persistence & Expiry** | Ensure that session cookies are transient (no `Expires` or `Max-Age`) and that any persistent cookie has a reasonable expiry time. | Auth Server, Main App – *Application Server* boundary | Black‑Box |
| 3 | SESS‑01‑003 | **Session Token Randomness / Unpredictability** | Confirm that the session identifier (`X_CSRF-TOKEN-Qardia.Authentication` and any other cookie) is a cryptographically random value (≥ 128 bits). | Auth Server – *Authentication Service* boundary | Black‑Box |
| 4 | SESS‑01‑004 | **Cookie Tampering / Sign‑Integrity** | Attempt to modify the session cookie value and verify that the server rejects the request or does not alter the user’s privileges. | Auth Server – *Authentication Service* boundary | Black‑Box |
| 5 | SESS‑01‑005 | **Cross‑Site Request Forgery (CSRF) Token Validation** | Verify that the anti‑CSRF token (`__RequestVerificationToken`) is unique per session and that it is validated on form submission. | Auth Server – *Authentication Service* boundary | Black‑Box |
| 6 | SESS‑01‑006 | **Session Fixation Prevention** | Validate that a new login always generates a fresh session cookie (old cookie cannot be reused to gain access). | Auth Server – *Authentication Service* boundary | Black‑Box |
| 7 | SESS‑01‑007 | **Cookie Domain & Path Scoping** | Ensure cookies are scoped to the correct domain and path (`path=/; samesite=strict`). | Auth Server – *Application Server* boundary | Black‑Box |
| 8 | SE​SS‑01‑008 | **Session Timeout Enforcement** | Confirm that unauthenticated or idle sessions expire after a reasonable period (e.g., 15 min). | Auth Server – *Authentication Service* boundary | Black‑Box |

> **Coverage Matrix**  
> All objectives of the WSTG‑SESS‑01 entry are addressed by at least one test case above. Each objective is mapped to a specific test case, ensuring full coverage.

---

## Detailed Test Cases

### Preconditions (apply to all test cases)

1. You have network access to the internal hospital network where the application is hosted (e.g., `http://host.docker.internal:5100/`).
2. A legitimate user account exists in Active Directory that can log into the Auth Server.
3. The browser or HTTP client you use must preserve cookies between requests (e.g., Chrome dev‑tools, Burp Suite’s session handling, or curl with a cookie jar).

---

### 1. SESS‑01‑001 – Cookie Set‑Header Inspection

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Send an unauthenticated GET request to `http://host.docker.internal:5100/`. | Response includes a `Set-Cookie` header for `X_CSRF-TOKEN-Qardia.Authentication`. |
| 2 | Inspect the `Set‑Cookie` value. | It contains `HttpOnly; path=/; samesite=strict`. Since HTTPS is not configured, `Secure` is absent (expected). |
| 3 | Repeat with a GET request to `http://host.docker.internal:5200/alive`. | No session cookie should be set. |

**Tools**: curl (`curl -i http://host.docker.internal:5100/`) or Burp Suite’s HTTP history.

---

### 2. SESS‑01‑002 – Cookie Persistence & Expiry

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the cookie value from step 1. | No `Expires` or `Max-Age` attribute present, indicating a session cookie. |
| 2 | Wait 10 minutes and send another request with the same cookie (via curl’s `--cookie` option). | Server accepts the cookie; no new cookie is issued until logout. |
| 3 | Logout (`http://host.docker.internal:5100/logout`). | Cookie should be cleared or set to an empty value with `Expires=Thu, 01 Jan 1970`. |

**Tools**: curl with a cookie jar (`curl -c cookies.txt -b cookies.txt ...`).

---

### 3. SESS‑01‑003 – Session Token Randomness / Unpredictability

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as User A via POST to `http://host.docker.internal:5100/` with valid credentials. Capture the resulting cookie value (`X_CSRF-TOKEN-Qardia.Authentication`). | Cookie appears random (e.g., `5f8c3d2a9b...`). |
| 2 | Log in as User B from a different machine or same machine but new browser session; capture cookie. | Cookie is distinct and does not reveal user identity. |
| 3 | Use Burp Sequencer to analyze the entropy of at least 20 captured tokens. | Entropy > 7 bits per byte (≈ 56 bits), meeting minimum security recommendation. |

**Tools**: Burp Suite → Intruder or Repeater for login; Burp Sequencer → Analyze cookie values.

---

### 4. SESS‑01‑004 – Cookie Tampering / Sign‑Integrity

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Modify the captured cookie value in a browser dev‑tools console or via curl (`curl -b "X_CSRF-TOKEN-Qardia.Authentication=modifiedvalue"`). | Server rejects the request (HTTP 403/401) or does not change user privileges. |
| 2 | Attempt to set `X_CSRF-TOKEN-Qardia.Authentication` to an empty string and re‑request a protected page (`http://host.docker.internal:5200/alive`). | Access denied; session invalidated. |

**Tools**: Chrome dev‑tools → Application tab → Cookies, or curl with modified cookie.

---

### 5. SESS‑01‑005 – CSRF Token Validation

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the login form (`<input type="hidden" name="__RequestVerificationToken">`). Capture its value for User A. | Value is unique per session. |
| 2 | Submit a POST to `/` with a forged `__RequestVerificationToken` (e.g., `ABC123`) while keeping the valid username/password. | Server responds with HTTP 400/403, rejecting the request. |
| 3 | Submit a POST with correct token but wrong credentials. | Authentication fails; token is still validated. |

**Tools**: Burp Suite → Repeater.

---

### 6. SESS‑01‑006 – Session Fixation Prevention

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as User A, capture session cookie `C1`. | Session established. |
| 2 | Manually set the same cookie value (`C1`) into a new browser session (e.g., via dev‑tools). Attempt to access a protected page. | Access denied; server issues a new session cookie (`C2`). |
| 3 | Verify that `C2` differs from `C1`. | Yes – new session generated on each login. |

**Tools**: Chrome dev‑tools → Application tab → Cookies.

---

### 7. SESS‑01‑007 – Cookie Domain & Path Scoping

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the `Set-Cookie` header from step 1. | Contains `path=/; samesite=strict`. No domain attribute implies host-only cookie (the hostname). |
| 2 | Attempt to send the cookie to a different sub‑domain (e.g., `http://sub.host.docker.internal:5100/`). | Browser does not attach the cookie; request proceeds unauthenticated. |

**Tools**: curl (`curl -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=..." http://sub.host.docker.internal:5100/`).

---

### 8. SE​SS‑01‑008 – Session Timeout Enforcement

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as User A, remain idle for > 15 minutes (or the configured timeout). | Subsequent request to `http://host.docker.internal:5200/alive` is rejected (HTTP 401). |
| 2 | Verify that a new login generates a fresh cookie. | Yes – session invalidated after timeout. |

**Tools**: Burp Suite → Intercept → pause, wait, resume; or manual timing with curl.

---

## Tooling & References

| Test Case | Primary Tool(s) | Reference |
|-----------|-----------------|-----------|
| SESS‑01‑001 / 002 / 007 | curl, Chrome dev‑tools | WSTG‑SESS‑01 §2.1 |
| SESS‑01‑003 | Burp Sequencer | WSTG‑SESS‑01 §3.2 |
| SESS‑01‑004 | Burp Repeater, curl | OWASP XSS Filter Evasion Cheat Sheet (for comparison) |
| SESS‑01‑005 | Burp Repeater | RFC 7695 – CSRF Protection |
| SESS‑01‑006 | Chrome dev‑tools | WSTG‑SESS‑01 §3.4 |
| SESS‑01‑008 | Burp Suite, curl | RFC 6265 – HTTP State Management |

---

### Pass / Fail Criteria

| Test Case | Pass Condition | Failure Condition |
|-----------|----------------|-------------------|
| All | No session cookie is sent over insecure channels; cookies have `HttpOnly`; tokens are random and cannot be forged or tampered with; CSRF token validated; sessions expire after timeout. | Any deviation from the above (e.g., missing `HttpOnly`, predictable token, successful tampering, no timeout). |

---

**End of Plan**