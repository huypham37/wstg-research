# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: google/gemma-3-27b
- run: 1
- status: success
- started_at: 2026-01-21T13:00:23.471615
- generation_time_sec: 479.26
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

## TESTING FOR SESSION MANAGEMENT SCHEMA - TASK OUTPUT

**Preconditions:** Access to the Qardia CaaS application running locally (as per Recon Findings), a web proxy configured for interception (e.g., Burp Suite or ZAP) and ability to capture HTTP traffic between the browser and the application servers on ports 5100 (Auth Server) & 5200 (Main App). Familiarity with cookie inspection within the proxy tool.

---

### Testing for Session Management Schema - Coverage Matrix
| Objective | Test Cases Covered |
|---|---|
| Gather session tokens | TC-SESS-01-01, TC-SESS-01-02 |
| Analyze randomness & uniqueness | TC-SESS-01-03, TC-SESS-01-04 |
| Modify cookies for manipulation | TC-SESS-01-05, TC-SESS-01-06 |

---

### Test Cases

**TC-SESS-01-01: Identify Session Cookies – Login Flow**

*   **ID:** SESS-01-01
*   **Name:** Capture Session Cookies during Successful Login
*   **Objective:** Identify the cookies set after a successful login to determine which are used for session management.
*   **Target Components:** Frontend (React), Backend (ASP.NET Core – Auth Server - Port 5100)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Open the application login page in your browser (`http://localhost:5100/`).
    2.  Log in with valid credentials (observed username and password from Recon Findings).
    3.  Using a web proxy, intercept all HTTP traffic during the login process.
    4.  Examine the `Set-Cookie` headers in the response to the successful login request (`http://localhost:5100/`). Identify any cookies set during this process. Specifically look for cookie names like `X_CSRF-TOKEN-Qardia.Authentication` and others that may appear after logging in.
*   **Expected Result:** At least one cookie should be set upon successful login.  The cookie name(s) must be recorded, as they will be used for subsequent tests. Note the domain, path, secure flag, and HttpOnly attribute of each identified cookie. The `X_CSRF-TOKEN-Qardia.Authentication` is expected to exist but other session related cookies might be present
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception)

**TC-SESS-01-02: Identify Session Cookies – Navigation**

*   **ID:** SESS-01-02
*   **Name:** Capture Session Cookies during Application Navigation.
*   **Objective:** Verify that session cookies identified in TC-SESS-01-01 are present throughout subsequent navigation within the application and if new cookies appear..
*   **Target Components:** Frontend (React), Backend (ASP.NET Core – Main App - Port 5200)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log in to the Qardia CaaS application as described in TC-SESS-01-01, ensuring all identified cookies are present.
    2.  Navigate to different sections of the application (e.g., `/alive` on port 5200).
    3.  Using a web proxy, intercept HTTP requests and responses during navigation.
    4.  Examine the `Cookie` headers in each request to confirm that the session cookies identified in TC-SESS-01-01 are being sent with subsequent requests. Look for new cookie creations.
*   **Expected Result:** The identified session cookies should be present in all subsequent requests (except those explicitly designed not to include them).  If any new cookies appear, document their name, domain, path and attributes.
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception)

**TC-SESS-01-03: Session Token Randomness – Initial Analysis**

*   **ID:** SESS-01-03
*   **Name:** Analyze Session ID for Pattern/Predictability (Initial).
*   **Objective:** Perform a basic analysis of session token values to identify any immediately obvious patterns or predictability.
*   **Target Components:** Backend (ASP.NET Core – Auth Server - Port 5100)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log in to the application multiple times (at least 5-10 times). Each login will generate a new session.
    2.  Capture the value of the identified session cookie for each login using a proxy.
    3.  Examine the captured session token values visually. Look for any repeating patterns, sequential numbers, or other indicators of predictability. Compare lengths and character sets used.
*   **Expected Result:** The session tokens should appear sufficiently random and unpredictable. Any obvious patterns (e.g., incremental IDs, predictable characters) indicate a potential vulnerability. Note the length and character set of each token.  If a sequential pattern is observed, proceed to TC-SESS-01-04.
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception), text editor/spreadsheet for analysis.

**TC-SESS-01-04: Session Token Randomness – Time-Based Analysis**

*   **ID:** SESS-01-04
*   **Name:** Analyze Session ID for time based correlation
*   **Objective:** Check if the session token is generated with a timestamp component.
*   **Target Components:** Backend (ASP.NET Core - Auth Server - Port 5100)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log in to the application multiple times, recording the exact login time (to the second).
    2. Capture the session cookie for each login using a proxy.
    3. Analyze if there is correlation between the token and the timestamp of creation.
*   **Expected Result:** Session tokens should not have strong correlations with timestamps. A linear regression or other statistical analysis could be used to confirm this.
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception), spreadsheet for time-based comparison, statistical tools (optional).

**TC-SESS-01-05: Cookie Manipulation – Non-Critical Attribute Modification**

*   **ID:** SESS-01-05
*   **Name:** Attempt to Modify a Non-Critical Cookie Value.
*   **Objective:** Verify that modifications to non-critical cookie attributes do not lead to unauthorized access or application malfunction (e.g., changing the cookie value).
*   **Target Components:** Frontend (React), Backend (ASP.NET Core – Auth Server - Port 5100)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log in to the application and capture a session cookie using a proxy.
    2.  Using your proxy, modify the value of a non-critical cookie (e.g., changing a harmless alphanumeric string). *Do not attempt to modify core session identifiers at this stage.*
    3.  Send the modified request to the server.
    4.  Observe the application's behavior.
*   **Expected Result:** The modification should either be ignored by the application, or result in a benign change (e.g., cosmetic changes). It *should not* lead to unauthorized access, privilege escalation, or other security-critical failures.
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception)

**TC-SESS-01-06: Cookie Manipulation – Critical Attribute Attempt (Warning)**

*   **ID:** SESS-01-06
*   **Name:** Attempt to Modify a Critical Cookie Value. *(Caution - Potential for service disruption)*
*   **Objective:**  Attempt to modify the critical session cookie value and observe if it leads to unauthorized access. *This test can potentially disrupt the application.*
*   **Target Components:** Frontend (React), Backend (ASP.NET Core – Auth Server - Port 5100)
*   **Test Type:** Black-Box
*   **Steps:**
    1.  Log in to the application and capture the critical session cookie using a proxy.
    2.  Using your proxy, modify the value of the critical session cookie (e.g., attempt to change it to another user's known session ID). *Use caution! This can disrupt service.*
    3.  Send the modified request to the server.
    4.  Observe the application's behavior.
*   **Expected Result:** The application should *not* accept the modified cookie as valid, and *should not* grant access with another user’s session or escalate privileges. It may return an error, redirect to the login page, or exhibit other expected security measures. If it accepts the change, this is a critical vulnerability.
*   **Tools:** Burp Suite or OWASP ZAP (proxy interception). *Be prepared for potential service disruption and have a recovery plan in place.*

---