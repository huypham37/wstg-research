# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-21T14:42:53.452559
- generation_time_sec: 24.31
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

<|channel|>analysis<|message|>We need produce a test plan for SESS-01 covering session management. Provide coverage matrix etc. Use observed cookie X_CSRF-TOKEN-Qardia.Authentication. Also maybe session cookie? Not listed but we can capture. Provide tests: secure flag, httpOnly, sameSite, expiration, tamper resistance, predictability, brute force. Provide black-box. Provide steps with curl examples.

Let's craft.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (common to all test cases)**  
| # | Requirement |
|---|-------------|
| 1 | The target system is reachable from the testing network (e.g., `http://host.docker.internal:5100/` for Auth Server). |
| 2 | A browser or a HTTP client that can capture and replay traffic (Burp Suite, OWASP ZAP, cURL) is available. |
| 3 | The tester has authenticated as a valid user on the Auth Server (`POST /` with `username`, `password`). |
| 4 | All captured requests contain the **X_CSRF‑TOKEN‑Qardia.Authentication** cookie (observed in production traffic). |

---

## Coverage Matrix

| Objective | Test Cases Covered |
|-----------|--------------------|
| Verify that all session cookies are transmitted only over secure channels. | TC‑SESS‑01, TC‑SESS‑02 |
| Ensure session cookies have the `HttpOnly` flag set. | TC‑SESS‑03 |
| Confirm that session cookies use an appropriate SameSite policy. | TC‑SESS‑04 |
| Check that session cookies are not persistent unless explicitly required. | TC‑SESS‑05 |
| Verify that session tokens contain sufficient entropy (unpredictability). | TC‑SESS‑06, TC‑SESS‑07 |
| Test for tamper resistance of session cookies. | TC‑SESS‑08 |
| Detect possible brute‑force feasibility on session identifiers. | TC‑SESS‑09 |

---

## Test Cases

### 1. **TC‑SESS‑01 – Secure Flag Verification (Black‑Box)**
- **Objective**: Confirm that the authentication cookie (`X_CSRF-TOKEN-Qardia.Authentication`) is transmitted only over HTTPS and carries the `Secure` flag.
- **Target Components**: Auth Server (Port 5100), Main App (Port 5200)
- **Test Type**: Black‑Box
- **Steps**:
  1. Capture a successful login session with Burp/ZAP.
  2. Inspect the `Set-Cookie` header for `X_CSRF-TOKEN-Qardia.Authentication`.
  3. Verify that the header contains `Secure`.  
     *If not present, note the failure.*  
  4. Attempt to access a protected resource (`GET /alive` on Port 5200) over HTTP (e.g., `curl -v http://host.docker.internal:5200/alive`) while sending the cookie in the request header.  
     *Expected Result*: The server should reject the request or redirect to HTTPS; if it accepts, this is a failure.
- **Expected Result**: Cookie must have `Secure` flag and no HTTP‑only session requests are honored.
- **Tools**: Burp Suite/ZAP (for capture), cURL (for manual request).

---

### 2. **TC‑SESS‑02 – HttpOnly Flag Verification (Black‑Box)**
- **Objective**: Ensure that the session cookie cannot be accessed via client‑side scripts.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. After login, open a browser console and run `document.cookie`.  
     *The output should not contain `X_CSRF-TOKEN-Qardia.Authentication`.*  
  2. Inspect the `Set-Cookie` header for the presence of `HttpOnly`.  
  3. If the cookie is missing `HttpOnly`, record a failure.
- **Expected Result**: Cookie must include `HttpOnly`.
- **Tools**: Browser DevTools, Burp/ZAP.

---

### 3. **TC‑SESS‑03 – SameSite Policy Verification (Black‑Box)**
- **Objective**: Verify that the session cookie uses an appropriate SameSite attribute (`Strict` or `Lax`).
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. Inspect the `Set-Cookie` header for a `SameSite=` value.
  2. If missing, note failure.  
     *If present but set to `None`, verify that `Secure` is also set (per RFC 6265).* 
