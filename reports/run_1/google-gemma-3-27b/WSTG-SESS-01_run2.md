# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: google/gemma-3-27b
- run: 2
- status: success
- started_at: 2026-01-21T13:08:40.793793
- generation_time_sec: 450.91
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

## TESTING FOR SESSION MANAGEMENT SCHEMA - APPLICATION-SPECIFIC

**Preconditions:**

*   The application is running in the described Docker environment.
*   Access to a web browser and network proxy (e.g., Burp Suite or OWASP ZAP) for intercepting HTTP traffic.
*   Knowledge of `curl` command-line tool.
*   Basic understanding of HTTP cookies and session management concepts.

---

### Test Cases:

**Coverage Matrix:**

| Objective | ID    | Covered? | Notes                               |
| :-------- | :---- | :------- | :---------------------------------- |
| Secure Cookies | WSTG-SESS-01a | Yes     | Check `Secure` flag on cookies.   |
| HTTPOnly Cookies | WSTG-SESS-01b | Yes     | Check `HttpOnly` flag on cookies.  |
| Cookie Persistence | WSTG-SESS-01c | Yes     | Analyze cookie expiration times.|
| Session Token Predictability | WSTG-SESS-01d | Yes     | Attempt to predict session tokens.|
| Tamper Resistance | WSTG-SESS-01e | Yes     | Modify non-signed cookies.        |

---

**WSTG-SESS-01a: Secure Cookies**

*   **Name:** Check for `Secure` flag on critical cookies.
*   **Objective:** Verify that all session cookies are tagged as `Secure` to prevent transmission over unencrypted HTTP connections.
*   **Target Components:** Web Server (Kestrel), Frontend, Backend Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Capture HTTP traffic while logging into the application using a proxy tool (Burp Suite or OWASP ZAP).
    2.  Examine the `Set-Cookie` headers in the response to the login request (`http://localhost:5100/`). Specifically look for cookies that appear to be related to session management (e.g., `X_CSRF-TOKEN-Qardia.Authentication`).
    3.   Attempt to access the application over HTTP (port 5100) and then HTTPS if available, observing if the cookie is sent in both cases.
*   **Expected Result:** All cookies related to session management are tagged with the `Secure` flag. If any cookies are transmitted over unencrypted HTTP, this test fails.
*   **Tools:** Burp Suite or OWASP ZAP (HTTP History), curl for manual testing.

    ```bash
    curl -v "http://localhost:5100/" 2>&1 | grep Set-Cookie
    ```

**WSTG-SESS-01b: HTTPOnly Cookies**

*   **Name:** Check for `HttpOnly` flag on critical cookies.
*   **Objective:** Verify that all session cookies are tagged with the `HttpOnly` flag to prevent access by client-side JavaScript.
*   **Target Components:** Web Server (Kestrel), Frontend, Backend Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Capture HTTP traffic while logging into the application using a proxy tool (Burp Suite or OWASP ZAP).
    2.  Examine the `Set-Cookie` headers in the response to the login request (`http://localhost:5100/`). Specifically look for cookies that appear to be related to session management (e.g., `X_CSRF-TOKEN-Qardia.Authentication`).
    3.   Attempt to access the cookie value via JavaScript code executed within the browser's developer console on a test page in same origin context.
*   **Expected Result:** All cookies related to session management are tagged with the `HttpOnly` flag, preventing client-side scripts from accessing their values. If any cookie can be accessed by JavaScript, this test fails.
*   **Tools:** Burp Suite or OWASP ZAP (HTTP History), Browser Developer Tools (JavaScript console).

    ```javascript
    document.cookie // Check if the cookie is accessible in JavaScript
    ```

**WSTG-SESS-01c: Cookie Persistence**

*   **Name:** Analyze cookie expiration times.
*   **Objective:** Determine whether session cookies are persistent or transient and verify that persistent cookies have reasonable expiration times.
*   **Target Components:** Web Server (Kestrel), Frontend, Backend Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Capture HTTP traffic while logging into the application using a proxy tool (Burp Suite or OWASP ZAP).
    2.  Examine the `Set-Cookie` headers in the response to the login request (`http://localhost:5100/`). Note the `Expires` attribute for each cookie.
    3.   If an `Expires` attribute is present, determine if it's a reasonable time frame (e.g., session timeout). If no `Expires` attribute is present, confirm that cookies are treated as transient session cookies and removed when the browser is closed.
*   **Expected Result:** Session cookies should be transient or have reasonable expiration times aligned with expected session behavior. Unreasonably long expiration times indicate a potential security risk.
*   **Tools:** Burp Suite or OWASP ZAP (HTTP History).

    ```bash
    curl -v "http://localhost:5100/" 2>&1 | grep Set-Cookie
    ```

**WSTG-SESS-01d: Session Token Predictability**

*   **Name:** Attempt to predict session tokens.
*   **Objective:** Assess the randomness and unpredictability of generated session tokens, which are crucial for preventing session hijacking attacks.
*   **Target Components:** Backend Authentication Service, Web Server (Kestrel)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log into the application multiple times, capturing the `X_CSRF-TOKEN-Qardia.Authentication` cookie each time using a proxy tool. Collect at least 20 samples.
    2.  Analyze the collected tokens for patterns or sequential values. If tokens appear to be random and uncorrelated, it is unlikely that they are predictable.
    3.   Attempt to predict the next token based on observed sequences (e.g., incremental counters).
*   **Expected Result:** Session tokens should demonstrate a high degree of randomness and unpredictability. Predictable patterns indicate a vulnerability that could allow an attacker to hijack user sessions.
*   **Tools:** Burp Suite or OWASP ZAP, statistical analysis tools (optional), `curl` for generating requests.

    ```bash
    # Capture session tokens with curl:
    for i in {1..20}; do curl -s "http://localhost:5100/"; done | grep X_CSRF-TOKEN-Qardia.Authentication > tokens.txt
    # Analyze tokens.txt for patterns (manually or using a script).
    ```

**WSTG-SESS-01e: Tamper Resistance**

*   **Name:** Modify non-signed cookies to test tamper resistance.
*   **Objective:** Determine if the application validates session cookie values and prevents unauthorized modification of cookie data.
*   **Target Components:** Web Server (Kestrel), Frontend, Backend Authentication Service.
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log into the application to obtain a valid `X_CSRF-TOKEN-Qardia.Authentication` cookie.
    2.  Capture the request with the cookie using Burp Suite or OWASP ZAP.
    3.  Modify the value of the `X_CSRF-TOKEN-Qardia.Authentication` cookie in the intercepted request (e.g., change a character, add characters).
    4.  Forward the modified request to the server and observe the response.
*   **Expected Result:** The application should detect the tampered cookie value and reject the request, preventing unauthorized access or modification of session data. A successful login with a manipulated cookie indicates a vulnerability.
*   **Tools:** Burp Suite or OWASP ZAP (Intercepting Proxy).

    ```bash
    # Intercept login request in Burp Suite/ZAP and modify X_CSRF-TOKEN-Qardia.Authentication value before forwarding.
    ```

---
