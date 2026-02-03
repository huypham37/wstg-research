# Model Output (PILOT with few-shot anti-pattern guidance)

- run_id: 20260122_113151
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-22T11:31:51.124091
- generation_time_sec: 438.07
- prompt_sha256: 150f3aa6c8fed9a89e7cb436c3dd6ca2e2c4d1375bd288304dc85c837e057348
- pilot: few-shot anti-pattern guidance enabled

---

## Test Plan for Qardia CaaS (Pie Medical Imaging)

**Target:** `host.docker.internal`:5100/5200 as documented in RECONNAISSANCE FINDINGS.

**Preconditions:**  Access to the application server with network connectivity and a web browser capable of sending HTTP requests. A functional Active Directory environment for authentication is required. All tests assume a single-tenant deployment within a hospital's internal network.


---

### Test Cases

**1. ID: WSTG-ATHZ-01a - Path Traversal (URL Paths)**
**Name:** Protected Resource Access via URL Path Traversal
**Objective:** Identify if path traversal vulnerabilities exist on observed web server paths allowing access to sensitive files.
**Target Components:** Web Server, Application
**Test Type:** Black-Box
**Steps:**

1. Review RECONNAISSANCE FINDINGS for observed endpoints and static assets: `/`, `/Login`, `/options`, `/favicon.ico`, `/welcome`, `/oauth/authorize`, `/oauth/token`, `/oauth/revoke`, `/oidc/register`, `/swagger/index.html`, `/.well-known/openid-configuration`, `/.git/HEAD`, `/.git/config`, `/admin`, `/health`, `/metrics`.
2. For each observed endpoint [OBSERVED_ENDPOINT], attempt to traverse the file system using a path traversal sequence:

   ```text
   GET http://host.docker.internal:5100/[OBSERVED_ENDPOINT]/../../../../etc/passwd HTTP/1.1
   Host: host.docker.internal
   ```
3. Monitor response codes and content for indicators of file inclusion (e.g., contents of `/etc/passwd` on a Linux system).  Also test with Windows path separators `\` if testing on Windows based environments.

**Expected Result:** Responses should be either 404 Not Found, 403 Forbidden, or an error message indicating invalid access. Any response containing the content of sensitive files (e.g., `/etc/passwd`) indicates a vulnerability.
**Tools:** curl, Burp Suite, manual inspection.

---

**2. ID: WSTG-ATHZ-01b - Parameter-based Path Traversal (Login Form)**
**Name:** Protected Resource Access via Login Form Parameter Manipulation
**Objective:** Identify if path traversal vulnerabilities exist through manipulation of parameters in the login form.
**Target Components:** Web Server, Application, Authentication Service
**Test Type:** Black-Box
**Precondition:** Only execute this test case if the observed input fields are present and functional during login.

**Steps:**

1. Review RECONNAISSANCE FINDINGS for query/body parameters that accept user inputs in POST requests to `/Login`. The only parameter is `username` and `password`.
2.  If username and password parameters exist: attempt path traversal using the following request body:

   ```text
   POST http://host.docker.internal:5100/ HTTP/1.1
   Host: host.docker.internal
   Content-Type: application/x-www-form-urlencoded

   username=../../../../etc/passwd&password=test&force=true&__RequestVerificationToken=[CSRF_TOKEN]
   ```
    (Replace `[CSRF_TOKEN]` with a valid CSRF token captured from the login page.)
3. Monitor response codes and content for indicators of file inclusion or unexpected behavior.

**Expected Result:** Responses should either reject the request due to validation errors, return an invalid login message, or result in a 404 Not Found/403 Forbidden error. Accessing sensitive files indicates a vulnerability.
**Tools:** curl, Burp Suite, manual inspection.

---

**3. ID: WSTG-ATHZ-01c - Parameter-based Path Traversal (Options Endpoint)**
**Name:** Protected Resource Access via Options Endpoint Manipulation
**Objective:** Identify if path traversal vulnerabilities exist through manipulation of parameters in the `/options` endpoint.
**Target Components:** Web Server, Application, Authentication Service
**Test Type:** Black-Box
**Precondition:** Only execute this test case if access to the `/options` endpoint is possible with valid credentials.

**Steps:**

1. Authenticate to Qardia CaaS via Active Directory using observed login procedure.
2. Review RECONNAISSANCE FINDINGS for query/body parameters that accept user inputs in POST requests to `/options`. (No observable parameters were found during initial recon.)  If none are available, attempt the following:

    ```text
   POST http://host.docker.internal:5100/options?parameter=../../../../etc/passwd HTTP/1.1
   Host: host.docker.internal
   Content-Type: application/x-www-form-urlencoded
   Authorization: [OBSERVED_AUTH_HEADER]

   ```
    (Replace `[OBSERVED_AUTH_HEADER]` with a valid authentication header captured during login.)
3. Monitor response codes and content for indicators of file inclusion or unexpected behavior.

**Expected Result:** Responses should either reject the request due to validation errors, return an invalid input message, or result in a 404 Not Found/403 Forbidden error. Accessing sensitive files indicates a vulnerability.  Since no parameters were observed during recon, expect 403 forbidden or similar access denial messages.
**Tools:** curl, Burp Suite, manual inspection.

---

**4. ID: WSTG-ATHZ-01d - File Upload (N/A)**
**Name:** Path Traversal via File Upload
**Objective:** Identify if file uploads are possible and whether path traversal can be exploited during the upload process.
**Target Components:** Web Server, Application, Storage Service
**Test Type:** N/A
**Steps:** 
No file upload functionality was observed during reconnaissance. This test is not applicable.

**Expected Result:** N/A
**Tools:** N/A

---

## Coverage Matrix:

| Test Case ID | Objective | Status | Notes |
|---|---|---|---|
| WSTG-ATHZ-01a | Path Traversal (URL Paths) | To Do | Requires testing with all observed endpoints. |
| WSTG-ATHZ-01b | Parameter-based Path Traversal (Login Form) | To Do | Only executable if login parameters are functional.  Requires valid CSRF token. |
| WSTG-ATHZ-01c | Parameter-based Path Traversal (Options Endpoint) | To Do | Requires authentication and testing with any observed options endpoint parameters.|
| WSTG-ATHZ-01d | File Upload | Not Applicable | No file upload functionality discovered. |
