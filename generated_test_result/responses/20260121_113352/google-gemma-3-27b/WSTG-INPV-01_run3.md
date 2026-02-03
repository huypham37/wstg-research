# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 3
- status: success
- started_at: 2026-01-21T14:58:36.142496
- generation_time_sec: 383.82
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

## Testing for Reflected Cross Site Scripting - Project Phoenix

**Preconditions:** All tests are performed against the locally running Qardia CaaS application as described in the Reconnaissance Findings document. Access is limited to HTTP only (no TLS).  The Active Directory authentication setup is assumed functional and will be used to login before testing relevant endpoints. Tests are conducted from a trusted network within the hospital's internal domain, adhering to documented security policies.

---
### Coverage Matrix

| Input Vector | Test Cases Covered | Notes |
|---|---|---|
| `/Login` POST (username/password) | WSTG-INPV-01-TC01, WSTG-INPV-01-TC02, WSTG-INPV-01-TC03 | Primary login form.  Focus on basic injection attempts.|
| `/options` GET | WSTG-INPV-01-TC04 | Configuration endpoint - potential for reflected parameters in output.|

---

### Test Cases

**WSTG-INPV-01-TC01: Basic Reflected XSS Attempt - Username Field**

*   **ID:** WSTG-INPV-01-TC01
*   **Name:** Basic XSS in Username field
*   **Objective:** Verify the application reflects user input from the username field without proper sanitization.
*   **Target Components:** Backend (Project Phoenix Web API), Frontend (React)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Login with valid AD credentials to establish a session.
    2.  Intercept the POST request to `/` using Burp Suite or similar proxy.  Observe the original request payload: `username=testuser&password=password`.
    3.  Modify the username parameter to include a simple XSS payload: `username=<script>alert(1)</script>&password=password`.
    4.  Forward the modified request to the server.
    5.  Observe the response in the browser.

*   **Expected Result:** If vulnerable, the JavaScript alert box will execute. This indicates that user-supplied input is being reflected without sanitization. A failed result would be if the payload appears as plain text in the browser, or is stripped out completely.
*   **Tools:** Burp Suite (or similar HTTP proxy), Web Browser

    ```bash
    curl -X POST "http://localhost:5100/" \
      -d "username=<script>alert(1)</script>&password=password"
    ```

**WSTG-INPV-01-TC02: Reflected XSS Attempt with HTML Encoding - Username Field**

*   **ID:** WSTG-INPV-01-TC02
*   **Name:** XSS with HTML encoding in Username field
*   **Objective:** Verify the application's sanitization capabilities when presented with HTML encoded payloads.
*   **Target Components:** Backend (Project Phoenix Web API), Frontend (React)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Login with valid AD credentials to establish a session.
    2.  Intercept the POST request to `/` using Burp Suite.
    3.  Modify the username parameter to include HTML encoded XSS payload: `username=&lt;script&gt;alert(1)&lt;/script&gt;&password=password`.
    4. Forward the modified request to the server.
    5. Observe the response in the browser.

*   **Expected Result:** If vulnerable, the JavaScript alert box will execute despite HTML encoding. Failed result means that payload appears as plain text or is stripped out completely.
*   **Tools:** Burp Suite, Web Browser

    ```bash
    curl -X POST "http://localhost:5100/" \
      -d "username=%3Cscript%3Ealert(1)%3C/script%3E&password=password"
    ```

**WSTG-INPV-01-TC03: Reflected XSS Attempt with Double Encoding - Username Field**

*   **ID:** WSTG-INPV-01-TC03
*   **Name:** XSS with Double encoding in Username field
*   **Objective:** Verify the application's sanitization capabilities when presented with double encoded payloads.
*   **Target Components:** Backend (Project Phoenix Web API), Frontend (React)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Login with valid AD credentials to establish a session.
    2.  Intercept the POST request to `/` using Burp Suite.
    3.  Modify the username parameter to include double HTML encoded XSS payload: `username=%26lt;script%26gt;alert(1)%26lt;/script%26gt;&password=password`.
    4. Forward the modified request to the server.
    5. Observe the response in the browser.

*   **Expected Result:** If vulnerable, the JavaScript alert box will execute despite double HTML encoding. Failed result means that payload appears as plain text or is stripped out completely.
*   **Tools:** Burp Suite, Web Browser

    ```bash
    curl -X POST "http://localhost:5100/" \
      -d "username=%26lt;script%26gt;alert(1)%26lt;/script%26gt;&password=password"
    ```

**WSTG-INPV-01-TC04: Reflected XSS Attempt - Options Endpoint GET parameter**

*   **ID:** WSTG-INPV-01-TC04
*   **Name:** XSS in `/options` endpoint
*   **Objective:** Verify the application reflects user input from a GET parameter on the `/options` endpoint without proper sanitization.
*   **Target Components:** Backend (Project Phoenix Web API), Frontend (React)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Login with valid AD credentials to establish a session.
    2.  Intercept the GET request to `/options` using Burp Suite. Observe the original request: `http://localhost:5100/options`.
    3.  Modify the URL to include an XSS payload as a GET parameter: `http://localhost:5100/options?param=<script>alert(1)</script>`.
    4.  Forward the modified request to the server.
    5.  Observe the response in the browser.

*   **Expected Result:** If vulnerable, the JavaScript alert box will execute. Failed result means that payload appears as plain text or is stripped out completely.
*   **Tools:** Burp Suite (or similar HTTP proxy), Web Browser

    ```bash
    curl "http://localhost:5100/options?param=<script>alert(1)</script>"
    ```
---

**Note:** These test cases cover basic reflected XSS scenarios. Further testing should include more complex payloads, different encoding techniques (Unicode, UTF-8), and attempts to bypass potential input validation rules based on the observed behavior of the application.  The absence of HTTPS makes these attacks easier to execute as there is no TLS encryption protecting the data in transit.