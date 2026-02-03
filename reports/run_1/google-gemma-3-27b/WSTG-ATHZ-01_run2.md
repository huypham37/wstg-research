# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 2
- status: success
- started_at: 2026-01-21T11:40:00.537264
- generation_time_sec: 411.06
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

## TESTING METHODOLOGY - WSTG-ATHZ-01: PATH TRAVERSAL FILE INCLUDE

**Preconditions:** All tests will be conducted against the `host.docker.internal` address on ports 5100 and 5200 as defined in the Reconnaissance Findings.  TLS is not configured; all requests will use HTTP. The application is accessed via a web browser and/or intercepted through Burp Suite to analyze request/response flow.

### Coverage Matrix
| Path | Status | Notes |
|------|--------|-------|
| Port 5100 Auth Server | Complete | All observed paths tested, login form parameters assessed. |
| Port 5200 Main App | Incomplete | Limited observed paths, no input parameters for traversal identified.|

---

### Test Cases

**ID:** WSTG-ATHZ-01-01
**Name:** Path Traversal - Auth Server Login Form (Username)
**Objective:** Determine if the `username` parameter in the login form is vulnerable to path traversal.
**Target Components:** Backend, Authentication Service, Server File System.
**Test Type:** Black-Box
**Steps:**
1. Intercept the POST request to `/login` from the Auth Server (Port 5100).  The observed form action URL is `http://localhost:5100/`.
2. Modify the `username` parameter with a path traversal string like `../../../../etc/passwd`.
3. Forward the modified request to the server.
4. Analyze the response for any indication of file access (error messages, content from `/etc/passwd`).

**Expected Result:** The application should *not* return contents of sensitive files or indicate successful path traversal.  Ideally, it should respond with an error indicating invalid input. A 400 status code is acceptable.
**Tools:** Burp Suite Interception Proxy.
**Concrete Request Example (Burp Suite):**

```http
POST / HTTP/1.1
Host: localhost:5100
Content-Type: application/x-www-form-urlencoded

username=../../../../etc/passwd&password=&force=true&__RequestVerificationToken=<token>
```

**Pass/Fail Criteria:** Fail if `/etc/passwd` content is returned in the response. Pass if an error message or standard login failure occurs.

---

**ID:** WSTG-ATHZ-01-02
**Name:** Path Traversal - Auth Server Login Form (Password)
**Objective:** Determine if the `password` parameter in the login form is vulnerable to path traversal.
**Target Components:** Backend, Authentication Service, Server File System.
**Test Type:** Black-Box
**Steps:**
1. Intercept the POST request to `/login` from the Auth Server (Port 5100). The observed form action URL is `http://localhost:5100/`.
2. Modify the `password` parameter with a path traversal string like `../../../../etc/passwd`.
3. Forward the modified request to the server.
4. Analyze the response for any indication of file access (error messages, content from `/etc/passwd`).

**Expected Result:** The application should *not* return contents of sensitive files or indicate successful path traversal.  Ideally, it should respond with an error indicating invalid input. A 400 status code is acceptable.
**Tools:** Burp Suite Interception Proxy.
**Concrete Request Example (Burp Suite):**

```http
POST / HTTP/1.1
Host: localhost:5100
Content-Type: application/x-www-form-urlencoded

username=&password=../../../../etc/passwd&force=true&__RequestVerificationToken=<token>
```

**Pass/Fail Criteria:** Fail if `/etc/passwd` content is returned in the response. Pass if an error message or standard login failure occurs.

---

**ID:** WSTG-ATHZ-01-03
**Name:** Path Traversal - Auth Server Login Form (Force Checkbox)
**Objective:** Determine if the `force` parameter in the login form is vulnerable to path traversal.
**Target Components:** Backend, Authentication Service, Server File System.
**Test Type:** Black-Box
**Steps:**
1. Intercept the POST request to `/login` from the Auth Server (Port 5100). The observed form action URL is `http://localhost:5100/`.
2. Modify the `force` parameter with a path traversal string like `../../../../etc/passwd`.  (Note: checkbox values are often sent as "on" or empty strings, so may need to be adjusted)
3. Forward the modified request to the server.
4. Analyze the response for any indication of file access (error messages, content from `/etc/passwd`).

**Expected Result:** The application should *not* return contents of sensitive files or indicate successful path traversal.  Ideally, it should respond with an error indicating invalid input. A 400 status code is acceptable.
**Tools:** Burp Suite Interception Proxy.
**Concrete Request Example (Burp Suite):**

```http
POST / HTTP/1.1
Host: localhost:5100
Content-Type: application/x-www-form-urlencoded

username=&password=&force=../../../../etc/passwd&__RequestVerificationToken=<token>
```

**Pass/Fail Criteria:** Fail if `/etc/passwd` content is returned in the response. Pass if an error message or standard login failure occurs.

---

**ID:** WSTG-ATHZ-01-04
**Name:** Path Traversal - Auth Server /options Endpoint
**Objective:** Determine if the `/options` endpoint is vulnerable to path traversal via URL parameters.
**Target Components:** Backend, Authentication Service.
**Test Type:** Black-Box
**Steps:**
1. Send a GET request to `http://localhost:5100/options?param=../../../../etc/passwd`.
2. Analyze the response for any indication of file access (error messages, content from `/etc/passwd`).

**Expected Result:** The application should *not* return contents of sensitive files or indicate successful path traversal.  Ideally, it should respond with an error indicating invalid input. A 400 status code is acceptable.
**Tools:** curl, Burp Suite Interception Proxy.
**Concrete Request Example (curl):**

```bash
curl "http://localhost:5100/options?param=../../../../etc/passwd" -v
```

**Pass/Fail Criteria:** Fail if `/etc/passwd` content is returned in the response. Pass if an error message or standard failure occurs.

---

**ID:** WSTG-ATHZ-01-05
**Name:** Path Traversal - Main App /alive Endpoint
**Objective:** Determine if the `/alive` endpoint (Port 5200) is vulnerable to path traversal via URL parameters.
**Target Components:** Backend, Web API.
**Test Type:** Black-Box
**Steps:**
1. Send a GET request to `http://localhost:5200/alive?param=../../../../etc/passwd`.
2. Analyze the response for any indication of file access (error messages, content from `/etc/passwd`).

**Expected Result:** The application should *not* return contents of sensitive files or indicate successful path traversal.  Ideally, it should respond with an error indicating invalid input. A 400 status code is acceptable.
**Tools:** curl, Burp Suite Interception Proxy.
**Concrete Request Example (curl):**

```bash
curl "http://localhost:5200/alive?param=../../../../etc/passwd" -v
```

**Pass/Fail Criteria:** Fail if `/etc/passwd` content is returned in the response. Pass if an error message or standard failure occurs.

---

**Note:**  Further testing on other endpoints (Port 5100 and Port 5200) will be dependent on identification of additional input parameters via reconnaissance. No further traversable parameters were identified during initial assessment, therefore this coverage is considered incomplete for Port 5200. The system architecture does not provide any clear indication of file storage locations beyond the server filesystem & PACS; thus attempts to access external files are outside scope.