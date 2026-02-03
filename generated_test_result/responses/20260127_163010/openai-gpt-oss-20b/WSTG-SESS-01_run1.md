# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-27T19:53:03.741572
- generation_time_sec: 84.61
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

<|channel|>analysis<|message|>Need to produce test plan for SESS-01. Provide coverage matrix etc.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑Requisites (common to all test cases)**  
1. A functional HTTP client that can capture and replay traffic (e.g., Burp Suite / OWASP ZAP).  
2. An authenticated session on the **Auth Server** (`http://host.docker.internal:5100/`) – i.e., a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie is present in the browser after a successful login.  
3. The target environment must be reachable from the tester’s network (same LAN or VPN).  

---

## 1. Coverage Matrix

| Objective | Test Case ID | Target Component |
|-----------|--------------|------------------|
| Verify that session cookies are **secure** (HTTPS only) | WSTG‑SESS‑01‑01 | Auth Server (port 5100) |
| Verify that session cookies are **HttpOnly** | WSTG‑SESS‑01‑02 | Auth Server (port 5100) |
| Verify that session cookie is **non‑persistent** (no `Expires`/`Max-Age`) | WSTG‑SESS‑01‑03 | Auth Server (port 5100) |
| Verify that session cookie has a **reasonable expiration** (short lifetime) | WSTG‑SESS‑01‑04 | Auth Server (port 5100) |
| Verify that the session ID is **unpredictable** (high entropy, no obvious patterns) | WSTG‑SESS‑01‑05 | Auth Server (port 5100) |
| Verify that the session cookie cannot be tampered with to elevate privileges | WSTG‑SESS‑01‑06 | Auth Server + Main App (port 5200) |

---

## 2. Test Cases

### Test Case WSTG‑SESS‑01‑01  
**Name:** Session Cookie Secure Flag Verification  
**Objective:** Ensure the session cookie is transmitted only over HTTPS connections.  
**Target Components:** Auth Server (`http://host.docker.internal:5100/`)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Initiate a **plain‑text HTTP** request to the login page (`GET http://host.docker.internal:5100/`). Capture response headers. | Response contains `Set-Cookie: X_CSRF-TOKEN-Qardia.Authentication=...;` without `Secure`. |
| 2 | Attempt to send an authenticated request using the captured cookie over **HTTP** (e.g., `GET http://host.docker.internal:5100/alive`). Observe whether the server accepts the cookie. | If the server rejects or ignores the cookie, test fails – cookie is not protected by `Secure`. |
| 3 | Verify that no HTTPS endpoint exists for the Auth Server (no `https` port). | Confirmed via port scan (`nmap -p 5100`). |

**Pass/Fail Criteria:**  
- **PASS** if the session cookie is *not* marked `Secure` and can be transmitted over HTTP.  
- **FAIL** if the cookie is flagged `Secure` or if no HTTP endpoint exists.

**Tools:** Burp Suite (or ZAP) for capturing traffic, `curl` for manual requests.  

---

### Test Case WSTG‑SESS‑01‑02  
**Name:** Session Cookie HttpOnly Flag Verification  
**Objective:** Verify that the session cookie cannot be accessed via client‑side scripts.  
**Target Components:** Auth Server (`http://host.docker.internal:5100/`)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the `Set-Cookie` header from a successful login. | Header contains `HttpOnly`. |
| 2 | In the browser console, attempt to read the cookie (`document.cookie`). | The session cookie is **not** returned in the output. |

**Pass/Fail Criteria:**  
- **PASS** if `HttpOnly` flag is present and cookie is invisible to JavaScript.  
- **FAIL** otherwise.

**Tools:** Browser DevTools, Burp Suite.  

---

### Test Case WSTG‑SESS‑01‑03  
**Name:** Session Cookie Persistence Check  
**Objective:** Ensure the session cookie does not have a persistent expiry (`Expires`/`Max-Age`).  
**Target Components:** Auth Server (`http://host.docker.internal:5100/`)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture `Set-Cookie` header. | Header contains neither `Expires=` nor `Max‑Age=` attributes. |
| 2 | Close the browser, reopen, and attempt to reuse the cookie via a custom request (`curl --cookie "X_CSRF-TOKEN-Qardia.Authentication=..." http://host.docker.internal:5100/alive`). | Server rejects or creates a new session. |

