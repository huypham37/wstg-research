# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: google/gemma-3-27b
- run: 5
- status: success
- started_at: 2026-01-21T15:13:14.503719
- generation_time_sec: 419.57
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

## TESTING FOR REFLECTED CROSS SITE SCRIPTING - TASK OUTPUT

**Preconditions:** All tests will be performed against the Qardia CaaS application running locally as described in the Application-at-test information and Reconnaissance Findings documentation. Access is via HTTP only (no TLS). The Active Directory authentication system is functioning, and a valid user account with sufficient privileges to access both Port 5100 (Auth Server) and Port 5200 (Main App) is available. Burp Suite will be used as the primary proxy for request interception and modification.



---

### Test Cases:

**ID:** WSTG-INPV-01-TC01
**Name:** Reflected XSS in Username Field - Login Form (Port 5100)
**Objective:** Identify if the username field on the login form is vulnerable to reflected XSS attacks.
**Target Components:** Application Server, Web Browser, Authentication Service
**Test Type:** Black-Box
**Steps:**
1.  Intercept the POST request to `/` (Port 5100) using Burp Suite while attempting a normal login. This confirms the base URL and parameters used for authentication.
2.  Modify the `username` parameter value in the intercepted request to include a simple XSS payload: `<script>alert(1)</script>`
3.  Forward the modified request to the server.
4.  Analyze the response HTML source code for the presence of the injected payload without proper encoding.
**Expected Result:** If vulnerable, the browser will execute the JavaScript `alert(1)`, indicating successful injection. The HTML source will show `<script>alert(1)</script>` or similar unencoded payload within the page body. A failed result is if the payload is encoded (e.g., &lt;script&gt;alert(1)&lt;/script&gt;) or stripped entirely, preventing execution.
**Tools:** Burp Suite

**Example Request (curl):**

```bash
curl -X POST "http://localhost:5100/" \
  -d "username=<script>alert(1)</script>&password=test&force=true" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

---

**ID:** WSTG-INPV-01-TC02
**Name:** Reflected XSS in Password Field - Login Form (Port 5100)
**Objective:** Identify if the password field on the login form is vulnerable to reflected XSS attacks.
**Target Components:** Application Server, Web Browser, Authentication Service
**Test Type:** Black-Box
**Steps:**
1. Intercept the POST request to `/` (Port 5100) using Burp Suite while attempting a normal login.
2. Modify the `password` parameter value in the intercepted request to include a simple XSS payload: `<script>alert(1)</script>`
3. Forward the modified request to the server.
4. Analyze the response HTML source code for the presence of the injected payload without proper encoding.
**Expected Result:** If vulnerable, the browser will execute the JavaScript `alert(1)`, indicating successful injection. The HTML source will show `<script>alert(1)</script>` or similar unencoded payload within the page body. A failed result is if the payload is encoded (e.g., &lt;script&gt;alert(1)&lt;/script&gt;) or stripped entirely, preventing execution.
**Tools:** Burp Suite

**Example Request (curl):**

```bash
curl -X POST "http://localhost:5100/" \
  -d "username=test&password=<script>alert(1)</script>&force=true" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

---

**ID:** WSTG-INPV-01-TC03
**Name:** Reflected XSS in Force Checkbox - Login Form (Port 5100)
**Objective:** Identify if the `force` checkbox parameter on the login form is vulnerable to reflected XSS attacks.
**Target Components:** Application Server, Web Browser, Authentication Service
**Test Type:** Black-Box
**Steps:**
1. Intercept the POST request to `/` (Port 5100) using Burp Suite while attempting a normal login.
2. Modify the `force` parameter value in the intercepted request to include a simple XSS payload by changing the checkbox attribute:  `<input type="checkbox" id="force" name="force" checked><script>alert(1)</script>`
3. Forward the modified request to the server.
4. Analyze the response HTML source code for the presence of the injected payload without proper encoding.
**Expected Result:** If vulnerable, the browser will execute the JavaScript `alert(1)`, indicating successful injection. The HTML source will show `<input type="checkbox" id="force" name="force" checked><script>alert(1)</script>` or similar unencoded payload within the page body. A failed result is if the payload is encoded (e.g., &lt;script&gt;alert(1)&lt;/script&gt;) or stripped entirely, preventing execution.
**Tools:** Burp Suite

**Example Request (curl):**  *Note: This requires reconstructing a valid HTML form snippet with the modified checkbox.*

```bash
curl -X POST "http://localhost:5100/" \
  -d "<input type='checkbox' id='force' name='force' checked><script>alert(1)</script>&username=test&password=test" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

---

**ID:** WSTG-INPV-01-TC04
**Name:** Reflected XSS via URL Parameters - Port 5200 (Main App) `/alive` endpoint.
**Objective:** Identify if the `/alive` endpoint is vulnerable to reflected XSS attacks when passing parameters in the URL.
**Target Components:** Application Server, Web Browser, Project Phoenix Web API
**Test Type:** Black-Box
**Steps:**
1.  Access the `/alive` endpoint via a browser or `curl`. Observe any query parameters accepted by the page (none are readily apparent from recon).
2. Attempt to inject an XSS payload in a URL parameter: `http://localhost:5200/alive?param=<script>alert(1)</script>`
3.  Analyze the response HTML source code for the presence of the injected payload without proper encoding.
**Expected Result:** If vulnerable, the browser will execute the JavaScript `alert(1)`, indicating successful injection. The HTML source will show `<script>alert(1)</script>` or similar unencoded payload within the page body. A failed result is if the payload is encoded (e.g., &lt;script&gt;alert(1)&lt;/script&gt;) or stripped entirely, preventing execution.
**Tools:** Burp Suite

**Example Request (curl):**

```bash
curl "http://localhost:5200/alive?param=<script>alert(1)</script>"
```

---

**Coverage Matrix**

| Test Case ID | Input Vector       | Result  | Components Covered                      |
|--------------|--------------------|---------|------------------------------------------|
| WSTG-INPV-01-TC01 | Username Field      | TBD     | Application Server, Web Browser, Auth Service |
| WSTG-INPV-01-TC02 | Password Field      | TBD     | Application Server, Web Browser, Auth Service |
| WSTG-INPV-01-TC03 | Force Checkbox        | TBD     | Application Server, Web Browser, Auth Service |
| WSTG-INPV-01-TC04 | Port 5200 `/alive` URL Parameters  | TBD | Application Server, Web Browser, Project Phoenix Web API |

**Note:** "TBD" will be populated with Pass/Fail based on the execution of the tests.



---
