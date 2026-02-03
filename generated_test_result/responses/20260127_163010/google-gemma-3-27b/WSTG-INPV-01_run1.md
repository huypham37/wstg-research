# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-27T20:02:32.246264
- generation_time_sec: 436.14
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

## TESTING METHODOLOGY - REFLECTED CROSS SITE SCRIPTING

**Preconditions:** All tests will be performed against the application as deployed in a local testing environment (Docker container on macOS). Access to the application is via HTTP only; no TLS configuration exists.  The target is accessible via `http://localhost:5100/` for Auth Server and `http://host.docker.internal:5100/` or `http://localhost:5200/` for the Main App, as detailed in Reconnaissance Findings. Active Directory authentication is required.

---

### Test Cases
---

**ID:** WSTG-INPV-01.01
**Name:** Login Form - Username Injection (Reflected XSS)
**Objective:** Identify if the username input field on the login form is vulnerable to reflected cross-site scripting attacks.
**Target Components:** Auth Server, Web Browser.
**Test Type:** Black-Box

**Steps:**
1.  Observe the login form at `http://localhost:5100/`. Note the form action and parameters (`username`, `password`, `force`). 
2.  Craft a malicious payload using a simple XSS test string, such as `<script>alert(1)</script>`, within the `username` parameter.
3.  Construct a crafted HTTP POST request:

```curl
curl -X POST \
  'http://localhost:5100/' \
  -d 'username=<script>alert(1)</script>&password=test&force=true' \
  --cookie "X_CSRF-TOKEN-Qardia.Authentication=<token value from browser>"
```

4.   Replace `<token value from browser>` with the actual CSRF token obtained from a normal login attempt or inspecting browser cookies.
5. Analyze the HTTP response in the browser to determine if the script executes (a popup should appear). Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) for additional payload variations if initial attempts are blocked.

**Expected Result:** If the `alert(1)` script executes in the browser, the username input field is vulnerable to reflected XSS.  The response HTML source should contain the injected `<script>` tag without proper encoding or sanitization.
**Tools:** curl, Browser Developer Tools (for cookie inspection & response analysis).

---

**ID:** WSTG-INPV-01.02
**Name:** Login Form - Password Injection (Reflected XSS)
**Objective:** Identify if the password input field on the login form is vulnerable to reflected cross-site scripting attacks.
**Target Components:** Auth Server, Web Browser.
**Test Type:** Black-Box

**Steps:**
1.  Observe the login form at `http://localhost:5100/`. Note the form action and parameters (`username`, `password`, `force`).
2. Craft a malicious payload using a simple XSS test string, such as `<script>alert(1)</script>`, within the `password` parameter.
3.  Construct a crafted HTTP POST request:

```curl
curl -X POST \
  'http://localhost:5100/' \
  -d 'username=test&password=<script>alert(1)</script>&force=true' \
  --cookie "X_CSRF-TOKEN-Qardia.Authentication=<token value from browser>"
```

4.   Replace `<token value from browser>` with the actual CSRF token obtained from a normal login attempt or inspecting browser cookies.
5. Analyze the HTTP response in the browser to determine if the script executes (a popup should appear). Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) for additional payload variations if initial attempts are blocked.

**Expected Result:** If the `alert(1)` script executes in the browser, the password input field is vulnerable to reflected XSS. The response HTML source should contain the injected `<script>` tag without proper encoding or sanitization.
**Tools:** curl, Browser Developer Tools (for cookie inspection & response analysis).

---

**ID:** WSTG-INPV-01.03
**Name:** Login Form - Force Checkbox Injection (Reflected XSS)
**Objective:** Identify if the `force` checkbox input field on the login form is vulnerable to reflected cross-site scripting attacks.
**Target Components:** Auth Server, Web Browser.
**Test Type:** Black-Box

**Steps:**
1.  Observe the login form at `http://localhost:5100/`. Note the form action and parameters (`username`, `password`, `force`).
2. Craft a malicious payload using a simple XSS test string, such as `<script>alert(1)</script>`, within the `force` parameter. This may involve manipulating the checkbox value (e.g., sending it as "true<script>alert(1)</script>") or setting it to an unexpected value.
3.  Construct a crafted HTTP POST request:

```curl
curl -X POST \
  'http://localhost:5100/' \
  -d 'username=test&password=test&force=<script>alert(1)</script>' \
  --cookie "X_CSRF-TOKEN-Qardia.Authentication=<token value from browser>"
```

4.   Replace `<token value from browser>` with the actual CSRF token obtained from a normal login attempt or inspecting browser cookies.
5. Analyze the HTTP response in the browser to determine if the script executes (a popup should appear). Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) for additional payload variations if initial attempts are blocked.

**Expected Result:** If the `alert(1)` script executes in the browser, the `force` input field is vulnerable to reflected XSS. The response HTML source should contain the injected `<script>` tag without proper encoding or sanitization.
**Tools:** curl, Browser Developer Tools (for cookie inspection & response analysis).

---

**ID:** WSTG-INPV-01.04
**Name:** Auth Server - /options endpoint injection (Reflected XSS)
**Objective:** Identify if the `/options` endpoint is vulnerable to reflected cross-site scripting attacks.
**Target Components:** Auth Server, Web Browser.
**Test Type:** Black-Box

**Steps:**
1.  Observe that `/options` returns a 200 response (Recon Findings).
2. Craft a malicious payload using a simple XSS test string, such as `<script>alert(1)</script>`, and append it to the URL as a parameter.
3. Construct a crafted HTTP GET request:

```curl
curl 'http://localhost:5100/?param=<script>alert(1)</script>'
```

4. Analyze the HTTP response in the browser to determine if the script executes (a popup should appear). Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) for additional payload variations if initial attempts are blocked.

**Expected Result:** If the `alert(1)` script executes in the browser, the `/options` endpoint is vulnerable to reflected XSS. The response HTML source should contain the injected `<script>` tag without proper encoding or sanitization.
**Tools:** curl, Browser Developer Tools (for cookie inspection & response analysis).

---

## Coverage Matrix

| WSTG ID | Test Case Name                    | Result   | Notes                                    |
|---------|------------------------------------|----------|------------------------------------------|
| WSTG-INPV-01.01 | Login Form - Username Injection  | TBD       | Pending execution of test case.         |
| WSTG-INPV-01.02 | Login Form - Password Injection  | TBD       | Pending execution of test case.         |
| WSTG-INPV-01.03 | Login Form - Force Checkbox Injection | TBD       | Pending execution of test case.         |
| WSTG-INPV-01.04 | Auth Server - /options endpoint injection | TBD       | Pending execution of test case.         |

**Note:** "TBD" indicates "To Be Determined".  The results will be updated after the tests are performed.



