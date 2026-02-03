# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 4
- status: success
- started_at: 2026-01-21T15:05:15.301730
- generation_time_sec: 464.85
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

## TESTING FOR REFLECTED CROSS SITE SCRIPTING - PROJECT PHOENIX

**Preconditions:** All tests will be performed against the deployed Qardia CaaS application running on `http://localhost:5100/` and `http://localhost:5200/`.  Active Directory authentication is required. The test environment reflects a single-tenant, on-premise deployment with no external network access beyond internal hospital infrastructure as defined in the Application Context document.

---
### Coverage Matrix

| Input Vector | Test Cases | Notes |
|---|---|---|
| `/Login` username field | WSTG-INPV-01-TC01, WSTG-INPV-01-TC02, WSTG-INPV-01-TC03 | Primary login form input. |
| `/Login` password field | WSTG-INPV-01-TC04  | Secondary login form input.|
| `__RequestVerificationToken` (CSRF token) | N/A | Out of scope - testing CSRF is not covered by this test plan.|

---

### Test Cases:

**WSTG-INPV-01-TC01: Reflected XSS – Login Username Field – Basic `<script>` Tag Injection**

*   **ID:** WSTG-INPV-01-TC01
*   **Name:** Reflected XSS - Login Username Field - Basic Script Tag Injection
*   **Objective:** Determine if the username field on the login page is susceptible to reflected XSS attacks using a simple `<script>` tag.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core) – specifically input handling and response generation of the `/Login` endpoint.  Trust Boundary: Application Server.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe normal login form behavior via browser access to `http://localhost:5100/`. Capture a baseline request using a proxy (e.g., Burp Suite).
    2.  Modify the captured POST request, replacing the username parameter value with `<script>alert(1)</script>`.
    3.  Submit the modified request to `http://localhost:5100/`.
    4.  Observe the response in the browser and analyze the HTML source code for the presence of the injected script tag.

*   **Expected Result:** If the `<script>` tag is rendered verbatim in the HTML source code, this indicates a reflected XSS vulnerability. A JavaScript alert box should appear in the browser if the injection is successful.
*   **Tools:** Burp Suite (or similar proxy), Web Browser.

    **Concrete Request Example (curl):**

    ```bash
    curl -X POST \
      http://localhost:5100/ \
      -d "username=<script>alert(1)</script>&password=test&force=true" \
      -H "Content-Type: application/x-www-form-urlencoded"
    ```

**WSTG-INPV-01-TC02: Reflected XSS – Login Username Field – HTML Encoding Bypass (Attempt 1)**

*   **ID:** WSTG-INPV-01-TC02
*   **Name:** Reflected XSS - Login Username Field - HTML Encoding Bypass Attempt 1
*   **Objective:** Determine if the username field is susceptible to reflected XSS attacks using HTML encoded characters.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core) – specifically input handling and response generation of the `/Login` endpoint. Trust Boundary: Application Server.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe normal login form behavior via browser access to `http://localhost:5100/`. Capture a baseline request using a proxy (e.g., Burp Suite).
    2.  Modify the captured POST request, replacing the username parameter value with `<script>alert(1)</script>` encoded as `&lt;script&gt;alert(1)&lt;/script&gt;`
    3.  Submit the modified request to `http://localhost:5100/`.
    4.  Observe the response in the browser and analyze the HTML source code for the presence of the injected script tag, despite encoding attempts.

*   **Expected Result:** If the encoded string is decoded back to `<script>alert(1)</script>` in the HTML source code, indicating a vulnerability exists where basic HTML entity encoding is ineffective. A JavaScript alert box should appear in the browser if the injection is successful.
*   **Tools:** Burp Suite (or similar proxy), Web Browser, PHP Charset Encoder or similar tool for character encoding.

    **Concrete Request Example (curl):**

    ```bash
    curl -X POST \
      http://localhost:5100/ \
      -d "username=&lt;script&gt;alert(1)&lt;/script&gt;&password=test&force=true" \
      -H "Content-Type: application/x-www-form-urlencoded"
    ```

**WSTG-INPV-01-TC03: Reflected XSS – Login Username Field - URL Encoding Bypass (Attempt 2)**

*   **ID:** WSTG-INPV-01-TC03
*   **Name:** Reflected XSS - Login Username Field - URL Encoding Bypass Attempt 2
*   **Objective:** Determine if the username field is susceptible to reflected XSS attacks using URL encoded characters.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core) – specifically input handling and response generation of the `/Login` endpoint. Trust Boundary: Application Server.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe normal login form behavior via browser access to `http://localhost:5100/`. Capture a baseline request using a proxy (e.g., Burp Suite).
    2.  Modify the captured POST request, replacing the username parameter value with `<script>alert(1)</script>` URL encoded as `%3Cscript%3Ealert(1)%3C/script%3E`
    3.  Submit the modified request to `http://localhost:5100/`.
    4.  Observe the response in the browser and analyze the HTML source code for the presence of the injected script tag, despite encoding attempts.

*   **Expected Result:** If the URL encoded string is decoded back to `<script>alert(1)</script>` in the HTML source code, indicating a vulnerability exists where basic URL entity encoding is ineffective. A JavaScript alert box should appear in the browser if the injection is successful.
*   **Tools:** Burp Suite (or similar proxy), Web Browser, PHP Charset Encoder or similar tool for character encoding.

    **Concrete Request Example (curl):**

    ```bash
    curl -X POST \
      http://localhost:5100/ \
      -d "username=%3Cscript%3Ealert(1)%3C/script%3E&password=test&force=true" \
      -H "Content-Type: application/x-www-form-urlencoded"
    ```

**WSTG-INPV-01-TC04: Reflected XSS – Login Password Field – Basic `<script>` Tag Injection**

*   **ID:** WSTG-INPV-01-TC04
*   **Name:** Reflected XSS - Login Password Field - Basic Script Tag Injection
*   **Objective:** Determine if the password field on the login page is susceptible to reflected XSS attacks using a simple `<script>` tag.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core) – specifically input handling and response generation of the `/Login` endpoint.  Trust Boundary: Application Server.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe normal login form behavior via browser access to `http://localhost:5100/`. Capture a baseline request using a proxy (e.g., Burp Suite).
    2.  Modify the captured POST request, replacing the password parameter value with `<script>alert(1)</script>`.
    3.  Submit the modified request to `http://localhost:5100/`.
    4.  Observe the response in the browser and analyze the HTML source code for the presence of the injected script tag.

*   **Expected Result:** If the `<script>` tag is rendered verbatim in the HTML source code, this indicates a reflected XSS vulnerability. A JavaScript alert box should appear in the browser if the injection is successful.
*   **Tools:** Burp Suite (or similar proxy), Web Browser.

    **Concrete Request Example (curl):**

    ```bash
    curl -X POST \
      http://localhost:5100/ \
      -d "username=test&password=<script>alert(1)</script>&force=true" \
      -H "Content-Type: application/x-www-form-urlencoded"
    ```

---
**Note:** The above test cases focus on the observed `/Login` form, as it represents a primary user input point.  Further testing would be required to enumerate all potential input vectors and assess their vulnerability status, however this is outside of the scope defined in the Application Context document. These tests are designed to be representative examples demonstrating application of the methodology.
