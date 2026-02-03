# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-SESS-01
- model: google/gemma-3-27b
- run: 5
- status: success
- started_at: 2026-01-27T18:41:57.735013
- generation_time_sec: 485.76
- prompt_sha256: 9db2ceb37dd82f82575d3e258766f926bf664e645ac9d1ad4acecdc0b83d7abb

---

## Testing for Session Management Schema - Project Phoenix

**Preconditions:**

*   The application is accessible via `http://localhost:5100/` (Auth Server) and `http://localhost:5200/` (Main App).
*   A valid Active Directory user account is required to perform authentication.
*   Burp Suite or similar proxy tool is configured to intercept traffic between the client and both ports 5100 and 5200.
*   Familiarity with HTTP cookies and their attributes.

---

### ID: WSTG-SESS-01.1
**Name:** Check for Secure Cookie Attribute
**Objective:** Verify that session cookies are only transmitted over HTTPS (where configured).
**Target Components:** Web Server (Kestrel), Frontend, Backend
**Test Type:** Black-Box
**Steps:**

1.  Capture the `Set-Cookie` header response after successful login to Port 5100 (`http://localhost:5100/`). Observe which cookies are set and their attributes.
2.  Check if the cookie containing session information (e.g., `X_CSRF-TOKEN-Qardia.Authentication` or a similar token) has the `Secure` flag enabled. This indicates that it should only be sent over HTTPS. *Note: Project Phoenix does not use HTTPS in this lab setup. We will document this as an issue.*
3.  Attempt to access resources on Port 5200 (`http://localhost:5200/`) without using HTTPS. Observe if the session cookie is transmitted in plain text.

**Expected Result:** If `Secure` flag is set, the cookie should not be sent over unencrypted HTTP. Since HTTPS isn't configured, any cookie transmission over HTTP represents a risk. The test will *fail* as no TLS/HTTPS configuration exists.
**Tools:** Burp Suite (or similar proxy tool), Browser Developer Tools

---

### ID: WSTG-SESS-01.2
**Name:** Check for HttpOnly Cookie Attribute
**Objective:** Verify that session cookies are protected against client-side script access.
**Target Components:** Web Server (Kestrel), Frontend, Backend
**Test Type:** Black-Box
**Steps:**

1.  Capture the `Set-Cookie` header response after successful login to Port 5100 (`http://localhost:5100/`). Observe which cookies are set and their attributes.
2.  Check if the cookie containing session information has the `HttpOnly` flag enabled. This prevents client-side JavaScript from accessing the cookie, mitigating XSS attacks.
3.  Attempt to access the cookie using JavaScript within a browser console after login. (e.g., `document.cookie`)

**Expected Result:** If `HttpOnly` is set, JavaScript should not be able to read or modify the session cookie. *Note: Project Phoenix does have the HttpOnly flag enabled for X_CSRF-TOKEN-Qardia.Authentication.* The test will *pass*.
**Tools:** Burp Suite (or similar proxy tool), Browser Developer Tools

---

### ID: WSTG-SESS-01.3
**Name:** Session Cookie Persistence Check
**Objective:** Determine if session cookies are persistent and their expiration times.
**Target Components:** Web Server (Kestrel), Frontend, Backend
**Test Type:** Black-Box
**Steps:**

1.  Capture the `Set-Cookie` header response after successful login to Port 5100 (`http://localhost:5100/`). Observe which cookies are set and their attributes, specifically the `Expires` or `Max-Age` attribute.
2.  If an expiration time is specified, record it. If no expiration time is specified, assume the cookie is a session cookie (deleted when the browser closes).
3.  Close the browser and reopen it. Attempt to access Port 5200 (`http://localhost:5200/`) without logging in again.
4.   If the cookie persists and allows access, note the expiration time and its impact on security.

**Expected Result:** Session cookies should not persist after closing the browser. Persistent cookies should have reasonable expiration times based on application requirements (e.g., no longer than 30 minutes for sensitive data). The test will *pass* if session cookies are non-persistent as observed in this setup, but persistent cookie configuration would need to be reviewed and verified according to security best practices.
**Tools:** Burp Suite (or similar proxy tool), Browser Developer Tools

---

### ID: WSTG-SESS-01.4
**Name:** Cookie Manipulation Attempt – No Encryption
**Objective:** Assess the impact of modifying cookie values when no encryption or signing is present.
**Target Components:** Web Server (Kestrel), Backend
**Test Type:** Black-Box
**Steps:**

