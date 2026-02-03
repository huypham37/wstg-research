# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 5
- status: success
- started_at: 2026-01-27T20:53:50.842122
- generation_time_sec: 458.51
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

## TESTING METHODOLOGY - Reflected Cross Site Scripting

**Preconditions:** All tests will be conducted against the deployed application as observed during reconnaissance (host: `host.docker.internal`, ports 5100 & 5200).  Authentication is required for most endpoints, so a valid AD user session will need to be established via login on port 5100.

---

### Coverage Matrix

| WSTG Entry | Test Cases Covered |
|---|---|
| WSTG-INPV-01 | TC_INPV_01, TC_INPV_02, TC_INPV_03, TC_INPV_04, TC_INPV_05 |

---

### Test Cases

**TC_INPV_01 - Login Form Username Parameter XSS Attempt (Black-Box)**

*   **ID:** TC_INPV_01
*   **Name:** Login Form Username XSS
*   **Objective:** Determine if the username parameter on the login form is vulnerable to reflected XSS.
*   **Target Components:** Auth Server (Port 5100), Frontend, Authentication Service
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe the Login Form POST request using a web proxy (e.g., Burp Suite) or browser developer tools to confirm the username parameter name (`username`). The observed URL is `http://localhost:5100/` with a POST method.
    2.  Craft a malicious payload containing a simple XSS script tag: `<script>alert(1)</script>`.
    3.  Submit this payload in the `username` parameter via the login form using Burp Suite or manually through the browser. The request should look similar to:

        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=<script>alert(1)</script>&password=test&force=true
        ```
    4.  Analyze the response HTML source code in the browser developer tools.
*   **Expected Result:** If the XSS payload is reflected in the response HTML without proper encoding, it indicates a vulnerability. A popup alert box appearing confirms successful execution of the JavaScript code. Otherwise, if the input is properly encoded/sanitized, the payload should appear as text and no Javascript execution shall occur.
*   **Tools:** Burp Suite, Browser Developer Tools

---

**TC_INPV_02 - Login Form Password Parameter XSS Attempt (Black-Box)**

*   **ID:** TC_INPV_02
*   **Name:** Login Form Password XSS
*   **Objective:** Determine if the password parameter on the login form is vulnerable to reflected XSS.
*   **Target Components:** Auth Server (Port 5100), Frontend, Authentication Service
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Observe the Login Form POST request using a web proxy or browser developer tools to confirm the password parameter name (`password`). The observed URL is `http://localhost:5100/` with a POST method.
    2.  Craft a malicious payload containing a simple XSS script tag: `<script>alert(1)</script>`.
    3.  Submit this payload in the `password` parameter via the login form using Burp Suite or manually through the browser. The request should look similar to:

        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=test&password=<script>alert(1)</script>&force=true
        ```
    4.  Analyze the response HTML source code in the browser developer tools.
*   **Expected Result:** If the XSS payload is reflected in the response HTML without proper encoding, it indicates a vulnerability. A popup alert box appearing confirms successful execution of the JavaScript code. Otherwise, if the input is properly encoded/sanitized, the payload should appear as text and no Javascript execution shall occur.
*   **Tools:** Burp Suite, Browser Developer Tools

---

**TC_INPV_03 - Auth Server `/options` Endpoint XSS Attempt (Black-Box)**

*   **ID:** TC_INPV_03
*   **Name:** `/options` endpoint XSS attempt
*   **Objective:** Determine if the `/options` endpoint is vulnerable to reflected XSS.
*   **Target Components:** Auth Server (Port 5100), Backend, Frontend.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Identify any parameters passed in requests to `/options`. Based on reconnaissance, this endpoint does not appear to accept user input directly via GET/POST but may internally use configuration data. If possible, determine how to influence the data returned by this endpoint (e.g., through server-side settings).
    2. Craft a malicious payload containing a simple XSS script tag: `<script>alert(1)</script>`. Since there is no obvious parameter, attempt to inject it in a configuration file if applicable (out of scope unless specifically allowed during the engagement).  Otherwise skip.
    3.   If injection is possible, submit this payload using Burp Suite or manually through the browser after updating the config. The request should look similar to:

        ```bash
        GET /options HTTP/1.1
        Host: localhost:5100
        (configuration file containing injected XSS)
        ```
    4.  Analyze the response HTML source code in the browser developer tools.
*   **Expected Result:** If the XSS payload is reflected in the response HTML without proper encoding, it indicates a vulnerability. A popup alert box appearing confirms successful execution of the JavaScript code. Otherwise, if the input is properly encoded/sanitized, the payload should appear as text and no Javascript execution shall occur.
*   **Tools:** Burp Suite, Browser Developer Tools

---

**TC_INPV_04 - Main App `/alive` Endpoint XSS Attempt (Black-Box)**

*   **ID:** TC_INPV_04
*   **Name:** `/alive` endpoint XSS attempt
*   **Objective:** Determine if the `/alive` endpoint is vulnerable to reflected XSS.
*   **Target Components:** Main App (Port 5200), Backend, Frontend.
*   **Test Type:** Black-Box
*   **Steps:**

    1.  Attempt a GET request to `/alive`: `http://localhost:5200/alive`. This endpoint is a health check and does not accept parameters according to reconnaissance findings. Skip the test case. If additional data could be provided through headers, attempt injection there using Burp Suite.
*   **Expected Result:** No vulnerability shall be found because there are no input vectors available in this endpoint.
*   **Tools:** Burp Suite

---

**TC_INPV_05 - Bypassing XSS Filters via Tag Attribute (Gray-Box)**

*   **ID:** TC_INPV_05
*   **Name:** Bypassing XSS Filters via Tag Attribute
*   **Objective:** Attempt to bypass potential XSS filters by injecting a malicious payload within a tag attribute.  This assumes some basic sanitization is in place, preventing direct `<script>` injection as demonstrated in TC\_INPV\_01 & 02. This test builds on the findings of those tests.
*   **Target Components:** Auth Server (Port 5100), Frontend, Authentication Service
*   **Test Type:** Gray-Box
*   **Steps:**

    1.  Based on reconnaissance, observe how user input is processed in the login form. If possible, identify if any server-side sanitization is applied to the `username` or `password` parameters.
    2. Craft a malicious payload designed to execute within a tag attribute: `" onfocus="alert(document.cookie)"`. This payload attempts to trigger JavaScript execution when an element gains focus.
    3.  Submit this payload in the `username` parameter via the login form using Burp Suite or manually through the browser. The request should look similar to:

        ```bash
        POST / HTTP/1.1
        Host: localhost:5100
        Content-Type: application/x-www-form-urlencoded

        username=" onfocus="alert(document.cookie)"&password=test&force=true
        ```
    4.  Analyze the response HTML source code in the browser developer tools. Focus on how the `username` input is rendered. Attempt to trigger the `onfocus` event (e.g., by tabbing into and out of the username field).
*   **Expected Result:** If the payload executes, displaying an alert box with the document cookie, it indicates a vulnerability. This suggests that the XSS filter does not adequately sanitize input within tag attributes. Otherwise, if the payload is properly encoded/sanitized or blocked, no Javascript execution shall occur and the payload will be rendered as text.
*   **Tools:** Burp Suite, Browser Developer Tools, [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet)

---
