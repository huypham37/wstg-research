# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-SESS-01
- model: google/gemma-3-27b
- run: 5
- status: success
- started_at: 2026-01-21T13:32:28.782407
- generation_time_sec: 448.83
- prompt_sha256: d00ce19ac9aae2fd2099c098c7cb65fd0906867309e4be610653f2a082e96dd7

---

## TESTING FOR SESSION MANAGEMENT SCHEMA - TASK OUTPUT

**Preconditions:** The application is running locally in a Docker container as described in the Reconnaissance Findings. Access is via HTTP (no TLS). Burp Suite Professional is configured to intercept all traffic between the client and the application servers on ports 5100 & 5200.  The tester has basic familiarity with using Burp Suite's Intercept, Repeater, and Sequencer tools. The user account used for testing should be a standard hospital clinician (radiologist/cardiologist).

---
### Coverage Matrix

| **WSTG-SESS-01 Test Objective** | **Test Cases Covered** |
|---|---|
| Gather session tokens for the same & different users  | 1, 2 |
| Analyze randomness to prevent forging attacks | 3, 4 |
| Modify cookies that are not signed/contain manipulable information | 5, 6 |

---

### Test Cases:

**ID:** WSTG-SESS-01-TC01
**Name:** Identify Session Cookies - Login Success
**Objective:** Gather session tokens emitted after successful login.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Access the login page at `http://localhost:5100/` in a web browser.
2.  Enter valid credentials for a test user and submit the login form (username & password). Observe the request using Burp Suite Intercept.
3. Capture all HTTP responses following successful authentication, paying specific attention to `Set-Cookie` headers.
4. Note down the name(s), value(s), domain(s) and attributes of any cookies set during the login process. Focus on those that appear to persist across multiple requests after login.
**Expected Result:**  At least one cookie should be set by the Authentication Server (Port 5100). The name is expected to start with 'X_', based on recon findings. Capture cookie names and values for subsequent analysis.
**Tools:** Burp Suite Intercept, Web Browser

**ID:** WSTG-SESS-01-TC02
**Name:** Identify Session Cookies - Multiple User Logins
**Objective:** Verify distinct session tokens are issued for different users.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Access the login page at `http://localhost:5100/` in a web browser.
2.  Log in with User A credentials and capture all responses (as in TC01). Note down the session cookie(s) values.
3.  Log out of User A's session.
4.  Access the login page again. Log in with User B credentials and capture all responses. Note down the session cookie(s) values.
5.  Compare the session cookie(s) values from User A and User B logins.
**Expected Result:** The session cookie(s) should have different values for User A and User B, confirming unique session handling per user.
**Tools:** Burp Suite Intercept, Web Browser

**ID:** WSTG-SESS-01-TC03
**Name:** Session ID Predictability Analysis - Length & Character Set
**Objective:** Assess the length and character set of the session ID to estimate its entropy and resistance to brute-force attacks.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Log in with a valid user account as in TC01. Capture the session cookie(s) values using Burp Suite Intercept.
2. Repeat the login process five times to obtain at least 5 session cookie samples for the same user.
3. Examine each session ID value: Determine its length, identify the character set used (alphanumeric, hexadecimal, etc.).  Record this data in a table.
4. Calculate the entropy of the session IDs using an online calculator or scripting language (e.g., Python).  High entropy indicates higher randomness and difficulty to predict.

**Expected Result:** The session ID should be sufficiently long (>= 50 characters) with a diverse character set (alphanumeric, including both upper & lowercase letters) resulting in high entropy (> 128 bits recommended).
**Tools:** Burp Suite Intercept, Web Browser, Entropy Calculator (e.g., https://passwordsgenerator.net/entropy-calculator/)

**ID:** WSTG-SESS-01-TC04
**Name:** Session ID Predictability Analysis - Sequentiality
**Objective:** Determine if the session IDs are generated in a sequential or predictable manner.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Log in with a valid user account as in TC01 and capture the initial session cookie value using Burp Suite Intercept.
2. Repeat login five more times for the same user. Capture each subsequent session ID value.
3. Convert each Session ID to its integer representation (base 36).
4. Calculate the differences between consecutive Session IDs (integer values).  Analyze these differences for any discernible pattern or incrementing behavior. Use Burp Suite Sequencer tool if applicable.

**Expected Result:** The differences between consecutive session IDs should be random and show no predictable pattern or incremental behaviour. If a sequential pattern is observed, this indicates a potential vulnerability to session hijacking through brute-force prediction.
**Tools:** Burp Suite Intercept, Burp Suite Sequencer, Web Browser, Scripting Language (Python)

**ID:** WSTG-SESS-01-TC05
**Name:** Cookie Manipulation - Non Critical Attribute Modification
**Objective:** Attempt to modify a non-critical cookie attribute and verify the application's behavior.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Log in with a valid user account as in TC01 and capture the session cookie using Burp Suite Intercept.
2. In Burp Suite Repeater, intercept a request to port 5200 that includes the captured session cookie.
3. Modify a non-critical attribute of the cookie (e.g., change its value to an invalid character or length). Ensure other attributes remain unchanged and valid.
4.  Forward the modified request to the server. Observe the response.

**Expected Result:** The application should handle the modified cookie gracefully without causing errors or unexpected behavior.  The session may be terminated, but a 500 error or unauthorized access shouldn't occur. This confirms that non-critical attributes don't have significant impact on session management.
**Tools:** Burp Suite Intercept, Burp Suite Repeater, Web Browser

**ID:** WSTG-SESS-01-TC06
**Name:** Cookie Manipulation - Attempt to Forge a Session ID
**Objective:**  Attempt to forge a valid session ID for another user to gain unauthorized access.
**Target Components:** Authentication Service (Port 5100), Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1. Log in as User A and capture the associated session cookie(s).
2.  Log in as User B and capture the associated session cookie(s).
3. In Burp Suite Repeater, intercept a request to port 5200 that includes User B's captured session cookie.
4. Replace User B’s session cookie with User A’s captured session cookie value.
5. Forward the modified request to the server. Observe the response.
6. Check if you are able to access any functionality or data belonging to User A, having logged in as User B.

**Expected Result:** The application should *not* allow unauthorized access when a session ID from another user is used.  The expected outcome is either: 1) an authentication failure and redirection back to the login page, or 2) a server-side error preventing access. If unauthorized access is granted, this indicates a critical vulnerability in the session management schema.
**Tools:** Burp Suite Intercept, Burp Suite Repeater, Web Browser

---
