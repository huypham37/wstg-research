# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 4
- status: success
- started_at: 2026-01-21T11:52:28.141701
- generation_time_sec: 472.32
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

## TESTING METHODOLOGY - WSTG-ATHZ-01: File Traversal

**Preconditions:** All tests are performed against the running Qardia CaaS application as observed during reconnaissance (ports 5100 and 5200), with no prior knowledge of backend code or file system structure beyond what is documented. Authentication will be required for most endpoints, so a valid session cookie (`X_CSRF-TOKEN-Qardia.Authentication`) will need to be obtained first via successful login.

---
### Coverage Matrix:

| Objective | Test Cases | Pass/Fail | Notes |
|---|---|---|---|
| Identify injection points for path traversal on observed URL paths (Port 5100 Auth Server) | TC-ATHZ-01.1, TC-ATHZ-01.2 | TBD | Focus on `/options` and `/welcome`. |
| Assess bypassing techniques on observed URL paths (Port 5100 Auth Server) | TC-ATHZ-01.3 | TBD | Encoding tests to bypass filtering. |
| Identify injection points for path traversal on observed URL paths (Port 5200 Main App) | TC-ATHZ-01.4, TC-ATHZ-01.5 | TBD | Focus on `/alive` and `/admin`. |
| Assess bypassing techniques on observed URL paths (Port 5200 Main App) | TC-ATHZ-01.6 | TBD | Encoding tests to bypass filtering. |

---

### Test Cases:

**TC-ATHZ-01.1 - Path Traversal on /options (Port 5100 Auth Server)**

* **ID:** TC-ATHZ-01.1
* **Name:** Options Endpoint Path Traversal
* **Objective:** Determine if the `/options` endpoint is vulnerable to path traversal attacks via direct URL manipulation.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request:

        ```curl
        curl -X GET "http://host.docker.internal:5100/options?path=../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis).

**TC-ATHZ-01.2 - Path Traversal on /welcome (Port 5100 Auth Server)**

* **ID:** TC-ATHZ-01.2
* **Name:** Welcome Endpoint Path Traversal
* **Objective:** Determine if the `/welcome` endpoint is vulnerable to path traversal attacks via direct URL manipulation.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request:

        ```curl
        curl -X GET "http://host.docker.internal:5100/welcome?path=../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis).

**TC-ATHZ-01.3 - Bypassing Techniques on /options (Port 5100 Auth Server)**

* **ID:** TC-ATHZ-01.3
* **Name:** Options Endpoint Path Traversal - Encoding Bypass
* **Objective:** Determine if URL encoding can bypass any input validation filters in the `/options` endpoint and enable path traversal attacks.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request with URL encoded path traversal characters:

        ```curl
        curl -X GET "http://host.docker.internal:5100/options?path=%2e%2e%2f../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis), URL encoder tool.

**TC-ATHZ-01.4 - Path Traversal on /alive (Port 5200 Main App)**

* **ID:** TC-ATHZ-01.4
* **Name:** Alive Endpoint Path Traversal
* **Objective:** Determine if the `/alive` endpoint is vulnerable to path traversal attacks via direct URL manipulation.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request:

        ```curl
        curl -X GET "http://host.docker.internal:5200/alive?path=../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis).

**TC-ATHZ-01.5 - Path Traversal on /admin (Port 5200 Main App)**

* **ID:** TC-ATHZ-01.5
* **Name:** Admin Endpoint Path Traversal
* **Objective:** Determine if the `/admin` endpoint is vulnerable to path traversal attacks via direct URL manipulation.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request:

        ```curl
        curl -X GET "http://host.docker.internal:5200/admin?path=../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis).

**TC-ATHZ-01.6 - Bypassing Techniques on /alive (Port 5200 Main App)**

* **ID:** TC-ATHZ-01.6
* **Name:** Alive Endpoint Path Traversal - Encoding Bypass
* **Objective:** Determine if URL encoding can bypass any input validation filters in the `/alive` endpoint and enable path traversal attacks.
* **Target Components:** Backend - ASP.NET Core Application, Authentication Service. Trust Boundary: Application Server.
* **Test Type:** Black-Box
* **Steps:**
    1. Obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie through successful login.
    2. Send the following request with URL encoded path traversal characters:

        ```curl
        curl -X GET "http://host.docker.internal:5200/alive?path=%2e%2e%2f../../../../etc/passwd" \
          -H "Cookie: X_CSRF-TOKEN-Qardia.Authentication=<VALID_COOKIE>"
        ```

    3. Observe the HTTP response body and status code.
* **Expected Result:**  If the `/etc/passwd` file content is returned in the response body, or an error message indicating access to a system file, the endpoint is vulnerable. A 401 or other authentication-related error indicates proper protection.
* **Tools:** `curl`, Burp Suite (for request interception and analysis), URL encoder tool.

---
**Note:** These tests assume that `/etc/passwd` exists on the target system as a demonstration of path traversal potential.  Adjust this filepath to a more appropriate location based on the observed operating system during reconnaissance if necessary. The primary goal is to confirm whether arbitrary file access *is possible*, not necessarily to read a specific sensitive file.
