# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-27T21:56:30.111213
- generation_time_sec: 76.3
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (applicable to every test case)**  
- The target is the *Project Phoenix* web application running in a Docker container on `host.docker.internal:5100` (Auth) and `host.docker.internal:5200` (Main).  
- You have network access to the host machine that runs the container.  
- All requests are performed over HTTP (no TLS).  
- The attacker has no prior knowledge of source code, only what is observable via traffic capture or browsing.  
- The application uses ASP.NET Core with Kestrel as web‑server and Active‑Directory for authentication.

---

## 1. Test Type: **Black‑Box**

We will treat the application as a black box – we discover input vectors from live traffic and then test them for reflected XSS.

| Test ID | Name | Objective | Target Components | Test Type |
|---------|------|-----------|-------------------|-----------|
| **WSTG-INPV-01‑B1** | Enumerate Form Input Vectors | Identify all user‑controlled parameters that are reflected in the response. | Auth Server (`/Login` POST), Main App (any GET with query strings) | Black‑Box |
| **WSTG-INPV-01‑B2** | Test Username Field for XSS | Verify whether the `username` field is reflected back to the client after login or in subsequent pages. | Auth Server (`/Login`) | Black‑Box |
| **WSTG-INPV-01‑B3** | Test Password Field for XSS | Verify whether the `password` field is reflected (unlikely, but check). | Auth Server (`/Login`) | Black‑Box |
| **WSTG-INPV-01‑B4** | Test Force Checkbox for XSS | Check if the boolean value of `force` is rendered in any response. | Auth Server (`/Login`) | Black‑Box |
| **WSTG-INPV-01‑B5** | Test Reflected Query Parameters on `/welcome` | Verify whether query string values are echoed by the redirect page. | Main App (`/welcome?foo=…`) | Black‑Box |
| **WSTG-INPV-01‑B6** | Test API Documentation Endpoints for XSS | Check if any Swagger UI or OpenID configuration endpoints echo user input. | Auth Server (`/swagger/index.html`, `/.well-known/openid-configuration`) | Black‑Box |

> *All test IDs are grouped under the WSTG‑INPV‑01 entry (Input Validation – Reflected XSS).*

---

## 2. Detailed Test Cases

### **WSTG-INPV-01‑B1**  
**Name:** Enumerate Form Input Vectors  
**Objective:** Identify every user‑controlled input that is reflected in the HTTP response.  
**Target Components:** Auth Server (`/Login` POST)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Intercept a normal login attempt via browser dev‑tools or Burp. Capture the full `POST /` request. | Request shows form fields: `username`, `password`, `force`, `submitButton`, `__RequestVerificationToken`. |
| 2 | Record each field name and data type (text, checkbox). | List of input vectors is complete. |

**Tools:** Browser dev‑tools, Burp Suite (Proxy).  

---

### **WSTG-INPV-01‑B2**  
**Name:** Test Username Field for XSS  
**Objective:** Determine if the `username` value is reflected in any response after submission.  
**Target Components:** Auth Server (`/Login`)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Craft a payload: `<script>alert(123)</script>` and submit via POST to `/`. Example curl: | `curl -X POST http://host.docker.internal:5100/ -d "username=<script>alert(123)</script>&password=pass&force=true" -H 'Content-Type: application/x-www-form-urlencoded'` |
| 2 | Observe the response HTML. Look for the payload string unescaped. | If present, XSS is possible. If encoded (`&lt;script&gt;...`) or removed, test fails. |

**Tools:** curl (or Burp), browser console to confirm script execution.

---

### **WSTG-INPV-01‑B3**  
**Name:** Test Password Field for XSS  
**Objective:** Verify that the `password` field is not reflected back to the client.  
**Target Components:** Auth Server (`/Login`)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Submit `<script>alert(123)</script>` as password. | Response should not contain the payload; ideally it is omitted or sanitized. |

**Tools:** curl, Burp.

---

### **WSTG-INPV-01‑B4**  
**Name:** Test Force Checkbox for XSS  
**Objective:** Check if the boolean value of `force` can be used to inject code via attribute contexts.  
**Target Components:** Auth Server (`/Login`)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Set `force=false` and include payload in a hidden field (e.g., `__RequestVerificationToken=<script>alert(123)</script>`). | If the token is reflected without encoding, XSS occurs. |

**Tools:** Burp, curl.

---

### **WSTG-INPV-01‑B5**  
**Name:** Test Reflected Query Parameters on `/welcome`  
**Objective:** Determine if query string values are echoed by the redirect page.  
**Target Components:** Main App (`/welcome`)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Access `http://host.docker.internal:5200/welcome?msg=<script>alert(123)</script>`. | Response should contain the payload unescaped → XSS. |

**Tools:** Browser, curl.

---

### **WSTG-INPV-01‑B6**  
**Name:** Test API Documentation Endpoints for XSS  
**Objective:** Verify whether Swagger UI or OpenID endpoints reflect user input (e.g., `?url=`).  
**Target Components:** Auth Server (`/swagger/index.html`, `/.well-known/openid-configuration`)  

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Access `http://host.docker.internal:5100/swagger/index.html?url=<script>alert(123)</script>`. | If payload appears in the rendered page → XSS. |

**Tools:** Browser, curl.

---

## 3. Coverage Matrix

| Objective | Covered by Test IDs |
|-----------|---------------------|
| Enumerate input vectors | B1 |
| Verify `username` field reflection | B2 |
| Verify `password` field safety | B3 |
| Verify checkbox value handling | B4 |
| Verify query string echoing | B5 |
| Verify API docs parameter handling | B6 |

All objectives of **WSTG‑INPV‑01** are covered by at least one test case.

---

## 4. Architecture Mapping

| Component (Trust Boundary) | Test ID(s) Impacted |
|----------------------------|---------------------|
| **Authentication Service** (`/Login`) | B1, B2, B3, B4 |
| **Web API / Swagger UI** (`/swagger/index.html`, `/openid-configuration`) | B6 |
| **Main Application** (`/welcome`) | B5 |

The tests exercise the boundaries where user input is accepted and subsequently returned to the client.

---

## 5. Actionable Summary

1. **Capture a legitimate login request** (B1).  
2. **Inject XSS payloads into each identified vector** (B2–B4) using curl or Burp.  
3. **Verify unescaped output in the HTTP response**; if present, document execution via browser console.  
4. **Test query‑string echoing on `/welcome`** (B5).  
5. **Test Swagger/OpenID endpoints for reflected parameters** (B6).  

If any test succeeds (payload executed), report a *High* severity XSS vulnerability and recommend escaping or removing the reflection of user input.

> **Reference:** All payloads and testing methodology follow the OWASP XSS Filter Evasion Cheat Sheet linked in WSTG‑INPV‑01 documentation.