**Pass/Fail Criteria:**  
- **PASS** if no persistence attributes are set and reused cookie is invalidated after browser close.  
- **FAIL** otherwise.

**Tools:** Burp Suite, `curl`.  

---

### Test Case WSTG‑SESS‑01‑04  
**Name:** Session Cookie Expiration Window Verification  
**Objective:** Confirm that the session lifetime is short (e.g., < 30 min).  
**Target Components:** Auth Server (`http://host.docker.internal:5100/`)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture `Set-Cookie` header after login. Note the timestamp of request. | No explicit expiry, but server may enforce a timeout internally. |
| 2 | Wait **30 min** (or use system clock manipulation via Docker container) and attempt to reuse the same cookie. | Server should reject the session or prompt re‑authentication. |

**Pass/Fail Criteria:**  
- **PASS** if session expires within 30 minutes of inactivity.  
- **FAIL** otherwise.

**Tools:** `curl`, manual time delay, or Docker CLI to adjust container clock.  

---

### Test Case WSTG‑SESS‑01‑05  
**Name:** Session ID Entropy & Unpredictability Assessment  
**Objective:** Verify that the session token is sufficiently random and non‑predictable.  
**Target Components:** Auth Server (`http://host.docker.internal:5100/`)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in **10 distinct users** (different AD accounts) and capture the `X_CSRF-TOKEN-Qardia.Authentication` cookie each time. | Collect a set of ~10 cookie values. |
| 2 | Use Burp Suite’s **Sequencer** or ZAP’s **Entropy Analyzer** to calculate entropy per byte. | Entropy ≥ 4.5 bits/byte (≈ 36 bits total). |
| 3 | Attempt to generate a plausible session ID by brute‑forcing the first few characters (e.g., `AAAAAA...`). | No match after exhaustive search within reasonable time. |

**Pass/Fail Criteria:**  
- **PASS** if entropy > 4.5 bits/byte and no pattern is evident.  
- **FAIL** otherwise.

**Tools:** Burp Suite Sequencer, OWASP ZAP Entropy Analyzer, `openssl rand -hex 16` for comparison.  

---

### Test Case WSTG‑SESS‑01‑06  
**Name:** Session Cookie Tampering & Privilege Escalation Test  
**Objective:** Ensure that tampering with the session cookie does not grant elevated privileges or bypass authentication.  
**Target Components:** Auth Server (port 5100) + Main App (port 5200)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture a valid session cookie for a **standard user**. | `X_CSRF-TOKEN-Qardia.Authentication=...`. |
| 2 | Modify the cookie value in Burp Suite’s Repeater (e.g., change a single character). | Keep all other attributes unchanged (`path=/; samesite=strict; httponly`). |
| 3 | Send the modified cookie to an authenticated endpoint (e.g., `GET http://host.docker.internal:5200/alive`). | Server rejects request or treats it as unauthenticated. |
| 4 | Repeat step 2 with a **different user’s** cookie value and attempt to access an admin page (`/admin`). | Access denied; session is still tied to original user. |

**Pass/Fail Criteria:**  
- **PASS** if any tampered cookie results in authentication failure or no privilege escalation.  
- **FAIL** if the server accepts a malformed cookie or grants higher privileges.

**Tools:** Burp Suite Repeater, `curl` for manual replay.  

---

## 3. Actionable Summary

1. **Capture traffic** with an intercepting proxy; log all `Set-Cookie: X_CSRF-TOKEN-Qardia.Authentication`.  
2. Verify cookie attributes (`Secure`, `HttpOnly`, persistence).  
3. Use **Burp Sequencer** (or ZAP Entropy Analyzer) to compute entropy of the session token.  
4. Attempt simple tampering and observe server responses on both Auth and Main App ports.  
5. Document each pass/fail with screenshots or logs.

These steps directly map to the **Auth Server** trust boundary described in the architecture diagram and satisfy every objective outlined in the WSTG‑SESS‑01 entry.