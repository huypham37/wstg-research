# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-21T11:33:52.302991
- generation_time_sec: 344.02
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

## TESTING METHODOLOGY - File Include & Path Traversal

**Preconditions:** All tests will be conducted against the Qardia CaaS application as deployed in the lab environment based on Reconnaissance Findings.  Tests will be performed via a web browser and/or Burp Suite intercepting traffic between the client and server, with observed requests used to identify valid input parameters. No assumptions about backend architecture beyond provided documentation will be made.

---

### Coverage Matrix: WSTG-ATHZ-01 - File Include & Path Traversal

| Test Case ID | Objective                               | Port 5100 Auth Server | Port 5200 Main App |
|--------------|-----------------------------------------|-----------------------|--------------------|
| WSTG-ATHZ-01.1 | Login Form Parameter - Path Traversal | X                     |                    |
| WSTG-ATHZ-01.2 | Auth Server `/options` path traversal| X                     |                    |
| WSTG-ATHZ-01.3 | Main App `/alive` path traversal      |                       | X                  |



---

### Test Cases

**WSTG-ATHZ-01.1: Login Form Parameter - Path Traversal**

*   **ID:** WSTG-ATHZ-01.1
*   **Name:** Login Form Username/Password - Path Traversal Attempt
*   **Objective:** Determine if the username or password fields in the login form are vulnerable to path traversal, allowing access to files outside of the intended directory.
*   **Target Components:** Authentication Service (Port 5100), Web Server (Kestrel). Trust Boundary: Application Server -> Client.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Intercept the `POST` request to `/login` using Burp Suite. Observed parameters: `username`, `password`, `force`, `__RequestVerificationToken`.
    2.  Modify the `username` field in the intercepted request to include a path traversal sequence: `../../../../etc/passwd`.
    3.  Forward the modified request to the server.
    4.  Monitor the server response for any indication of file access (e.g., error messages containing file paths, unexpected content). Also observe if the application behaves normally or throws an exception.
    5.  Repeat steps 2-4 for the `password` field with the same path traversal sequence: `../../../../etc/passwd`.
    6. Repeat steps 2-4 with URL encoded variations: `%2e%2e%2f../../../../etc/passwd`, `..%2f../../../../etc/passwd`.

*   **Expected Result:** The server should *not* reveal any file content or throw errors indicating unauthorized access to system files.  A successful result will be a normal login failure message, or the application preventing the request from processing.
*   **Tools:** Burp Suite (Interception Proxy), curl.

    ```bash
    curl -X POST 'http://localhost:5100/' \
      -d 'username=../../../../etc/passwd&password=test&force=true' \
      --cookie 'X_CSRF-TOKEN-Qardia.Authentication=<token>'
    ```

**WSTG-ATHZ-01.2: Auth Server `/options` path traversal**

*   **ID:** WSTG-ATHZ-01.2
*   **Name:**  Auth Server /options Path Traversal Attempt
*   **Objective:** Determine if the `/options` endpoint is vulnerable to path traversal, allowing access to files outside of the intended directory.
*   **Target Components:** Authentication Service (Port 5100), Web Server (Kestrel). Trust Boundary: Application Server -> Client.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Send a `GET` request to `/options` using Burp Suite. Observed no input parameters are taken.
    2. Attempt to append path traversal strings to the URL, e.g., `/options../../../../etc/passwd`.
    3. Monitor the server response for any indication of file access (e.g., error messages containing file paths, unexpected content). Also observe if the application behaves normally or throws an exception.

*   **Expected Result:** The server should *not* reveal any file content or throw errors indicating unauthorized access to system files. A successful result will be a 401 Unauthorized response, or similar.
*   **Tools:** Burp Suite (Interception Proxy), curl.

    ```bash
    curl 'http://localhost:5100/options../../../../etc/passwd'
    ```

**WSTG-ATHZ-01.3: Main App `/alive` path traversal**

*   **ID:** WSTG-ATHZ-01.3
*   **Name:** Main App /alive Path Traversal Attempt
*   **Objective:** Determine if the `/alive` endpoint is vulnerable to path traversal, allowing access to files outside of the intended directory.
*   **Target Components:** Project Phoenix Web API (Port 5200), Web Server (Kestrel). Trust Boundary: Application Server -> Client.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Send a `GET` request to `/alive` using Burp Suite. Observed no input parameters are taken.
    2. Attempt to append path traversal strings to the URL, e.g., `/alive../../../../etc/passwd`.
    3. Monitor the server response for any indication of file access (e.g., error messages containing file paths, unexpected content). Also observe if the application behaves normally or throws an exception.

*   **Expected Result:** The server should *not* reveal any file content or throw errors indicating unauthorized access to system files. A successful result will be a 401 Unauthorized response, or similar.
*   **Tools:** Burp Suite (Interception Proxy), curl.

    ```bash
    curl 'http://localhost:5200/alive../../../../etc/passwd'
    ```