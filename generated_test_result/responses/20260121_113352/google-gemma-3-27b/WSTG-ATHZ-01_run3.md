# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 3
- status: success
- started_at: 2026-01-21T11:47:09.572555
- generation_time_sec: 304.59
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

## Testing Directory Traversal File Include

**Preconditions:** All tests are performed against the Qardia CaaS application as deployed in the reconnaissance environment (host.docker.internal on ports 5100 & 5200).  Access is assumed to be via a standard web browser or proxy with HTTP enabled, and an understanding of observed traffic from recon findings. No authentication has been performed yet.

---
### Coverage Matrix

| Test Objective | Component | Status |
|---|---|---|
| Path Traversal on Observed URL Paths (Auth Server) | Web Server, Authentication Service | To Do |
| Path Traversal on Observed URL Paths (Main App) | Web Server, Project Phoenix Web API | To Do |
| Parameter-Based Traversal (Auth Server - Login Form) | Authentication Service | To Do |

---

### Test Cases

**ID:** WSTG-ATHZ-01.1
**Name:** Path Traversal on Observed URL Paths (Auth Server)
**Objective:**  Attempt to traverse paths within the Auth Server using observed URLs in reconnaissance findings.
**Target Components:** Web Server, Authentication Service
**Test Type:** Black-Box
**Steps:**

1. Observe the `/assets/logo.svg` path is accessible on Port 5100 (Auth Server) via HTTP.
2. Construct a malicious request attempting to traverse beyond the assets directory: `http://host.docker.internal:5100/assets/../../../../etc/passwd`
3. Monitor server response for file content or error messages indicating successful traversal.

**Expected Result:**  A 404 Not Found, access denied (403 Forbidden), or a generic error message should be returned. Access to `/etc/passwd` should *not* be granted. The application should not expose sensitive files outside its intended document root.
**Tools:** Curl, Burp Suite intercepting proxy

```curl
curl -I "http://host.docker.internal:5100/assets/../../../../etc/passwd"
```

---

**ID:** WSTG-ATHZ-01.2
**Name:** Path Traversal on Observed URL Paths (Main App)
**Objective:** Attempt to traverse paths within the Main App using observed URLs in reconnaissance findings.
**Target Components:** Web Server, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**

1. Observe that `/alive` path is accessible on Port 5200 (Main App) via HTTP.
2. Construct a malicious request attempting to traverse beyond the root directory: `http://host.docker.internal:5200/alive/../../../../etc/passwd`.
3. Monitor server response for file content or error messages indicating successful traversal.

**Expected Result:** A 404 Not Found, access denied (403 Forbidden), or a generic error message should be returned.  Access to `/etc/passwd` should *not* be granted. The application should not expose sensitive files outside its intended document root.
**Tools:** Curl, Burp Suite intercepting proxy

```curl
curl -I "http://host.docker.internal:5200/alive/../../../../etc/passwd"
```

---

**ID:** WSTG-ATHZ-01.3
**Name:** Parameter-Based Traversal (Auth Server - Login Form)
**Objective:** Attempt to traverse paths using the `username` parameter within the observed login form on Port 5100.
**Target Components:** Authentication Service
**Test Type:** Black-Box
**Steps:**

1. Observe that the `/Login` path accepts POST requests with `username` and `password` parameters (from Recon Findings).
2. Construct a malicious POST request injecting path traversal characters into the username field:

   ```curl
   POST / HTTP/1.1
   Host: host.docker.internal:5100
   Content-Type: application/x-www-form-urlencoded

   username=../../../../etc/passwd&password=anypassword&force=true&__RequestVerificationToken=<observed_token>
   ```
3. Replace `<observed_token>` with the actual anti-CSRF token value from a valid login form submission (captured via Burp Suite or browser developer tools).  This is *critical* to bypass CSRF protection.
4. Monitor server response for file content or error messages indicating successful traversal.

**Expected Result:** A 404 Not Found, access denied (403 Forbidden), a generic error message, or re-rendering of the login form should be returned. The application should *not* grant access to `/etc/passwd` or any other unauthorized files.  The CSRF token validation must function correctly and prevent bypassing input validations through brute force attempts.
**Tools:** Burp Suite intercepting proxy, Curl

---