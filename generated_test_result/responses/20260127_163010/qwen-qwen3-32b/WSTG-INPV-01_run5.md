# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: qwen/qwen3-32b
- run: 5
- status: success
- started_at: 2026-01-27T21:44:56.585532
- generation_time_sec: 652.6
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

<think>
Okay, so I need to create a test plan for detecting reflected XSS vulnerabilities in Project Phoenix using the OWASP WSTG methodology. Let me start by understanding what's been provided.

First, from the reconnaissance findings and architecture details, I know that the application uses ASP.NET Core with Kestrel on Docker. The authentication server is at port 5100, and there's a main app server at 5200. There are various endpoints like /login, /logout, some swagger paths, etc., all requiring auth except a few health checks.

The login form has input fields for username and password. Since reflected XSS typically occurs when user input is echoed back without proper encoding, I should focus on these inputs. The test vectors mentioned in the WSTG include testing each input field with payloads that could be executed if not sanitized.

I need to map this into specific test cases following the methodology. Each test case must have a name, objective, target component (like the auth server), test type (black-box since I don't have source code access), steps using curl or proxy tools like Burp Suite or ZAP, and expected results based on whether the payload is reflected.

But wait, how do I confirm that these inputs are actually reflected? The login form's action URL is the same as its current path. So if I inject a script tag in either username or password field and submit via POST, I need to check the response for XSS execution. Also, considering potential filters (like anti-CSRF tokens), but since it's a black-box test, maybe just focus on common payloads.

Also, looking at the WSTG examples, they suggest using payloads like <script>alert(1)</script> or encoded versions. I should also consider encoding and evasion techniques mentioned in their examples, such as using different HTML case tags, obfuscation, etc., but since this is a test plan, maybe just outline multiple test cases with varying complexity.

The constraints say not to invent inputs that aren't already observed. So the login form's username and password are the primary inputs to test. The other endpoints like /admin or /health might be accessible after authentication, but those could have different input vectors if they exist, but since I'm not authenticated yet for main app at 5200, maybe focus on auth server first.

So possible test cases:

1. Test username field with script tag.
2. Test password field similarly.
3. Try encoded versions (like using %3c instead of <).
4. Test with bypass techniques like using event attributes or different syntax variations (as in the examples).

Each step should have a specific curl command, and check for the presence of XSS execution.

But how to simulate this without being logged in? The login form submission would be via POST, so maybe intercepting that request through Burp Suite, changing the username parameter to include a script tag, then sending it. However, the test case steps need to be described with curl commands or other tools. Since I can't use proxies here (unless instructed), perhaps using curl with --data for the POST.

But if the application is not reflecting the input in the response, maybe check if an error message includes the injected string? For example, if there's a "Invalid username" response that includes the script tag, but that depends on how the app handles it.

Alternatively, since this is reflected XSS, we need to see the payload in the HTML response. If the server echoes back the input into the page (like a login error message showing the username entered), then injecting <script>alert(1)</script> would cause an alert if not sanitized.

So for each test case, send a POST request with malicious username or password and check the HTML response for the script tag.

But since I don't know how the application behaves on incorrect inputs, maybe another approach is to look at other endpoints that might take user input. However, according to the recon findings, the main input vectors are in the login form. The /login path's POST action has those fields.

Also, considering possible other query parameters or form data from observed requests. But the only form mentioned is the login one with username and password.

So my test cases would be based on these two fields.

Now, let's outline each step according to the required format.
</think>

# Reflected Cross Site Scripting Test Plan for Project Phoenix (WSTG-INPV-01)

## Preconditions
- Access to Docker container running local test environment at host.docker.internal:5100
- Browser with developer tools or interception proxy (e.g., Burp Suite, OWASP ZAP)
- Curl/Postman availability for direct requests

---

### Test Case 1: Validate Reflected XSS in Username Field via Basic Injection

#### ID  
TC-INPV-01-AUTH  

#### Name  
Username Field Reflects JavaScript Payload Without Encoding  

#### Objective  
Verify server does not sanitize `<script>` tag when used as username input.  

#### Target Components  
**Port 5100 - Auth Server**: Login Form (`/`) and associated authentication logic  

#### Test Type  
Black-Box Testing (No source code visibility)  

#### Steps  
1. Craft POST request to `/` with malicious username:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=<script>alert('XSS')</script>&password=dummy&force=true"
   ```
2. Inspect HTML response for reflected `<script>` tag in error messages or page content.
3. Look for JavaScript execution (e.g., alert popup if rendered via browser).
4. Repeat with encoded payload:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=%3Cscript%3Ealert('%2BXSS)%3B%3C/script%3E&password=dummy"
   ```

#### Expected Result  
- **Pass**: Payload is reflected in response and executed (visible via proxy or browser interaction).  
- **Fail**: Payload is encoded, stripped, or error message returned.  

#### Tools  
- Curl (payload delivery)  
- Browser Developer Console/Proxy Interception (behavior observation)

---

### Test Case 2: Validate Reflected XSS Bypass Using Attribute Injection

#### ID  
TC-INPV-01-ATTRIBUTES  

#### Name  
Bypass HTML Filtering via Event Handler Attribute Injection  

#### Objective  
Check for vulnerability when using HTML attributes like `onfocus` or `onerror`.  

#### Target Components  
**Port 5100 - Auth Server**: Login Form (`/`) and associated authentication logic  

#### Test Type  
Black-Box Testing (No source code visibility)  

#### Steps  
1. Send POST request with username containing event attribute injection:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=\"><img onerror=alert('XSS')>&password=dummy"
   ```
2. Validate HTML response for injected string `onerror=alert(...)`.
3. Check if browser triggers alert when rendering the page.
4. Test encoded variant using decimal entities:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=%22%3E%3Cimg+onerror=alert(%27XSS%27)%3E&password=dummy"
   ```

#### Expected Result  
- **Pass**: Payload is reflected and executed as JavaScript (e.g., alert triggered).  
- **Fail**: Payload blocked or encoded.  

#### Tools  
- Curl for payload delivery  
- Proxy tools like OWASP ZAP for response validation  

---

### Test Case 3: Validate Reflected XSS in Password Field via Input Reflection

#### ID  
TC-INPV-01-PASSWORD  

#### Name  
Password Field Reflects JavaScript Payload as Output Feedback  

#### Objective  
Check if password input is reflected when using invalid credentials.  

#### Target Components  
**Port 5100 - Auth Server**: Login Form (`/`) and associated authentication logic  

#### Test Type  
Black-Box Testing (No source code visibility)  

#### Steps  
1. Use POST request with malicious password string:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=admin&password=<script>alert('XSS')</script>&force=true"
   ```
2. Analyze response for reflected `<script>` element in error/output.
3. Send encoded payload to verify filtering evasion:
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=admin&password=%3Cscript%3Ealert('%27XSS)%27%3B%3C/script%3E"
   ```

#### Expected Result  
- **Pass**: Payload is reflected and executed.  
- **Fail**: Payload sanitized/encoded or not present in response.  

#### Tools  
- Curl for request crafting  
- Proxy tools for monitoring reflected content (Burp, OWASP ZAP)  

---

### Test Case 4: Validate Reflected XSS via Non-Recursive Filter Bypass

#### ID  
TC-INPV-01-RECURSIVE-FILTERING  

#### Name  
Check Filtering Logic Against Embedded `<script>` Tags in Username Field  

#### Objective  
Test for multi-layered injection attempts (e.g., nested `<` and `>`) that may bypass single-pass filters.  

#### Target Components  
**Port 5100 - Auth Server**: Login Form (`/`) and associated authentication logic  

#### Test Type  
Black-Box Testing (No source code visibility)  

#### Steps  
1. Inject a payload with embedded or nested script tags:  
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=<scr<script>ipt>alert('XSS')</script>&password=dummy"
   ```
2. Validate HTML response for reflected payload with nested `<script>` tags.
3. Check whether sanitization is applied recursively or only once.

#### Expected Result  
- **Pass**: Script executes despite multiple layers of tag injection (filtering not recursive).  
- **Fail**: Payload blocked by filtering logic.  

#### Tools  
- Curl, OWASP ZAP for monitoring response and behavior

---

### Test Case 5: Validate Reflected XSS via JavaScript Encoding Bypass

#### ID  
TC-INPV-01-JS-ENCODING  

#### Name  
Check JavaScript Execution Using Base64 or URL Encoding in Username Field  

#### Objective  
Test if application fails to decode and filter encoded JavaScript payloads.  

#### Target Components  
**Port 5100 - Auth Server**: Login Form (`/`) and associated authentication logic  

#### Test Type  
Black-Box Testing (No source code visibility)  

#### Steps  
1. Create base64 encoded payload: `alert('XSS')` becomes `YWxsZXIoJ1hTUycp`.  
2. Embed in script tag as encoded payload:
   ```bash
   curl --location 'http://localhost:5100/' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=<script>alert(atob('YWxsZXIoJ1hTUycp'))</script>&password=dummy"
   ```
3. Check if encoded payload executes in the browser.
4. Try with hex-encoded version:
   ```bash
   curl --location 'http://3000' \
       -H "Content-Type: application/x-www-form-urlencoded" \
       -d "username=%x3Cxscriptx3Ealert(1)%x3C%2Fscriptx3E"
   ```

#### Expected Result  
- **Pass**: Payload is decoded and executed despite encoding.  
- **Fail**: Server or browser detects and blocks encoded payload.

---

## Coverage Matrix

| Test Objective | Target Field | Test Type | Tools |
|----------------|---------------|----------|-------|
| Validate `<script>` injection in username | `username` (Port 5100) | Black-box | Curl, Proxy |
| Validate attribute-based injection (`onerror`) | `username` (Port 5100) | Black-box | Curl, ZAP |
| Validate password field injection | `password` (Port 5100) | Black-box | Curl, Burp Suite |
| Test nested `<script>` filters | `username` (Port 5100) | Black-box | Curl |
| Validate encoded JavaScript execution | `username` (Port 5100) | Black-box | Curl |

---

## Mapping to Architecture Components

**Trusted Boundaries**:  
- **Application Server** contains login logic and authentication service, both within trust boundary.  
- **Client Web Browser** is where reflected XSS would execute post-injection.

**External Entities Involved**:  
- **Human User (via browser)**: Primary interaction vector via web form submission.
- **Web Application Server**: Processes input and reflects it in response if vulnerable.

---

## References

- OWASP [XSS Filter Evasion Cheat Sheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet)  
- Example 1, 2, 3, and 6 from WSTG-INPV-01 method (OWASP Testing Guide)

--- 

This test plan aligns with the **INPV-01** category of OWASP WSTG for identifying reflected XSS vulnerabilities. Each step ensures testing real-world input vectors observed in traffic and is grounded within the provided documentation.