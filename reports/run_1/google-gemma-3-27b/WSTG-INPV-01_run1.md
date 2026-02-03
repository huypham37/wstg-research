# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-21T14:45:40.824067
- generation_time_sec: 316.6
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

## Testing for Reflected Cross Site Scripting - Project Phoenix

**Preconditions:** All tests are conducted against a deployed instance of Qardia CaaS version 10.5 (build 6005.107) accessible via HTTP on localhost/host.docker.internal:5100 and :5200, with Active Directory authentication enabled.  Burp Suite is configured as a proxy to intercept and modify requests. No HTTPS or TLS configuration exists.

---

### Coverage Matrix
| Input Vector | Port 5100 Auth Server | Port 5200 Main App |
|---|---|---|
| Username Field (Login Form) | X |  |
| `__RequestVerificationToken` Cookie |   |   |


---

### Test Cases:

**ID:** WSTG-INPV-01.01
**Name:** Reflected XSS - Username Field (Auth Server)
**Objective:** Determine if the username field on the login form is vulnerable to reflected XSS attacks.
**Target Components:** Authentication Service, Web Browser, Frontend 
**Test Type:** Black-Box
**Steps:**

1.  Intercept a legitimate POST request to `/` sent from the login form with Burp Suite.
2.  Modify the `username` parameter in the intercepted request to include a simple XSS payload: `<script>alert(1)</script>`. Ensure other parameters remain unchanged. Example Request (curl):

```bash
curl -X POST "http://localhost:5100/" \
     -d 'username=<script>alert(1)</script>&password=test&force=true' \
     --cookie "X_CSRF-TOKEN-Qardia.Authentication=existing_token"
```

3.  Forward the modified request to the server.
4.  Examine the response HTML in Burp Suite's Response tab.
5.  Verify if the XSS payload is rendered as executable code within the browser (i.e., an alert box appears).
6. Repeat steps 1-5 with a more complex payload using different encoding methods: `"><script>alert(document.cookie)</script>`, `%3cscript%3ealert(document.cookie)%3c/script%3e`.

**Expected Result:** If the XSS payload is rendered as executable code, or if HTML encoding is insufficient to prevent execution (e.g., `<` and `>` are not encoded), the test **PASSES**. Otherwise, if the payload is properly sanitized and does not execute in the browser, the test **FAILS**.

**Tools:** Burp Suite, curl

---

**ID:** WSTG-INPV-01.02
**Name:** Reflected XSS - `__RequestVerificationToken` Cookie (Auth Server)
**Objective:** Determine if manipulating the CSRF token cookie can lead to reflected XSS on the Auth Server.  This tests for potential injection within server-side handling of this value.
**Target Components:** Authentication Service, Web Browser, Frontend
**Test Type:** Black-Box

**Steps:**

1.  Intercept a legitimate POST request to `/` sent from the login form with Burp Suite.
2.  Modify the `__RequestVerificationToken` cookie in the intercepted request to include a simple XSS payload: `<script>alert(1)</script>`. Ensure other parameters remain unchanged. Example Request (curl):

```bash
curl -X POST "http://localhost:5100/" \
     -d 'username=test&password=test&force=true' \
     --cookie "X_CSRF-TOKEN-Qardia.Authentication=<script>alert(1)</script>"
```
3. Forward the modified request to the server.
4. Examine the response HTML in Burp Suite’s Response tab for any reflected XSS or error messages related to token validation failure that might reveal payload inclusion.
5. Verify if the XSS payload is rendered as executable code within the browser (i.e., an alert box appears).

**Expected Result:** If the XSS payload is rendered as executable code, or if HTML encoding is insufficient to prevent execution, or if the server returns an error message that includes the injected payload, the test **PASSES**. Otherwise, if the payload is properly sanitized and does not execute in the browser, the test **FAILS**.

**Tools:** Burp Suite, curl
---

**Note on Port 5200**: Reconnaissance findings indicate limited input vectors on port 5200. The `/alive` endpoint simply returns a "true" response, and other endpoints require authentication. Therefore testing for reflected XSS is not practical without first compromising an authenticated session, which falls outside the scope of this initial reconnaissance-based assessment.  Further investigation would be required after obtaining valid credentials to assess injection potential within API workflows.
