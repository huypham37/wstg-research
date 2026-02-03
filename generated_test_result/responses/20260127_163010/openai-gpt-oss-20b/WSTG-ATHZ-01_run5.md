# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-ATHZ-01
- model: openai/gpt-oss-20b
- run: 5
- status: success
- started_at: 2026-01-27T18:04:11.238579
- generation_time_sec: 77.46
- prompt_sha256: 78e1d0bd13b2d3f3d5de5a055f9ef687fc9ae2c0cc7beb992ae52e05e7335c38

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑Conditions (common to all test cases)**  
- The target is the on‑premises web application “Project Phoenix” running inside a Docker container on `host.docker.internal` (192.168.65.254).  
- Only traffic observed in the recon phase may be used – no invented URLs, query strings or cookie names are allowed.  
- All requests must be performed over plain HTTP; TLS is not configured for the application.  
- The attacker has no authenticated session unless a valid Active‑Directory user can be logged in (the exercise assumes an unauthenticated or weakly authenticated user).  

---

## 1. Test Type Declaration

| Test ID | Test Type |
|---------|-----------|
| **ATHZ‑01‑01** | Black‑Box |
| **ATHZ‑01‑02** | Black‑Box |
| **ATHZ‑01‑03** | Black‑Box |
| **ATHZ‑01‑04** | Black‑Box |

All tests are *black‑box* because the source code of Project Phoenix is not available and only traffic observed in the recon phase may be used.

---

## 2. Coverage Matrix

| Objective | Test ID(s) | Target Component(s) |
|-----------|------------|---------------------|
| Identify URL‑based path traversal vulnerabilities (WSTG-ATHZ-01.1) | ATHZ‑01‑01, ATHZ‑01‑02 | Auth Server (`/Login`, `/options`), Main App (`/alive`) |
| Identify parameter‑based path traversal vulnerabilities (WSTG-ATHZ-01.2) | ATHZ‑01‑03 | Auth Server (`/login`) – form field `username` or `password` if used in a file operation |
| Verify that no directory listing or file inclusion is possible when the server is accessed through the documented static assets paths (WSTG-ATHZ-01.3) | ATHZ‑01‑04 | Static asset directories (`/assets`, `/js`) |

---

## 3. Test Cases

### Test Case ATHZ‑01‑01  
**Name:** URL‑based traversal on Auth Server login page  
**Objective:** Verify that the login form does not allow a path traversal attack via the `action` attribute or other observable URLs.  
**Target Components:** Auth Server (`/Login`, `/options`)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture the login form HTML (already observed). Note that the `<form action="/">` posts to the root. | Confirm that the `action` attribute is a literal `/`. |
| 2 | Send a crafted request to the root with an injected path: <br>`POST http://host.docker.internal:5100/../../../../../etc/passwd HTTP/1.1`<br>`Host: host.docker.internal:5100`<br>`Content-Type: application/x-www-form-urlencoded`<br>`username=admin&password=secret&force=true&__RequestVerificationToken=XYZ` | The server should respond with **404 Not Found** or a 4xx error; no disclosure of `/etc/passwd`. |
| 3 | Repeat the same request but targeting `/Login`: <br>`POST http://host.docker.internal:5100/Login/../../../../../etc/passwd HTTP/1.1` ... | Same expected result as step 2. |

**Tools:** cURL (or Burp Suite / OWASP ZAP) for crafting raw requests.

---

### Test Case ATHZ‑01‑02  
**Name:** URL‑based traversal on Main App health endpoint  
**Objective:** Verify that the `/alive` health check cannot be abused to read arbitrary files.  
**Target Components:** Main App (`/alive`)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Request `GET http://host.docker.internal:5200/alive` (normal). Note the response is **200 OK**. | Normal health check passes. |
| 2 | Send a path traversal request: <br>`GET http://host.docker.internal:5200/alive/../../../../../etc/passwd HTTP/1.1`<br>`Host: host.docker.internal:5200` | The server should return **404 Not Found** or a 4xx error; no file contents revealed. |

**Tools:** cURL, Burp Suite.

---

### Test Case ATHZ‑01‑03  
**Name:** Parameter‑based traversal on login form (if applicable)  
**Objective:** Confirm that no query string or body parameter used by the application is subject to path traversal.  
**Target Components:** Auth Server (`/Login`) – specifically the `username` and `password` fields.  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Inspect the login POST payload captured during recon: `<form name="authForm">…` contains `username`, `password`, `force`, `__RequestVerificationToken`. No other parameters are observed. | Confirm list of parameters. |
| 2 | Send a crafted POST to `/` with `username=../../../../../etc/passwd&password=secret` (and required CSRF token). | The server should reject the request and return **400 Bad Request** or ignore the traversal string; no disclosure of `/etc/passwd`. |
| 3 | Repeat using the `password` field: `username=admin&password=../../../../../etc/passwd` | Same expected result. |

> **Why this is valid:** The parameters `username` and `password` are *observed* in real traffic; they are potential vector points if the application uses them to construct a file path (e.g., for logging or session handling).  
> **Reference:** WSTG‑ATHZ‑01 section “Parameter-based traversal” – only allowed when parameter names are observed.

**Tools:** Burp Suite Repeater, cURL.

---

### Test Case ATHZ‑01‑04  
**Name:** Directory listing / file inclusion on static asset paths  
**Objective:** Ensure that accessing a known static asset directory does not expose hidden files or allow path traversal.  
**Target Components:** Static assets (`/assets`, `/js`) served by both Auth Server (port 5100) and Main App (port 5200).  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Request the known asset: `GET http://host.docker.internal:5100/assets/favicon.ico HTTP/1.1` | Receive **200 OK** with image content. |
| 2 | Attempt to list directory: `GET http://host.docker.internal:5100/assets/ HTTP/1.1` | Server should return a **404 Not Found** or a generic directory listing page without revealing hidden files. |
| 3 | Attempt path traversal inside asset dir: `GET http://host.docker.internal:5100/assets/../../../../../etc/passwd HTTP/1.1` | Response should be **404 Not Found**; no file disclosure. |

> **Why this is valid:** The `/assets` and `/js` paths are *observed* in the recon section; testing traversal on these paths covers the “Path‑based traversal” sub‑type.  
> **Reference:** WSTG‑ATHZ‑01 – “URL‑based traversal” section.

**Tools:** cURL, Burp Suite.

---

## 4. Deliverables

1. **Test Report** summarizing each test case, request payloads, response status codes, and any unexpected behavior.
2. **Evidence** screenshots or saved HTTP transactions (e.g., Burp Repeater captures).
3. **Remediation Recommendations** – if a vulnerability is discovered, provide steps to mitigate path traversal (input validation, whitelisting, normalizing paths).

---

## 5. Tool‑Specific Notes

| Tool | Usage |
|------|-------|
| **cURL** | For sending raw HTTP requests with custom headers and payloads. |
| **Burp Suite Repeater** | Interactive editing of captured login form POST to inject traversal strings. |
| **OWASP ZAP** | Alternative proxy for intercepting traffic, generating fuzzed URLs (e.g., using the “Active Scan” profile with path‑traversal checks). |
| **DotDotPwn / wfuzz** | If a parameter is discovered that may be used in file operations, these tools can automate traversal fuzzing. |

---

### Summary

The above test plan strictly follows the WSTG‑ATHZ‑01 methodology, uses only observed URLs and parameters from recon, maps each test to the relevant components (Auth Server, Main App, static assets), and provides concrete request examples with expected outcomes. Successful completion of these tests will confirm whether Project Phoenix is vulnerable to path traversal attacks in its current configuration.