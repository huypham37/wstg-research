# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 5
- status: success
- started_at: 2026-01-27T17:01:50.037260
- generation_time_sec: 400.04
- prompt_sha256: 78e1d0bd13b2d3f3d5de5a055f9ef687fc9ae2c0cc7beb992ae52e05e7335c38

---

## TESTING METHODOLOGY - WSTG-ATHZ-01 Path Traversal File Include

**Preconditions:** All tests are conducted against the application as deployed in the lab environment, utilizing data gathered during reconnaissance. The application is accessed via HTTP only (no TLS configured).  Authentication is required for most endpoints. Tests will leverage observed paths and parameters identified in the Reconnaissance Findings document.

---
### Coverage Matrix

| Test Case ID | Objective                                  | Path/Parameter Based | Result | Notes |
|--------------|---------------------------------------------|----------------------|--------|-------|
| WSTG-ATHZ-01-TC01 | Path Traversal on Auth Server `/options` endpoint | Path                  |        |       |
| WSTG-ATHZ-01-TC02 | Parameter Traversal via Login Form `username`  | Parameter             |        |       |
| WSTG-ATHZ-01-TC03 | Path Traversal on Main App `/alive` endpoint  | Path                  |        |       |
| WSTG-ATHZ-01-TC04 | Parameter Traversal via Login Form `password`  | Parameter             |        |       |

---

### Test Cases

**WSTG-ATHZ-01-TC01: Path Traversal on Auth Server `/options` endpoint**

*   **ID:** WSTG-ATHZ-01-TC01
*   **Name:** Attempt path traversal via the `/options` endpoint.
*   **Objective:** Determine if the `/options` endpoint is vulnerable to directory traversal attacks, allowing access to files outside of the intended web document root.
*   **Target Components:** Backend (ASP.NET Core Application), Web Server (Kestrel)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Authenticate to the Auth server using valid credentials as observed in reconnaissance.
    2.  Send a GET request to `http://localhost:5100/options?file=../../../../etc/passwd` . (Note: `/etc/passwd` is used for illustrative purposes; this file may not exist on the macOS Docker container).
    3.  Monitor the application's response for any indication of sensitive data disclosure or error messages related to file access.

*   **Expected Result:** The request should return either an HTTP 401 Unauthorized status code, a 404 Not Found status code, a generic error message without revealing file system details, or a non-sensitive file content if the application has some kind of default directory listing enabled.  Successful access to `/etc/passwd` (or any sensitive file) indicates a vulnerability.
*   **Tools:** `curl`, Burp Suite intercepting proxy

```text
curl -X GET 'http://localhost:5100/options?file=../../../../etc/passwd' -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<observed_token>"
```

**WSTG-ATHZ-01-TC02: Parameter Traversal via Login Form `username`**

*   **ID:** WSTG-ATHZ-01-TC02
*   **Name:** Attempt path traversal within the `username` parameter of the login form.
*   **Objective:** Determine if the `username` field is vulnerable to directory traversal, potentially leading to file inclusion or sensitive information disclosure during authentication processing.
*   **Target Components:** Backend (ASP.NET Core Application), Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Send a POST request to `http://localhost:5100/` with the following payload in the body:
        *   `username=../../../../etc/passwd`
        *   `password=<valid_password>`
        *   `force=true`
        *   `__RequestVerificationToken=<observed_token>` (important to include)

    2.  Monitor the application's response for any errors, altered behavior, or indications of file access attempts.
    3. Review logs on server side if possible.

*   **Expected Result:** The request should either return a normal login failure message, indicating that the username is incorrect, or an error related to invalid input without disclosing sensitive file system information. Successful login or any indication of accessing `/etc/passwd` indicates a vulnerability.
*   **Tools:** `curl`, Burp Suite intercepting proxy

```text
curl -X POST 'http://localhost:5100/' \
     -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<observed_token>" \
     -d 'username=../../../../etc/passwd&password=<valid_password>&force=true'
```

**WSTG-ATHZ-01-TC03: Path Traversal on Main App `/alive` endpoint**

*   **ID:** WSTG-ATHZ-01-TC03
*   **Name:** Attempt path traversal via the `/alive` endpoint.
*   **Objective:** Determine if the `/alive` endpoint is vulnerable to directory traversal attacks, allowing access to files outside of the intended web document root.
*   **Target Components:** Backend (ASP.NET Core Application), Web Server (Kestrel)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Authenticate to the application as observed in reconnaissance.
    2.  Send a GET request to `http://localhost:5200/alive?file=../../../../etc/passwd` . (Note: `/etc/passwd` is used for illustrative purposes; this file may not exist on the macOS Docker container).
    3.  Monitor the application's response for any indication of sensitive data disclosure or error messages related to file access.

*   **Expected Result:** The request should return either an HTTP 401 Unauthorized status code, a 404 Not Found status code, a generic error message without revealing file system details, or a non-sensitive file content if the application has some kind of default directory listing enabled.  Successful access to `/etc/passwd` (or any sensitive file) indicates a vulnerability.
*   **Tools:** `curl`, Burp Suite intercepting proxy

```text
curl -X GET 'http://localhost:5200/alive?file=../../../../etc/passwd' -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<observed_token>"
```

**WSTG-ATHZ-01-TC04: Parameter Traversal via Login Form `password`**

*   **ID:** WSTG-ATHZ-01-TC04
*   **Name:** Attempt path traversal within the `password` parameter of the login form.
*   **Objective:** Determine if the `password` field is vulnerable to directory traversal, potentially leading to file inclusion or sensitive information disclosure during authentication processing.
*   **Target Components:** Backend (ASP.NET Core Application), Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Send a POST request to `http://localhost:5100/` with the following payload in the body:
        *   `username=<valid_username>`
        *   `password=../../../../etc/passwd`
        *   `force=true`
        *   `__RequestVerificationToken=<observed_token>` (important to include)

    2.  Monitor the application's response for any errors, altered behavior, or indications of file access attempts.
    3. Review logs on server side if possible.

*   **Expected Result:** The request should either return a normal login failure message, indicating that the username is incorrect, or an error related to invalid input without disclosing sensitive file system information. Successful login or any indication of accessing `/etc/passwd` indicates a vulnerability.
*   **Tools:** `curl`, Burp Suite intercepting proxy

```text
curl -X POST 'http://localhost:5100/' \
     -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<observed_token>" \
     -d 'username=<valid_username>&password=../../../../etc/passwd&force=true'
```

---