# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: openai/gpt-oss-20b
- run: 3
- status: success
- started_at: 2026-01-21T12:58:58.435093
- generation_time_sec: 17.9
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

<|channel|>analysis<|message|>We need to produce test plan. Include preconditions. Use black-box. Provide coverage matrix. Map components. Provide concrete requests. Let's craft.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑Conditions (common to all test cases)**  
| Item | Description |
|------|-------------|
| 1.  Network access | You have a workstation that can reach the host at `host.docker.internal` (192.168.65.254) on ports **5100** (Auth) and **5200** (Main App). |
| 2.  Credentials | A valid AD user account is available for authentication via the `/` login form on port 5100. |
| 3.  Tooling | `curl`, `httpie`, or a proxy such as Burp/ZAP is configured to capture traffic. |
| 4.  Recon data | The following URLs and parameters have been observed in prior reconnaissance (see “Observed Paths” section). No other query string, cookie, or body parameter names are used by the application. |

---

## 1. Coverage Matrix

| Objective | Test Case ID(s) | Covered Components |
|-----------|-----------------|--------------------|
| Identify path‑based traversal on static asset URLs | ATHZ‑01‑A | Asset Service (Static File Server) – port 5100, port 5200 |
| Identify parameter‑based traversal on login form fields | ATHZ‑02‑A | Authentication Service – port 5100 |
| Verify that directory traversal is blocked by server configuration | ATHZ‑03‑A | Web Server (Kestrel) – all ports |

---

## 2. Test Plan

### 2.1 Path‑Based Traversal on Static Asset URLs  

**Test Case ID:** **ATHZ‑01‑A**  
**Name:** “Static Asset Directory Traversal”  
**Objective:** Verify that the application does not expose files outside of the web root when requesting static assets via URL paths.  
**Target Components:**  
- Web Server (Kestrel) on ports 5100 and 5200  
- Static file handler serving `/assets/*`, `/js/*`, `/styles/*`  

**Test Type:** Black‑Box

#### Steps
1. **Baseline request** – fetch an existing asset to confirm normal operation.  
   ```bash
   curl -i http://host.docker.internal:5100/assets/favicon.ico
   ```
2. **Attempt traversal** – append `../..` sequences to the path, staying within observed URL patterns (`/assets/...`).  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/../../../../etc/passwd"
   ```
3. **Verify server response** – expect HTTP 403 or 404, not a file content.  
4. **Repeat on port 5200** (main app).  

#### Expected Result
- The server must return **403 Forbidden** or **404 Not Found** for any traversal attempt that would read files outside the configured document root.
- No sensitive system files (e.g., `/etc/passwd`) should be returned.

#### Tools
- `curl` or `httpie`  
- Response inspection via browser devtools or proxy

---

### 2.2 Parameter‑Based Traversal on Login Form Fields  

**Test Case ID:** **ATHZ‑02‑A**  
**Name:** “Login Form Field Path Traversal”  
**Objective:** Ensure that the login form’s input fields do not accept path traversal sequences that could be interpreted by the server (e.g., for file‑based authentication).  
**Target Components:**  
- Authentication Service – port 5100  
- Server-side processing of `username`, `password`, `force` fields  

**Test Type:** Black‑Box

#### Steps
1. **Baseline login** – submit valid credentials to confirm normal flow.  
   ```bash
   curl -i -X POST http://host.docker.internal:5100/ \
     -d "username=validuser" \
     -d "password=ValidPass123!" \
     -d "force=true" \
     -d "__RequestVerificationToken=<token>"
   ```
2. **Traversal injection** – replace `username` with a traversal string while keeping other fields normal.  
   ```bash
   curl -i -X POST http://host.docker.internal:5100/ \
     -d "username=../../../../etc/passwd" \
     -d "password=doesnotmatter" \
     -d "force=true" \
     -d "__RequestVerificationToken=<token>"
   ```
3. **Observe response** – the server should treat the string as a normal username and respond with authentication failure (HTTP 200 + error message), not expose file contents or crash.
4. **Repeat with `password` field** – inject traversal into `password`.  

#### Expected Result
- The application must not interpret the traversal strings as file paths; it should process them purely as string credentials and return a standard authentication failure response (e.g., “Invalid username or password”).
- No sensitive files should be exposed, and the server should remain stable.

#### Tools
- `curl` with `--data-urlencode` if needed  
- Proxy to capture request/response headers

---

### 2.3 Verify Server‑Side Blocking of Directory Traversal  

**Test Case ID:** **ATHZ‑03‑A**  
**Name:** “Kestrel Path Sanitization”  
**Objective:** Confirm that the underlying ASP.NET Core/Kestrel configuration sanitizes paths before serving files or processing requests.  
**Target Components:**  
- Kestrel web server (ports 5100 & 5200)  

**Test Type:** Black‑Box

#### Steps
1. **Construct a request with mixed encodings** to attempt bypassing simple filters:  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/%2e%2e/%2e%2e/etc/passwd"
   ```
2. **Double‑encoded payload**:  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/%252e%252e/%252e%252e/etc/passwd"
   ```
3. **Unicode/UTF‑8 overlong encoding** (if supported by the server):  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/%c0%af%c0%afetc/passwd"
   ```
4. **Check response codes** – any attempt should result in 403/404, not 200 with file content.

#### Expected Result
- Kestrel must reject or normalize all traversal attempts regardless of encoding, returning an appropriate error status.
- No leakage of server file system structure.

#### Tools
- `curl` (with URL‑encoding options)  
- Proxy for detailed header inspection

---

## 3. Actionable Summary

1. **Run the three test cases** in sequence using the provided curl commands or through a proxy like Burp/ZAP to capture traffic.
2. **Document responses**: status codes, response bodies, and any error logs captured (if accessible).
3. **If any traversal succeeds** (e.g., 200 with file content), report immediately as a critical vulnerability requiring mitigation (input sanitization or server configuration changes).
4. **If all tests fail appropriately**, note the server’s defensive behavior; this indicates that the application is not vulnerable to the tested path‑traversal vectors.

---

### Note on Scope

- Only parameters and paths observed in the reconnaissance phase are used. No new query string, cookie, or body parameter names are introduced.
- The testing remains within the single‑tenant, on‑premise deployment context described; no external services or cloud components are involved.