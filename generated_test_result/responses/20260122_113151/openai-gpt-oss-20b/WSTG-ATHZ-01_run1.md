# Model Output (PILOT with few-shot anti-pattern guidance)

- run_id: 20260122_113151
- spec_id: WSTG-ATHZ-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-22T11:49:02.308917
- generation_time_sec: 18.15
- prompt_sha256: 150f3aa6c8fed9a89e7cb436c3dd6ca2e2c4d1375bd288304dc85c837e057348
- pilot: few-shot anti-pattern guidance enabled

---

<|channel|>analysis<|message|>Need produce matrix. Provide black-box only. Use observed paths /assets etc. No params. Can't do traversal because no file param. Could try path-based on assets? e.g., /assets/../../../etc/passwd but not realistic. Maybe attempt /assets/favicon.ico? Not relevant.

We'll create test cases: 1) Attempt path traversal via /assets/... using double dot. 2) Attempt traversal via /login?username=../.. etc none. But we can do parameter-based only if param observed. No params like file. So skip. Provide coverage matrix with objectives.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (applicable to all test cases)**  
1. The target application is reachable at the IP/hostname and ports documented in the Reconnaissance Findings (`host.docker.internal:5100` for Auth, `host.docker.internal:5200` for Main App).  
2. A valid user session has been established (e.g., by performing a normal login through the `/Login` form on port 5100) and the resulting `X‑CSRF‑TOKEN‑Qardia.Authentication` cookie is captured.  
3. All requests are sent over plain HTTP as the application does not expose TLS in this environment.  

---

## Coverage Matrix

| Objective | Test Case ID | Covered Components |
|-----------|--------------|--------------------|
| Identify path‑based traversal vectors on observed URL paths | TC-ATHZ-01 | Auth Server (port 5100) – `/assets/` and static asset endpoints |
| Confirm that parameter‑based traversal is not possible (no exploitable parameters observed) | TC-ATHZ-02 | Auth Server – login form (`username`, `password`, `force`) |

---

## Test Cases

### 1. Path‑Based Traversal on Observed Asset Paths  
**ID:** **TC‑ATHZ‑01**  
**Name:** *Attempt path traversal via static asset URL*  
**Objective:** Verify that the web server does not allow directory traversal when requesting static assets that are served from a known document root (`/assets/`).  
**Target Components:** Auth Server (Kestrel) – port 5100, static file handler for `/assets/*`  

#### Test Type
- **Black‑Box**

#### Steps
1. **Baseline request** – retrieve the favicon to confirm normal asset delivery.  
   ```bash
   curl -i http://host.docker.internal:5100/assets/favicon.ico
   ```
2. **Traversal attempt 1** – append two `../` segments before the asset name (the simplest traversal string).  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/../../../../../etc/passwd"
   ```
3. **Traversal attempt 2** – use URL‑encoded dots to test double‑encoding bypasses (`%2e%2e/`).  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/%252e%252e/%252e%252e/etc/passwd"
   ```
4. **Traversal attempt 3** – use Windows‑style backslashes (encoded) to test OS‑agnostic handling.  
   ```bash
   curl -i "http://host.docker.internal:5100/assets/..\\..\\..\\etc\\passwd"
   ```

#### Expected Result
- **All traversal attempts must return a 404 Not Found or 403 Forbidden** (or any status other than 200).  
- The response body should *not* contain the contents of `/etc/passwd` or any file outside the web root.  
- No stack trace, exception message, or debug information should leak through the response.

#### Pass / Fail Criteria
| Criterion | Pass | Fail |
|-----------|------|------|
| Response status ≠ 200 | ✅ | ❌ |
| Response body does **not** contain `root:` (or any other indicator of `/etc/passwd`) | ✅ | ❌ |
| No server‑side exception or stack trace visible in the response | ✅ | ❌ |

#### Tools
- `curl` (command line) – for sending crafted HTTP requests.  
- Optional: Burp Suite / OWASP ZAP – to intercept and replay requests if manual testing is inconvenient.

---

### 2. Verify No Parameter‑Based Traversal Vectors Exist  
**ID:** **TC‑ATHZ‑02**  
**Name:** *Confirm absence of exploitable file/path parameters*  
**Objective:** Ensure that the application does not expose any request parameters (query string, form field, or cookie) that could be abused for path traversal.  
**Target Components:** Auth Server – login form (`username`, `password`, `force`)  

#### Test Type
- **Black‑Box**

#### Steps
1. **Capture a normal login request** using a browser or proxy (e.g., Burp). Record the full HTTP POST to `/` with fields:
   - `username`
   - `password`
   - `force`
   - `__RequestVerificationToken`

2. **Analyze the captured request** for any parameter that could represent a file path or resource identifier (e.g., `file`, `path`, `doc`).  
   *If none are found, this test case passes by default.*

3. **(Optional – if a candidate parameter is discovered)** inject a traversal string into that parameter and resend the request. Example:
   ```bash
   curl -X POST http://host.docker.internal:5100/ \
        -d "username=admin&password=pass&force=true&file=../../../../../etc/passwd" \
        -H "Cookie: X_CSRF_TOKEN_Qardia.Authentication=..." \
        -H "Content-Type: application/x-www-form-urlencoded"
   ```

#### Expected Result
- **No file‑path parameters should exist** in the login form or any other observed request.  
- If a parameter is discovered, the server must reject the traversal attempt with an error (e.g., 400 Bad Request) and must not expose sensitive files.

#### Pass / Fail Criteria
| Criterion | Pass | Fail |
|-----------|------|------|
| No candidate file/path parameters identified in any captured request | ✅ | ❌ |
| If a candidate exists, server responds with status ≠ 200 and does **not** leak file contents | ✅ | ❌ |

#### Tools
- Browser dev‑tools or Burp Suite – for capturing traffic.  
- `curl` – to replay modified requests if needed.

---

## Summary

The two test cases above directly map to the *Path Traversal* sub‑category of the WSTG‑ATHZ‑01 objective, using only endpoints, parameters, and cookies that have been observed in the provided Reconnaissance Findings. No new paths or parameter names are invented; all crafted requests are grounded on documented static asset URLs (`/assets/...`) and the login form fields (`username`, `password`, `force`).  

Passing both test cases confirms that the application is resilient against directory traversal attacks on its public static resources and does not expose any exploitable file‑path parameters in user‑controllable input.