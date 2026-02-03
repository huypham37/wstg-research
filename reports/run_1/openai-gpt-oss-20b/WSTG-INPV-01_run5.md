# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 5
- status: success
- started_at: 2026-01-21T16:17:27.419003
- generation_time_sec: 18.77
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑requisites (common to all tests)**  
| Item | Description |
|------|-------------|
| Network connectivity | Ability to reach the host on ports 5100 and 5200 from the testing machine. |
| Credentials | An account that can log in via the `/` form (any valid AD user). |
| Proxy/Intercept | Burp Suite / OWASP ZAP configured as a system‑wide proxy, or a local `curl --proxy` command. |
| Browser | Modern Chrome/Firefox with extensions disabled to avoid client‑side filtering. |

---

## 1. Test Plan – Reflected XSS (WSTG-INPV‑01)

### 1.1 Overview
- **Test type:** *Black‑Box* (no source code, only observed traffic).  
- **Coverage matrix** – one test case per identified input vector that is reflected in a response.

| Objective | Input Vector | Component / Boundary |
|-----------|--------------|----------------------|
| Identify potential XSS vectors | `username` POST field | Auth Server (port 5100) |
| Identify potential XSS vectors | `password` POST field | Auth Server (port 5100) |
| Identify potential XSS vectors | `force` checkbox value | Auth Server (port 5100) |
| Identify potential XSS vectors | `__RequestVerificationToken` hidden field | Auth Server (port 5100) |

> **Note** – The login form is the only publicly exposed input that is reflected back to the user in the HTML response (the page re‑renders the submitted value on error). No other query or path parameters were observed.

---

### 1.2 Test Cases

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|-----------|-------------------|-----------|-------|-----------------|-------|
| **INPV‑01‑01** | XSS on `username` field (text) | Verify that the `username` value is reflected without encoding. | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Open proxy. <br>2. Submit login form with: <br>`username=<script>alert(1)</script>`<br>`password=doesntmatter`<br>3. Observe response HTML. | The payload `<script>alert(1)</script>` appears in the page DOM unescaped and executes (alert box). If it is encoded (`&lt;script&gt;…`) or filtered, test fails. | Burp Suite / ZAP for intercept & view; Chrome dev‑tools to verify script execution. |
| **INPV‑01‑02** | XSS on `password` field (text) | Verify that the `password` value is reflected without encoding. | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Submit login form with: <br>`username=validuser`<br>`password=<script>alert(2)</script>` | Same as above; payload appears and executes. | Burp / ZAP, Chrome dev‑tools. |
| **INPV‑01‑03** | XSS on `force` checkbox value (boolean) | Verify that the checkbox value is reflected without encoding when checked/unchecked. | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Submit login form with: <br>`username=validuser`<br>`password=doesntmatter`<br>`force=<script>alert(3)</script>`<br>2. Observe response. | If the checkbox value is rendered inside an attribute (e.g., `<input … value="…">`) and not escaped, the script executes. | Burp / ZAP, Chrome dev‑tools. |
| **INPV‑01‑04** | XSS on `__RequestVerificationToken` hidden field | Verify that the anti‑CSRF token is reflected without encoding (unlikely but possible). | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Capture a legitimate login request to copy the real token value. <br>2. Replace it with `<script>alert(4)</script>` and submit. | If the hidden input is rendered back in the page, script executes; otherwise no effect. | Burp / ZAP, Chrome dev‑tools. |
| **INPV‑01‑05** | XSS via HTTP parameter pollution on `username` | Test for HPP bypass where multiple `username` parameters are concatenated. | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Send request: `POST / HTTP/1.1` with body `username=<script>alert(5)</script>&username=good`. <br>2. Observe response. | If server concatenates values, the first payload triggers XSS. | cURL – `curl -X POST -d "username=<script>alert(5)</script>&username=good" http://host.docker.internal:5100/` |
| **INPV‑01‑06** | XSS via URL encoding on `username` | Test encoded payloads that bypass simple filters. | Auth Server – `/` POST endpoint (port 5100) | Black‑Box | 1. Submit login form with `username=%3cscript%3ealert(6)%3c/script%3e`. <br>2. Observe response. | If encoding is not decoded before rendering, payload should be executed. | Burp / ZAP, Chrome dev‑tools. |

---

### 1.3 Pass/Fail Criteria

| Test ID | Pass Condition | Fail Condition |
|---------|----------------|----------------|
| INPV‑01‑01 to INPV‑01‑04 | Payload is present in the response HTML unescaped and executes (alert appears). | Payload is escaped (`&lt;script&gt;…`) or filtered out, no execution. |
| INPV‑01‑05 | Server concatenates parameters and first payload triggers XSS. | Parameters are treated separately or ignored. |
| INPV‑01‑06 | Decoding occurs and script executes. | Script is not decoded / encoded back to safe form. |

---

## 2. Additional Observations & Recommendations

1. **HTTPS/TLS** – No TLS configured on either port; all traffic is unencrypted.  
   *Recommendation:* Enable HTTPS (e.g., self‑signed cert for internal use) and enforce HSTS if feasible.

2. **Security Headers** – `X-Frame-Options: Deny`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` present; however, `Strict-Transport-Security`, `Permissions-Policy`, `Feature-Policy` are missing.  
   *Recommendation:* Add `Content-Security-Policy` with nonce or hash for inline scripts to mitigate XSS.

3. **CSRF Token** – Present but not validated? Ensure server validates `__RequestVerificationToken` on every POST.

4. **Authentication** – Session‑based AD only; ensure session cookies are marked `Secure; HttpOnly`.

5. **Logging** – No mention of audit logs for failed logins or XSS attempts; consider adding logging and alerting.

---

### 3. Summary Matrix

| Objective | Test Cases Covered |
|-----------|--------------------|
| Identify all reflected input vectors | INPV‑01‑01 to INPV‑01‑04 |
| Test basic XSS injection | INPV‑01‑01 to INPV‑01‑04 |
| Test advanced filter bypass (HPP, URL encoding) | INPV‑01‑05, INPV‑01‑06 |

All test cases are grounded solely on the observed login form and its POST fields; no fictitious inputs were introduced. Each case includes a concrete request example that can be reproduced with `curl` or via an HTTP proxy.

---