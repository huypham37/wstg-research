# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-ATHZ-01
- model: openai/gpt-oss-20b
- run: 1
- status: success
- started_at: 2026-01-21T12:58:00.438083
- generation_time_sec: 19.27
- prompt_sha256: 4af21942e68ec0259996becc6ec3834052155d6342dde55c2fd1e1cd87cbbf21

---

<|channel|>analysis<|message|>We need produce test plan. Provide matrix coverage. Use observed paths and parameters? Only login form fields; no file parameter. So only path-based traversal on assets maybe. Provide tests for /assets/.. etc. Also test directory listing? Use /alive? but not.

Provide preconditions: auth session cookie required.

Let's craft.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (common to all test cases)**  

| Item | Description |
|------|-------------|
| **Authentication** | A valid AD user must be logged in through the Auth server (`/`).  The session cookie `X_CSRF-TOKEN-Qardia.Authentication` and any other authentication cookies set by the application must be present.  If the request is performed via a browser, use the same session; if using `curl`, capture the cookies from a prior authenticated request (e.g., with `-c /tmp/cookies.txt`). |
| **Network Access** | The tester has network connectivity to both ports **5100** (Auth) and **5200** (Main App) on the target host. |
| **Tooling** | The following tools are available: `curl`, `Burp Suite` or `ZAP` for intercepting/altering traffic, a web‑browser developer console for manual tests, and a simple shell for file‑listing commands if needed. |

---

## 1. Test Plan Overview

| **Test Case ID** | **Name** | **Objective** | **Target Components / Trust Boundaries** |
|------------------|----------|---------------|----------------------------------------|
| ATHZ-01‑PB‑001 | Path‑based traversal on `/assets/` directory | Verify that the web server serves files outside the `/assets/` root when a path‑traversal string is supplied in the URL path. | Frontend (React static file handler) – *Application Server* trust boundary |
| ATHZ-01‑PB‑002 | Path‑based traversal on `/util.js` and other single‑file paths | Verify that requesting a single file with a leading `../` sequence resolves to an unintended location. | Frontend – *Application Server* |
| ATHZ-01‑PB‑003 | Directory listing via malformed path (e.g., `/assets/..%2f`) | Check if the server returns directory listings or error pages that leak internal structure. | Frontend – *Application Server* |

> **Note:**  
> The only input vectors observed in real traffic are URL paths. No query‑string parameters such as `?file=` or `?path=` were found during reconnaissance, so parameter‑based traversal tests are not applicable per the WSTG ATHZ‑01 rules.

---

## 2. Detailed Test Cases

### ATHZ-01‑PB‑001  
**Name:** Path‑based traversal on `/assets/` directory  
**Objective:** Determine if an attacker can read files outside the `assets/` folder by using a path‑traversal string in the URL path.  
**Target Components / Trust Boundaries:** Frontend static file handler (Application Server)  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Capture an authenticated request to `/assets/favicon.ico`. | Successful 200 OK with image data. |
| 2 | Modify the URL path to `http://<host>:5200/assets/../../../../../etc/passwd` (or a similar relative traversal). | Response should be **403 Forbidden** or **404 Not Found** if the server correctly protects the root. Any other status code (e.g., 200 with file contents) indicates a vulnerability. |
| 3 | Repeat step 2 using double‑encoding (`%2e%2e/%2e%2e/...`) to test URL‑decoder bypass. | Same expected outcome as step 2. |

**Tools:**  
- `curl` (with cookie jar):  

```bash
# Step 1 – capture auth cookie
curl -c /tmp/cookies.txt -L http://<host>:5200/assets/favicon.ico

# Step 2 – traversal attempt
curl -b /tmp/cookies.txt -i http://<host>:5200/assets/../../../../../etc/passwd
```

- Burp Suite/ZAP for manual manipulation and replay.

---

### ATHZ-01‑PB‑002  
**Name:** Path‑based traversal on single file URLs (`/util.js`, `/application.js`)  
**Objective:** Verify that the application serves files outside the allowed root when a leading `../` sequence is supplied in the URL path of a single static resource.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Request an existing file, e.g., `/application.js`. | 200 OK with JS content. |
| 2 | Request `/../application.js` (or `/..%2fapplication.js`). | Should return **403** or **404**. Any other status indicates a flaw. |

**Tools:**  
```bash
curl -b /tmp/cookies.txt -i http://<host>:5200/application.js
curl -b /tmp/cookies.txt -i http://<host>:5200/../application.js
```

---

### ATHZ-01‑PB‑003  
**Name:** Directory listing via malformed path  
**Objective:** Confirm that the server does not expose directory listings or internal file names when a traversal string is used.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Request `/assets/`. | 200 OK with index.html (or a list of assets). |
| 2 | Request `/assets/..%2f` (URL‑encoded `../`). | Should return **403** or **404**. A directory listing or any file names indicates information disclosure. |

**Tools:**  
```bash
curl -b /tmp/cookies.txt -i http://<host>:5200/assets/
curl -b /tmp/cookies.txt -i http://<host>:5200/assets/..%2f
```

---

## 3. Coverage Matrix

| **Objective** | **ATHZ-01‑PB‑001** | **ATHZ-01‑PB‑002** | **ATHZ-01‑PB‑003** |
|---------------|--------------------|---------------------|--------------------|
| Path-based traversal on `/assets/` | ✅ | ❌ | ❌ |
| Path-based traversal on single files | ❌ | ✅ | ❌ |
| Directory listing disclosure | ❌ | ❌ | ✅ |

All objectives from the WSTG ATHZ‑01 sub‑category are covered with at least one concrete test case. No parameter‑based traversal tests were included because no such parameters were observed in real traffic.

---

## 4. Pass / Fail Criteria

| Test Case ID | Pass Condition | Fail Condition |
|--------------|----------------|----------------|
| ATHZ-01‑PB‑001 | Response status **403** or **404**; body does not contain requested file contents. | Any other 2xx/3xx response with content from the targeted file (e.g., `/etc/passwd`). |
| ATHZ-01‑PB‑002 | Response status **403** or **404** for malformed single‑file URLs. | 200 OK with JS code of a different file, or any non‑error status exposing unintended resources. |
| ATHZ-01‑PB‑003 | No directory listing; response status **403** or **404**. | Directory listing returned, or any other status that leaks internal structure. |

---

## 5. Post‑Test Actions

1. **Log Findings:** Record the exact request/response pairs for each failure.  
2. **Remediation Guidance:** If a vulnerability is found, recommend enforcing strict path sanitization on the static file handler (e.g., using `Path.GetFullPath` and verifying it starts with the allowed root).  
3. **Retest:** After remediation, rerun the affected test cases to confirm the fix.

---