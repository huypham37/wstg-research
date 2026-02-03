# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-21T16:15:23.123506
- generation_time_sec: 16.89
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pen‑Testing Plan – Reflected XSS (WSTG‑INPV‑01)**  
*Project Phoenix – Qardia CaaS – Web Application*  

---

## 1. Pre‑conditions (applicable to all test cases)

| # | Item |
|---|------|
| 1 | A valid user account in the Active Directory that can log into the Auth Server (`http://localhost:5100/`). |
| 2 | The testing environment must be isolated from production data – use a sandbox deployment or a copy of the Docker image. |
| 3 | All requests captured with an intercepting proxy (e.g., Burp Suite) to confirm request parameters and response content before injection. |
| 4 | No HTTPS/TLS is configured; all traffic is HTTP. |
| 5 | The attacker’s machine has internet connectivity only to the internal network where the service resides. |

---

## 2. Coverage Matrix

| Objective | Component / Trust Boundary | Test Case ID(s) |
|-----------|----------------------------|-----------------|
| Identify reflected input vectors (login form fields, query parameters, hidden fields) | Auth Server – `/` (Login POST) | INPV‑01‑A |
| Verify that the application does not encode or filter user data before echoing it back in the response | Auth Server – `/` | INPV‑01‑B |
| Test for XSS via URL query parameters that are displayed on subsequent pages (e.g., redirect after login) | Auth Server – `/welcome`, `/login` redirects | INPV‑01‑C |
| Confirm that CSRF token is not used to sanitize input | Auth Server – `__RequestVerificationToken` hidden field | INPV‑01‑D |

---

## 3. Test Cases

### **INPV-01-A**  
**Name:** Login Form Field Reflection Check  
**Objective:** Verify whether values submitted via the login form are reflected in any part of the HTTP response (e.g., error messages, redirects).  
**Target Components:** Auth Server (`/`) – POST request handling.  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the login form submission with Burp Proxy. Note fields: `username`, `password`, `force`, `__RequestVerificationToken`. | Successful capture of POST payload. |
| 2 | Modify the `username` field to a benign XSS payload, e.g., `<script>alert(1)</script>`, keep password empty (or use valid credentials). Submit form. | Server responds with 200 OK and displays the login page again (since authentication fails). |
| 3 | Inspect the response body for any occurrence of the payload string or its unescaped characters. | **Pass** if payload is absent; **Fail** if payload appears in plain text, HTML attributes, or JavaScript context. |

**Tools:** Burp Suite / curl + `-d` to submit POST data.  
**Pass/Fail Criteria:** Payload must not be reflected verbatim in the response.

---

### **INPV-01-B**  
**Name:** Reflection of Error Messages After Failed Login  
**Objective:** Determine if authentication error messages echo user input without sanitization.  
**Target Components:** Auth Server (`/`) – POST handler that returns an error message on failure.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Submit a login attempt with **valid username** but **invalid password** (or vice‑versa). Use the same XSS payload in the field that will be echoed (e.g., `username`). | Response contains an error message such as “Invalid credentials for <payload>”. |
| 2 | Verify that the payload is rendered unescaped within the HTML or JavaScript context. | **Fail** if unescaped; **Pass** if escaped (`&lt;script&gt;…`). |

**Tools:** Burp Suite / curl.  
**Pass/Fail Criteria:** Error messages must escape `<` and `>`.

---

### **INPV-01-C**  
**Name:** Query Parameter Reflection via Redirects  
**Objective:** Test whether URL query parameters that influence redirects (e.g., `/welcome?next=/dashboard`) are reflected in the resulting page.  
**Target Components:** Auth Server (`/welcome`, `/login` redirects).  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Access `http://localhost:5100/welcome?next=<script>alert(2)</script>` directly (GET request). | The server responds with a 302 redirect to `/login`. |
| 2 | Follow the redirect and inspect the `/login` page for any echo of the `next` parameter. | **Pass** if not reflected; **Fail** if reflected unescaped. |

**Tools:** curl (`-L`) or browser devtools.  
**Pass/Fail Criteria:** No reflection in response body.

---

### **INPV-01-D**  
**Name:** CSRF Token Does Not Provide XSS Protection  
**Objective:** Ensure that the presence of a hidden `__RequestVerificationToken` does not mask injection attempts.  
**Target Components:** Auth Server (`/`) – POST handler.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture a legitimate login request (username, password, token). | Store the token value. |
| 2 | Craft a new POST request with the **same** token but inject payload into `username`. | Submit via curl or Burp. |
| 3 | Inspect response for unescaped payload. | **Fail** if reflected; **Pass** otherwise. |

**Tools:** Burp Suite, curl.  
**Pass/Fail Criteria:** CSRF token does not alter XSS outcome.

---

## 4. Deliverables

1. **Report Summary** – list of vulnerabilities found, severity rating (OWASP OWASP‑Risk Matrix), and remediation recommendations.
2. **Evidence** – screenshots or raw HTTP traffic excerpts showing reflected payloads.
3. **Remediation Guidance** – encode all user data before rendering; use framework helpers (`@Html.Encode` in ASP.NET); validate input length/type.

---

### Quick Command Snippets

```bash
# INPV-01-A: Submit XSS payload via login form
curl -X POST http://localhost:5100/ \
     -d "username=<script>alert(1)</script>&password=&force=true&submitButton=Login" \
     -c cookies.txt -L -v
```

```bash
# INPV-01-C: Test redirect with payload
curl -I "http://localhost:5100/welcome?next=<script>alert(2)</script>"
```

---

**End of Plan**