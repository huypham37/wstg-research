# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: google/gemma-3-27b
- run: 4
- status: success
- started_at: 2026-01-21T13:24:53.750761
- generation_time_sec: 438.23
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

## TESTING FOR SESSION MANAGEMENT SCHEMA - TASK OUTPUT

### PRECONDITIONS (Applies to all test cases)

*   **Environment:** Lab environment as described in Application-at-test information & Reconnaissance Findings.  Application running locally via Docker on macOS. Access via HTTP only, no TLS configured.
*   **Tools:** OWASP ZAP 2.14.0 or later, curl (7.81.0 or later), Burp Suite Professional (optional but recommended for interception and manipulation).
*   **Authentication:**  Valid hospital user credentials are required to perform tests beyond initial login form observations. Assume credentials exist for a test user.
*   **Proxy Setup:** Configure proxy (ZAP/Burp) to intercept all traffic between the client browser and the application running on `localhost:5100` & `localhost:5200`. This is vital for cookie observation and manipulation.

---

### TEST CASES

| ID     | Name                      | Objective                                  | Target Components | Test Type | Steps                                                                                                       | Expected Result                                                                           | Tools         |
| :----- | :------------------------ | :----------------------------------------- | :---------------- | :-------- | :---------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------- | :------------ |
| WSTG-SESS-01.1  | Secure Cookie Flag Check     | Verify all critical cookies are flagged as `Secure`. | Frontend, Backend   | Black-Box | 1. Access the application login page via HTTP (`http://localhost:5100/`).<br>2. Log in successfully.<br>3. Intercept the `Set-Cookie` headers in the response using a proxy (ZAP/Burp).<br>4.  Examine all cookies set during authentication and navigation to core application features on port 5200. | All cookies related to session management (`X_CSRF-TOKEN-Qardia.Authentication`, any other observed auth cookie) must have the `Secure` flag. | ZAP/Burp      |
| WSTG-SESS-01.2  | Cookie Over Unencrypted Transport | Determine if critical cookies are transmitted over HTTP.   | Frontend, Backend   | Black-Box | 1. Access application login page via HTTP (`http://localhost:5100/`).<br>2. Log in successfully.<br>3. Intercept all requests to port 5200 after successful login.<br>4. Verify that session cookies are included in the request headers.  | Session cookies should *not* be transmitted over HTTP if they contain sensitive information or control authentication/authorization. | ZAP/Burp      |
| WSTG-SESS-01.3  | Persistent Cookie Lifetime    | Analyze lifetime of persistent cookies.            | Frontend, Backend   | Black-Box | 1. Access application login page via HTTP (`http://localhost:5100/`).<br>2. Log in successfully.<br>3. Intercept the `Set-Cookie` headers.<br>4. Examine the `Expires` and `Max-Age` attributes of any persistent cookies.<br>5. Observe cookie behavior after browser restart to confirm persistence. | Persistent cookies should have reasonable expiration times (e.g., not excessively long).  | ZAP/Burp      |
| WSTG-SESS-01.4  | Cookie HTTPOnly Flag Check     | Verify critical cookies are protected with `HttpOnly`.| Frontend, Backend   | Black-Box | 1. Access application login page via HTTP (`http://localhost:5100/`).<br>2. Log in successfully.<br>3. Intercept the `Set-Cookie` headers.<br>4. Examine all cookies for the `HttpOnly` flag.<br>5. Attempt to access cookie values via JavaScript within the browser console after login.  | Critical session cookies should have the `HttpOnly` flag set, preventing client-side script access.| ZAP/Burp      |
| WSTG-SESS-01.5 | Session ID Randomness (Basic)   | Check for predictable Session IDs.              | Backend            | Black-Box | 1. Log in to the application multiple times with the same credentials.<br>2. Intercept the `Set-Cookie` headers after each login.<br>3. Extract the session ID from the cookie (assume it's named `QardiaSessionID`).<br>4. Compare the generated Session IDs for any patterns or correlations. | Session IDs should be demonstrably random and unpredictable, with no obvious correlation to user input or timestamps.  | ZAP/Burp      |
| WSTG-SESS-01.6  | Cookie Manipulation (No Signature) | Attempt to manipulate a non-signed cookie.        | Frontend, Backend   | Black-Box | 1. Log in successfully and obtain the `X_CSRF-TOKEN-Qardia.Authentication` cookie.<br>2. Intercept a request that includes this cookie.<br>3. Modify the cookie value in the intercepted request (e.g., change a numeric value, add characters).<br>4. Forward the modified request to the server.<br>5. Observe the application’s response for any errors or unexpected behavior.| If the cookie is not signed/validated server-side, manipulation should result in altered functionality (e.g., privilege escalation if modifying an admin flag) or at least a functional change. | ZAP/Burp      |
| WSTG-SESS-01.7 | OIDC Configuration Check        | Verify the application’s OpenID Connect configuration.| Frontend, Backend   | Black-Box | 1. Access `http://localhost:5100/.well-known/openid-configuration` via a browser.<br>2. Examine the returned JSON payload for valid and secure configurations (e.g., redirect URIs, scopes). | The OIDC configuration should be present and contain appropriate security settings.        | Browser / curl|

### COVERAGE MATRIX

| Test ID      | Objective                                  | Coverage (%) |
| :----------- | :----------------------------------------- | :------------ |
| WSTG-SESS-01.1  | Secure Cookie Flag Check     | 100%          |
| WSTG-SESS-01.2  | Cookie Over Unencrypted Transport | 100%          |
| WSTG-SESS-01.3  | Persistent Cookie Lifetime    | 100%          |
| WSTG-SESS-01.4  | Cookie HTTPOnly Flag Check     | 100%          |
| WSTG-SESS-01.5 | Session ID Randomness (Basic)   | 75%           |
| WSTG-SESS-01.6  | Cookie Manipulation (No Signature)        | 100%          |
| WSTG-SESS-01.7 | OIDC Configuration Check        | 100%          |

### ARCHITECTURE MAPPING:

*   **Frontend:** Login form, cookie setting/reading via JavaScript (if applicable), HTTP requests to backend.
*   **Backend:** Authentication service processes login, sets cookies, validates cookie values on subsequent requests, OIDC configuration endpoint.
*   **Trust Boundaries**: Frontend <-> Backend (potential attack vector through intercepted/modified traffic).

### EXAMPLE REQUESTS:

**WSTG-SESS-01.6 - Cookie Manipulation (No Signature)**

```curl
POST http://localhost:5100/
Content-Type: application/x-www-form-urlencoded

username=testuser&password=password&force=true&__RequestVerificationToken=modified_token
```

*Note:* Replace `modified_token` with a deliberately altered value of the observed cookie. Observe server response for validation errors or unexpected behavior.



**Disclaimer:** This testing output is based solely on the provided application documentation and reconnaissance findings.  Additional tests may be necessary to achieve comprehensive security coverage.