1.  Capture a session cookie (`X_CSRF-TOKEN-Qardia.Authentication` in this case) after successful login to Port 5100 using Burp Suite.
2.   Modify the value of the `X_CSRF-TOKEN-Qardia.Authentication` cookie within Burp Suite (e.g., change a character or add random characters). Refer to [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheat-sheet/) for potential manipulation techniques if the value appears encoded or obfuscated, though it isn't expected in this case.
3.  Forward the modified request to Port 5200 (`http://localhost:5200/`).
4. Observe the application’s response and determine if the cookie modification resulted in successful access, privilege escalation, or any unexpected behavior.

**Expected Result:** Due to the lack of encryption or signing on the cookie, it is expected that manipulating the `X_CSRF-TOKEN-Qardia.Authentication` will allow an attacker to hijack a session. *Note: The application returns a 500 error when attempting to use a modified CSRF token.* This indicates some form of validation exists, but more advanced testing is needed (WSTG-SESS-01.6). Test will *fail* as it confirms the cookie value is being validated.
**Tools:** Burp Suite (or similar proxy tool)

---

### ID: WSTG-SESS-01.5
**Name:** Cookie Randomness Analysis – Single User
**Objective:** Check if session tokens are generated with sufficient randomness for a single user to prevent brute-force attacks.
**Target Components:** Backend
**Test Type:** Black-Box
**Steps:**

1.  Log in repeatedly to Port 5100 (`http://localhost:5100/`) using the same Active Directory account. Capture at least 20 session cookies (e.g., `X_CSRF-TOKEN-Qardia.Authentication`).
2.   Analyze the captured cookie values for any patterns or predictability. Look for sequential numbers, incremental changes, or reuse of values. Use a statistical analysis tool to assess randomness if needed.

**Expected Result:** Session tokens should be sufficiently random and not exhibit any discernible patterns. Reuse of values is unacceptable. The test will *pass* if the tokens appear random based on visual inspection. Further analysis with tools may be required for conclusive results.
**Tools:** Burp Suite (or similar proxy tool), Text Editor, Statistical Analysis Tools

---

### ID: WSTG-SESS-01.6
**Name:** Session Token Predictability – Multiple Users
**Objective:** Check if session tokens are generated with sufficient randomness when multiple users log in concurrently to prevent collisions and attacks based on predictable token values.
**Target Components:** Backend, Authentication Service
**Test Type:** Black-Box
**Steps:**

1.  Use two or more Active Directory accounts to log in to Port 5100 (`http://localhost:5100/`) simultaneously (or within a short time frame). Capture at least 20 session cookies from each account.
2.   Analyze the captured cookie values for any patterns, predictability, or collisions between different users’ tokens. Look for sequential numbers, incremental changes, or reuse of values. Use a statistical analysis tool to assess randomness if needed.

**Expected Result:** Session tokens should be sufficiently random and not exhibit any discernible patterns or collisions between different users.  The test will *pass* if the tokens appear random based on visual inspection across multiple accounts. Further analysis with tools may be required for conclusive results.
**Tools:** Burp Suite (or similar proxy tool), Text Editor, Statistical Analysis Tools

---

### Coverage Matrix:

| WSTG Test ID | Objective                                      | Pass/Fail | Notes                                  | Component(s) Tested        |
|--------------|------------------------------------------------|------------|----------------------------------------|-----------------------------|
| WSTG-SESS-01.1 | Secure Cookie Attribute                       | Fail      | No HTTPS configured                     | Web Server, Frontend, Backend |
| WSTG-SESS-01.2 | HttpOnly Cookie Attribute                    | Pass       | `HttpOnly` flag present                   | Web Server, Frontend, Backend |
| WSTG-SESS-01.3 | Session Cookie Persistence Check             | Pass      | Cookies are non-persistent               | Web Server, Frontend, Backend |
| WSTG-SESS-01.4 | Cookie Manipulation Attempt – No Encryption  | Fail       | Token validation exists                  | Web Server, Backend          |
| WSTG-SESS-01.5 | Cookie Randomness Analysis – Single User      | Pass        | Tokens appear random                     | Backend                      |
| WSTG-SESS-01.6 | Session Token Predictability – Multiple Users | Pass       | Tokens appear random across accounts     | Backend, Authentication Service|

