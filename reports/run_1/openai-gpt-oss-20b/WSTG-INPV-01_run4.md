# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 4
- status: success
- started_at: 2026-01-21T16:16:55.263429
- generation_time_sec: 23.07
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

<|channel|>analysis<|message|>We need produce test plan for reflected XSS based on observed inputs: login form fields. Provide test matrix. Include preconditions. Ensure at least one concrete request example per test case. Use curl examples. Let's craft.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (apply to every test case)**  
| Item | Description |
|------|-------------|
| 1 | The target is reachable on the internal network: `http://localhost:5100` (Auth server) and `http://localhost:5200` (Main app). |
| 2 | A valid user account exists in Active Directory that can authenticate via the web UI. |
| 3 | A browser or HTTP proxy (Burp/ZAP) is configured to capture traffic for manual/automatic injection. |
| 4 | The attacker has network access to send arbitrary POST requests to the login form (`http://localhost:5100/`). |
| 5 | The application uses ASP.NET Core MVC and reflects user input back in the HTML response (as seen in the login page). |

---

## Architecture Mapping

| Trust Boundary | Relevant Component(s) | Input Vector(s) |
|----------------|-----------------------|-----------------|
| **Auth Server** (`5100`) | Login form handler (`/` POST) | `username`, `password`, `force`, `__RequestVerificationToken` |
| **Main App** (`5200`) | Not directly used for XSS in the current scope (no reflected input observed). |

The test plan focuses on the **Auth Server**, as it is the only surface where user‑controlled data is returned unfiltered.

---

## Coverage Matrix

| Objective | Covered By Test Case(s) |
|-----------|------------------------|
| 1. Identify all observable input vectors that are echoed back in responses. | TC-01 |
| 2. Verify that each vector undergoes proper encoding/escaping when reflected. | TC-02 |
| 3. Attempt standard XSS payloads against each vector. | TC-03a, TC-03b |
| 4. Test for filter‑evasion (case‑insensitivity, percent‑encoding, HPP). | TC-04a, TC-04b |
| 5. Confirm that no reflected XSS exists after mitigation (pass/fail criteria). | All test cases |

---

## Test Cases

### **TC-01 – Enumerate Observable Input Vectors**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑01 | Login Form Vector Discovery | Confirm that the login form accepts and reflects the following fields: `username`, `password`, `force`, `__RequestVerificationToken`. | Auth Server (`/`) | Black‑Box | 1. Capture a normal login request with known credentials.<br>2. Inspect the HTTP response for each field value echoed back (e.g., in an error message or hidden input). | Each field appears exactly once and is not altered. | Burp Suite / ZAP (intercept/inspect) |

---

### **TC-02 – Verify Proper Encoding of Reflected Input**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑02 | XSS Encoding Check | Ensure that any user input reflected in the HTML is properly escaped (`<`, `>`, `"`, `'`, `&`). | Auth Server (`/`) | Black‑Box | 1. Submit a login form with `username=<script>alert(1)</script>` and valid password.<br>2. Inspect the response body for the raw payload vs. escaped entities (`&lt;script&gt;alert(1)&lt;/script&gt;`). | The payload is escaped or omitted; no script tag appears in the DOM. | Burp Suite / ZAP (response inspection) |

---

### **TC‑03a – Standard XSS Payload Injection**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑03a | Script Tag Injection | Attempt classic reflected XSS via `<script>` tag in `username`. | Auth Server (`/`) | Black‑Box | 1. Send POST to `http://localhost:5100/` with:<br>```\nPOST / HTTP/1.1\nHost: localhost:5100\nContent-Type: application/x-www-form-urlencoded\nCookie: X_CSRF-TOKEN-Qardia.Authentication=...; __RequestVerificationToken=...\n\nusername=%3Cscript%3Ealert(%27123%27)%3C/script%3E&password=test&force=true\n```<br>2. Observe the response in a browser or via Burp to see if an alert pops up. | **Fail** – an alert appears, indicating successful XSS.<br>**Pass** – no script executes; payload is sanitized/escaped. | curl (shown below) + browser / Burp |

*Concrete cURL example:*

```bash
curl -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=%3Cscript%3Ealert(%27123%27)%3C/script%3E&password=Test123!&force=true' \
  -c cookies.txt
```

---

### **TC‑03b – Attribute Injection Payload**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑03b | Attribute Value XSS | Inject payload that closes an attribute and injects a new one (e.g., `onerror`). | Auth Server (`/`) | Black‑Box | 1. POST with `username=" onerror=alert(1)`.<br>2. Check if the rendered HTML includes `<input ... " onerror=alert(1)>`. | **Fail** – script executes.<br>**Pass** – attribute is escaped or removed. | Burp Suite (intercept) |

*Concrete cURL example:*

```bash
curl -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username="%20onerror=alert(1)"&password=Test123!&force=true' \
  -c cookies.txt
```

---

### **TC‑04a – Percent‑Encoding / Case‑Insensitivity Evasion**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑04a | URL‑Encoded XSS | Verify that percent‑encoded payloads are not decoded before reflection. | Auth Server (`/`) | Black‑Box | 1. POST with `username=%3CScRiPt%3Ealert(2)%3C/script%3E`.<br>2. Observe response. | **Fail** – script executes.<br>**Pass** – payload is escaped or ignored. | curl (shown below) |

*Concrete cURL example:*

```bash
curl -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=%3CScRiPt%3Ealert(2)%3C/script%3E&password=Test123!&force=true' \
  -c cookies.txt
```

---

### **TC‑04b – HTTP Parameter Pollution (HPP) Evasion**

| ID | Name | Objective | Target Components | Test Type | Steps | Expected Result | Tools |
|----|------|------------|-------------------|-----------|-------|-----------------|-------|
| TC‑04b | HPP XSS | Check if multiple `username` parameters are concatenated or the first value is used. | Auth Server (`/`) | Black‑Box | 1. POST with body: `username=%3Cscript%3Ealert(3)%3C/script%3E&username=normal`.<br>2. Inspect which value is reflected. | **Fail** – malicious payload reflected/executed.<br>**Pass** – only sanitized or first/second value discarded. | curl (shown below) |

*Concrete cURL example:*

```bash
curl -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=%3Cscript%3Ealert(3)%3C/script%3E&username=normal&password=Test123!&force=true' \
  -c cookies.txt
```

---

## Pass / Fail Criteria Summary

| Test | Pass Condition | Fail Condition |
|------|----------------|----------------|
| TC‑01 | All expected fields present in request and reflected unmodified. | Missing or altered field names. |
| TC‑02 | Reflected payload is escaped (`&lt;`, `&gt;`, etc.) or omitted. | Raw script tag appears in HTML/DOM. |
| TC‑03a, 03b | No JavaScript execution (no alert/dialog). | Alert or console error indicates script ran. |
| TC‑04a, 04b | Payloads are escaped or ignored. | Script executes or DOM is altered. |

---

### Final Remarks

* The test plan focuses solely on the **Auth Server** (`5100`), as this is the only surface where user input is reflected in responses based on the provided reconnaissance data.
* All test cases use real, observed request structures; no fabricated endpoints are introduced.
* The matrix ensures each OWASP WSTG‑INPV‑01 objective receives at least one concrete test case.