- **Expected Result**: Cookie must have `SameSite=Strict` or `Lax`; if `None`, it must be accompanied by `Secure`.
- **Tools**: Burp/ZAP.

---

### 4. **TC‑SESS‑04 – Persistence Check (Black‑Box)**
- **Objective**: Confirm that the session cookie is not persistent unless explicitly required.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. Inspect the `Set-Cookie` header for an `Expires=` or `Max-Age=` attribute.  
     *If present, record expiration time.*  
  2. Verify that it is short‑lived (e.g., ≤ 30 min).  
  3. If no expiration and no `Session` attribute, the cookie persists across browser restarts – note failure.
- **Expected Result**: Cookie should be a session cookie (`Expires`/`Max-Age` omitted or very short).
- **Tools**: Burp/ZAP.

---

### 5. **TC‑SESS‑05 – Session Token Entropy (Black‑Box)**
- **Objective**: Evaluate the randomness of `X_CSRF-TOKEN-Qardia.Authentication`.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. Capture ≥ 100 distinct login sessions from different users or same user at different times.
  2. Extract cookie values and store them in a file `tokens.txt`.  
     Example cURL snippet for capturing a token after login:

     ```bash
     curl -c cookies.txt -d "username=alice&password=pass123&force=true" \
          http://host.docker.internal:5100/ > /dev/null
     grep X_CSRF-TOKEN-Qardia.Authentication cookies.txt | awk '{print $7}'
     ```

  3. Run the **Burp Sequencer** (or equivalent) on `tokens.txt` to compute entropy and randomness statistics.
- **Expected Result**: Entropy ≥ 128 bits; no discernible pattern or repetition in successive tokens.
- **Tools**: Burp Sequencer, Python (`secrets`, `hashlib`) for custom analysis.

---

### 6. **TC‑SESS‑06 – Predictability / Re‑use Test (Black‑Box)**
- **Objective**: Verify that session tokens are not predictable or reused across sessions.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. Log in as User A, capture token `T1`.  
  2. Log out (`GET /logout`), then log in again as User B, capture token `T2`.  
  3. Compare `T1` and `T2`.  
     *If they match or share a predictable pattern (e.g., incrementing counter), record failure.*  
  4. Repeat with same user at different times; tokens should differ.
- **Expected Result**: Tokens must be unique per session and not reproducible by an attacker.
- **Tools**: Burp/ZAP, cURL.

---

### 7. **TC‑SESS‑07 – Tamper Resistance Test (Black‑Box)**
- **Objective**: Ensure that modifying the cookie value results in authentication failure.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. After login, modify the cookie value to an arbitrary string (e.g., `X_CSRF-TOKEN-Qardia.Authentication=malicious`).  
  2. Use cURL to request a protected resource:

     ```bash
     curl -b "X_CSRF-TOKEN-Qardia.Authentication=malicious" \
          http://host.docker.internal:5200/alive
     ```

  3. Observe the response status.  
     *Expected:* 401 Unauthorized or redirect to login.
- **Expected Result**: Tampered cookie must be rejected; no access granted.
- **Tools**: cURL.

---

### 8. **TC‑SESS‑08 – Brute‑Force Feasibility Assessment (Black‑Box)**
- **Objective**: Estimate the effort required for an attacker to guess a valid session token.
- **Target Components**: Auth Server
- **Test Type**: Black‑Box
- **Steps**:
  1. Using the entropy data from TC‑SESS‑05, calculate the theoretical keyspace size (`2^entropy`).  
  2. Estimate time to brute‑force with a realistic attacker rate (e.g., 10⁶ attempts/sec).  
  3. If the estimated time is < 24 h, flag as high risk.
- **Expected Result**: Brute‑forcing should be computationally infeasible within practical limits.
- **Tools**: Python script (`math`, `time`), Burp Sequencer output.

---

## Summary

All eight test cases directly target the **Session Management** objectives defined in WSTG‑SESS‑01. They rely exclusively on traffic that has been observed or can be captured from the documented system, ensuring no scope bleed. Each case includes concrete request examples and specifies the required tools for execution and evaluation.