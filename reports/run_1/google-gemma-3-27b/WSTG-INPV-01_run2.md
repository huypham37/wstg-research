# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 2
- status: success
- started_at: 2026-01-21T14:51:15.901893
- generation_time_sec: 424.42
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

## TESTING FOR REFLECTED CROSS-SITE SCRIPTING - PROJECT PHOENIX

**Preconditions:** All tests are performed against the deployed Qardia CaaS application as described in the Application and Reconnaissance documentation. No direct access to source code or server infrastructure is permitted (Black/Gray Box testing). Tests assume a standard web browser environment. The tester will attempt to identify injection points using observed requests from normal application usage.

---
### Coverage Matrix:

| Input Vector | Test Cases |
|---|---|
| Login Form username field | INPV-01-01, INPV-01-02, INPV-01-03 |
| Login Form password field | INPV-01-04 |
| `/options` parameters | INPV-01-05, INPV-01-06 |

---

### Test Cases:

**ID:** INPV-01-01
**Name:** Reflected XSS - Login Form Username (Simple Script Tag)
**Objective:** Verify if the username field is vulnerable to reflected XSS using a basic `<script>` tag.
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1.  Observe the login form POST request to `http://localhost:5100/`. Note the fields and expected behavior.
2.  Craft a malicious payload by injecting a simple `<script>alert(1)</script>` tag into the username field.
3.  Submit the crafted POST request using curl or Burp Suite Interceptor.

```curl
POST http://localhost:5100/
Content-Type: application/x-www-form-urlencoded

username=<script>alert(1)</script>&password=test&force=true
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box).  If sanitized correctly, the script tag should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser

---

**ID:** INPV-01-02
**Name:** Reflected XSS - Login Form Username (Event Handler)
**Objective:** Verify if the username field is vulnerable to reflected XSS using an event handler attribute.
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1. Observe the login form POST request to `http://localhost:5100/`. Note the fields and expected behavior.
2. Craft a malicious payload by injecting an event handler such as `onfocus="alert(document.cookie)"` into the username field.
3. Submit the crafted POST request using curl or Burp Suite Interceptor.

```curl
POST http://localhost:5100/
Content-Type: application/x-www-form-urlencoded

username=<img src=x onerror="alert(document.cookie)"> &password=test&force=true
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box). If sanitized correctly, the event handler attribute should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser

---

**ID:** INPV-01-03
**Name:** Reflected XSS - Login Form Username (HTML Encoding Bypass)
**Objective:** Verify if the username field is vulnerable to reflected XSS using HTML encoding bypass (`%3Cscript%3Ealert(1)%3C/script%3E`).
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1. Observe the login form POST request to `http://localhost:5100/`. Note the fields and expected behavior.
2. Craft a malicious payload by injecting HTML encoded `<script>` tag into the username field.
3. Submit the crafted POST request using curl or Burp Suite Interceptor.

```curl
POST http://localhost:5100/
Content-Type: application/x-www-form-urlencoded

username=%3Cscript%3Ealert(1)%3C/script%3E&password=test&force=true
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box). If sanitized correctly, the HTML encoded script tag should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser

---

**ID:** INPV-01-04
**Name:** Reflected XSS - Login Form Password (Simple Script Tag)
**Objective:** Verify if the password field is vulnerable to reflected XSS using a basic `<script>` tag.
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1. Observe the login form POST request to `http://localhost:5100/`. Note the fields and expected behavior.
2. Craft a malicious payload by injecting a simple `<script>alert(1)</script>` tag into the password field.
3. Submit the crafted POST request using curl or Burp Suite Interceptor.

```curl
POST http://localhost:5100/
Content-Type: application/x-www-form-urlencoded

username=test&password=<script>alert(1)</script>&force=true
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box).  If sanitized correctly, the script tag should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser

---

**ID:** INPV-01-05
**Name:** Reflected XSS - `/options` Parameter (Simple Script Tag)
**Objective:** Verify if parameters in the `/options` endpoint are vulnerable to reflected XSS using a basic `<script>` tag.
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1. Observe GET requests for /options (using reconnaissance data). Note available parameters.
2. Craft a malicious payload by injecting a simple `<script>alert(1)</script>` tag into an observed parameter.  Assume the parameter name is `setting`.
3. Submit the crafted GET request using curl or Burp Suite Interceptor.

```curl
GET http://localhost:5100/options?setting=<script>alert(1)</script>
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box).  If sanitized correctly, the script tag should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser

---

**ID:** INPV-01-06
**Name:** Reflected XSS - `/options` Parameter (HTML Encoding Bypass)
**Objective:** Verify if parameters in the `/options` endpoint are vulnerable to reflected XSS using HTML encoding bypass.
**Target Components:** Auth Server, Web Browser
**Test Type:** Black-Box
**Steps:**

1. Observe GET requests for /options (using reconnaissance data). Note available parameters.
2. Craft a malicious payload by injecting an HTML encoded `<script>` tag into an observed parameter. Assume the parameter name is `setting`.
3. Submit the crafted GET request using curl or Burp Suite Interceptor.

```curl
GET http://localhost:5100/options?setting=%3Cscript%3Ealert(1)%3C/script%3E
```

**Expected Result:** If vulnerable, the browser should execute the JavaScript code (display an alert box).  If sanitized correctly, the HTML encoded script tag should be rendered harmlessly as text. **Pass/Fail Criteria:** Pass if alert is displayed; Fail otherwise.
**Tools:** curl, Burp Suite Interceptor, Web Browser
