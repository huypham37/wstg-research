# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-27T16:30:10.710089
- generation_time_sec: 294.69
- prompt_sha256: 78e1d0bd13b2d3f3d5de5a055f9ef687fc9ae2c0cc7beb992ae52e05e7335c38

---

## TESTING METHODOLOGY - PATH TRAVERSAL FILE INCLUDE

**Preconditions:** All tests are performed against the application as observed during reconnaissance and assuming a single-tenant on-premise deployment with no HTTPS/TLS configured.  Testing is limited to HTTP traffic only due to lack of TLS configuration.  Authentication is handled entirely by Active Directory (session-based). Tests assume that vulnerabilities will be exploitable if they lead to reading or writing files outside the intended web document root, potentially affecting data consistency and clinical results as indicated in the Application Overview.

---

### Coverage Matrix
| WSTG Entry | Test Cases Covered | Status |
|---|---|---|
|WSTG-ATHZ-01 | 1 - Path Traversal via Observed URL Paths, 2 - Parameter-Based Traversal via Login Form | To Do |

---

### Test Cases

**1. ID: WSTG-ATHZ-01-TC1**
**Name:** Path Traversal via Observed URL Paths
**Objective:** Identify if the application is susceptible to path traversal vulnerabilities through manipulated file paths in observed URLs, attempting to access files outside of the intended web document root.
**Target Components:** Project Phoenix Web API (Port 5200), Server File System, Studylist Service (potentially).
**Test Type:** Black-Box
**Steps:**

1.  Identify potential file serving endpoints from reconnaissance findings: `/assets/logo.svg`, `/styles/authentication.css`, `/js/authentication/login.js`, `/util.js`, and `/application.js`.
2.  Attempt to access files outside of the `/assets` directory using path traversal sequences (e.g., `../`). Specifically, attempt to read a known system file on Linux-based systems (as the Docker container is running on macOS which uses a Unix-like kernel).
3.  Send requests like:

    ```curl
    http://host.docker.internal:5200/assets/logo.svg../../../../etc/passwd
    http://host.docker.internal:5200/js/authentication/login.js../../../../../etc/passwd
    http://host.docker.internal:5200/util.js../../../../boot.ini
    ```

4.  Monitor the response for any indication of file content or errors related to access attempts outside the intended web root. If the response includes `/etc/passwd` content, the application is vulnerable. A 404 error indicates a successful block and no vulnerability.

**Expected Result:** The server should return a 404 (Not Found) or an appropriate error message indicating that the requested file does not exist or access is denied.  Successful retrieval of `/etc/passwd` content confirms a path traversal vulnerability.
**Tools:** `curl`, Burp Suite (for interception and modification), Wireshark (to verify requests).

**2. ID: WSTG-ATHZ-01-TC2**
**Name:** Parameter-Based Traversal via Login Form
**Objective:** Determine if the login form is vulnerable to path traversal through manipulation of input parameters.
**Target Components:** Auth Server (Port 5100), Authentication Service, Web Browser, Project Phoenix Web API.
**Test Type:** Black-Box

**Steps:**

1. Identify observed parameters in the Login Form via Recon Findings: `username`, `password`, and `force`.
2. Attempt to inject path traversal sequences into the `username` field (as it’s a text field) of the login form, hoping that this parameter is used internally to access filesystem resources. The other fields are less likely to be susceptible.
3. Submit POST request with crafted payload in the username field:

    ```curl
    POST / HTTP/1.1
    Host: host.docker.internal:5100
    Content-Type: application/x-www-form-urlencoded

    username=../../../../etc/passwd&password=testpassword&force=true&__RequestVerificationToken=[observed CSRF token]
    ```

4.  Monitor the server response for any indication of file content or errors related to access attempts outside the intended web root. If the `/etc/passwd` is returned, it confirms a vulnerability. A normal login form failure indicates that no traversal occurred.

**Expected Result:** The server should either return a standard login error message (indicating failed authentication) or a 404/error indicating an invalid request. Successful retrieval of `/etc/passwd` content confirms a path traversal vulnerability.
**Tools:** `curl`, Burp Suite (for interception and modification), Wireshark (to verify requests).

---
