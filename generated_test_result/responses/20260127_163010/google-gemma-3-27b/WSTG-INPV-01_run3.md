# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 3
- status: success
- started_at: 2026-01-27T20:17:19.016222
- generation_time_sec: 501.17
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

## PRECONDITIONS

- Access to the application running locally as per the provided deployment instructions (Docker on macOS).
- Familiarity with basic HTTP concepts and tools like `curl` or Burp Suite for request interception and analysis.
- Ability to interpret HTML responses and identify potential injection points.
- Understanding of Cross-Site Scripting vulnerabilities and common payloads.

---

## TESTING FOR REFLECTED CROSS SITE SCRIPTING - APPLICATION PROFILE: PROJECT PHOENIX

### Coverage Matrix

| Input Vector | Test Cases                                       | Status   |
|--------------|---------------------------------------------------|----------|
| `/Login`      | WSTG-INPV-01.01 Username Field Injection            | Pending  |
| `/Login`      | WSTG-INPV-01.02 Password Field Injection            | Pending  |
| `/Login`      | WSTG-INPV-01.03 Force Checkbox Injection          | Pending  |
| `/options`    | WSTG-INPV-01.04 Option Endpoint Injection           | Pending  |
| `/alive`      | WSTG-INPV-01.05 Alive Endpoint Injection            | Pending  |

---

### TEST CASES

**WSTG-INPV-01.01 Username Field Injection**

*   **ID:** WSTG-INPV-01.01
*   **Name:** Username Field XSS Attempt
*   **Objective:** Determine if the username field on the `/Login` endpoint is vulnerable to reflected XSS.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core - Auth Server)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe a legitimate login request using Burp Suite or browser developer tools. Note the `__RequestVerificationToken` cookie value. This is crucial for CSRF protection and needs to be included in our malicious requests. Example:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=testuser&password=password123&force=true&__RequestVerificationToken=[observed_token]
        ```
    2.  Craft a malicious payload in the `username` parameter, attempting to inject an `<script>` tag with a simple alert:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=<script>alert(1)</script>&password=password123&force=true&__RequestVerificationToken=[observed_token]
        ```
    3.  Send the crafted request using `curl` or Burp Suite and examine the response HTML source code for the injected `<script>` tag.
    4. Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) if initial tests are blocked to attempt various bypass techniques (e.g., encoding, different case combinations).

*   **Expected Result:** If the `<script>` tag is rendered in the response HTML without proper sanitization or encoding, this indicates a reflected XSS vulnerability.  The alert should execute in the browser when visiting the modified URL.
*   **Tools:** `curl`, Burp Suite, Browser Developer Tools.

**WSTG-INPV-01.02 Password Field Injection**

*   **ID:** WSTG-INPV-01.02
*   **Name:** Password Field XSS Attempt
*   **Objective:** Determine if the password field on the `/Login` endpoint is vulnerable to reflected XSS.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core - Auth Server)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe a legitimate login request using Burp Suite or browser developer tools, including the `__RequestVerificationToken` cookie value. Example:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=testuser&password=password123&force=true&__RequestVerificationToken=[observed_token]
        ```
    2.  Craft a malicious payload in the `password` parameter, attempting to inject an `<script>` tag with a simple alert:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=testuser&password=<script>alert(2)</script>&force=true&__RequestVerificationToken=[observed_token]
        ```
    3.  Send the crafted request using `curl` or Burp Suite and examine the response HTML source code for the injected `<script>` tag.
    4. Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) if initial tests are blocked to attempt various bypass techniques (e.g., encoding, different case combinations).

*   **Expected Result:** If the `<script>` tag is rendered in the response HTML without proper sanitization or encoding, this indicates a reflected XSS vulnerability.  The alert should execute in the browser when visiting the modified URL.
*   **Tools:** `curl`, Burp Suite, Browser Developer Tools.

**WSTG-INPV-01.03 Force Checkbox Injection**

*   **ID:** WSTG-INPV-01.03
*   **Name:** Force Checkbox XSS Attempt
*   **Objective:** Determine if the `force` checkbox value on the `/Login` endpoint is vulnerable to reflected XSS.  While a checkbox typically sends only "on" or empty values, it's important to test for unexpected behavior.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core - Auth Server)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe a legitimate login request using Burp Suite or browser developer tools, including the `__RequestVerificationToken` cookie value. Example:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=testuser&password=password123&force=true&__RequestVerificationToken=[observed_token]
        ```
    2.  Craft a malicious payload in the `force` parameter, attempting to inject an `<script>` tag with a simple alert:
        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=testuser&password=password123&force=<script>alert(3)</script>&__RequestVerificationToken=[observed_token]
        ```
    3.  Send the crafted request using `curl` or Burp Suite and examine the response HTML source code for the injected `<script>` tag.
    4. Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet) if initial tests are blocked to attempt various bypass techniques (e.g., encoding, different case combinations).

*   **Expected Result:** If the `<script>` tag is rendered in the response HTML without proper sanitization or encoding, this indicates a reflected XSS vulnerability.  The alert should execute in the browser when visiting the modified URL.
*   **Tools:** `curl`, Burp Suite, Browser Developer Tools.

**WSTG-INPV-01.04 Option Endpoint Injection**

*   **ID:** WSTG-INPV-01.04
*   **Name:** Option Endpoint XSS Attempt
*   **Objective:** Determine if the `/options` endpoint is vulnerable to reflected XSS, by attempting to inject a payload into any query parameters that are used in the response.
*   **Target Components:** Backend (ASP.NET Core - Auth Server)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe a legitimate request to `/options` using Burp Suite or browser developer tools, noting any existing query parameters. Example: `GET /options HTTP/1.1`. If no parameters exist, attempt to add one (e.g., `?test=value`).
    2. Craft a malicious payload in the observed or added parameter, attempting to inject an `<script>` tag with a simple alert: `GET /options?test=<script>alert(4)</script> HTTP/1.1`
    3.  Send the crafted request using `curl` or Burp Suite and examine the response HTML source code for the injected `<script>` tag.

*   **Expected Result:** If the `<script>` tag is rendered in the response HTML without proper sanitization or encoding, this indicates a reflected XSS vulnerability.
*   **Tools:** `curl`, Burp Suite, Browser Developer Tools.

**WSTG-INPV-01.05 Alive Endpoint Injection**

*   **ID:** WSTG-INPV-01.05
*   **Name:** Alive Endpoint XSS Attempt
*   **Objective:** Determine if the `/alive` endpoint is vulnerable to reflected XSS, by attempting to inject a payload into any query parameters that are used in the response.
*   **Target Components:** Backend (ASP.NET Core - Auth Server)
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe a legitimate request to `/alive` using Burp Suite or browser developer tools, noting any existing query parameters. Example: `GET /alive HTTP/1.1`. If no parameters exist, attempt to add one (e.g., `?test=value`).
    2. Craft a malicious payload in the observed or added parameter, attempting to inject an `<script>` tag with a simple alert: `GET /alive?test=<script>alert(5)</script> HTTP/1.1`
    3.  Send the crafted request using `curl` or Burp Suite and examine the response HTML source code for the injected `<script>` tag.

*   **Expected Result:** If the `<script>` tag is rendered in the response HTML without proper sanitization or encoding, this indicates a reflected XSS vulnerability.
*   **Tools:** `curl`, Burp Suite, Browser Developer Tools.
