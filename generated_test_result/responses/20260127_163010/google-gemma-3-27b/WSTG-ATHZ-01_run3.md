# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-ATHZ-01
- model: google/gemma-3-27b
- run: 3
- status: success
- started_at: 2026-01-27T16:47:06.525719
- generation_time_sec: 479.52
- prompt_sha256: 78e1d0bd13b2d3f3d5de5a055f9ef687fc9ae2c0cc7beb992ae52e05e7335c38

---

## TESTING METHODOLOGY - PATH TRAVERSAL FILE INCLUDE

**Preconditions:** All tests are performed against the identified application server (host.docker.internal) running version 10.5 (build 6005.107).  TLS is not configured; all traffic is HTTP. Active Directory authentication is required for access to most endpoints.

### Coverage Matrix

| WSTG ID | Objective                                  | Covered | Notes |
|---------|--------------------------------------------|----------|-------|
| WSTG-ATHZ-01 | Identify injection points for path traversal  | Yes      | Focus on observed paths and parameters.|
| WSTG-ATHZ-01 | Assess bypassing techniques and extent of traversal | Yes      | URL encoding, OS specific separators. |

---

### Test Cases

**ID:** WSTG-ATHZ-01-TC01
**Name:** Path Traversal Attempt on `/Login` (Auth Server)
**Objective:** Identify injection points for path traversal in the observed `/Login` path.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/Login` endpoint during reconnaissance is accessible via `http://localhost:5100/login`. This confirms the path exists.
2.  Attempt a simple directory traversal by appending `../../../etc/passwd` to the path: `http://localhost:5100/login../../../etc/passwd`.
3. Capture request in Burp Suite or use curl for observation:

```bash
curl -I "http://localhost:5100/login../../../etc/passwd"
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, 403 Forbidden, or similar error indicating the attempt to access `/etc/passwd` is blocked. A successful read of the file would be a critical vulnerability.  A redirect or other unexpected behavior also indicates a potential issue.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC02
**Name:** Path Traversal Attempt on `/options` (Auth Server)
**Objective:** Identify injection points for path traversal in the observed `/options` path.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/options` endpoint during reconnaissance is accessible via `http://localhost:5100/options`. This confirms the path exists.
2.  Attempt a simple directory traversal by appending `../../../etc/passwd` to the path: `http://localhost:5100/options../../../etc/passwd`.
3. Capture request in Burp Suite or use curl for observation:

```bash
curl -I "http://localhost:5100/options../../../etc/passwd"
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, 403 Forbidden, or similar error indicating the attempt to access `/etc/passwd` is blocked. A successful read of the file would be a critical vulnerability.  A redirect or other unexpected behavior also indicates a potential issue.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC03
**Name:** Path Traversal Attempt on `/admin` (Auth Server)
**Objective:** Identify injection points for path traversal in the observed `/admin` path.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe that attempting to access `/admin` returns a 500 error: `http://localhost:5100/admin`.
2. Attempt a simple directory traversal by appending `../../../etc/passwd` to the path: `http://localhost:5100/admin../../../etc/passwd`.

```bash
curl -I "http://localhost:5100/admin../../../etc/passwd"
```

**Expected Result:**  The request should return a 500 error, or similar indicating that the endpoint is still unreachable. A successful read of the file would be a critical vulnerability.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC04
**Name:** Parameter-Based Path Traversal Attempt - username field on `/login` (Auth Server)
**Objective:** Identify injection points for path traversal in the observed `username` parameter.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/Login` endpoint during reconnaissance is accessible via `http://localhost:5100/login`. This confirms the path exists and utilizes a POST request with a username parameter.
2.  Submit a POST request to `/Login` with the username field set to `../../../etc/passwd`, simulating login attempt. The form action is `http://localhost:5100/`.

```bash
curl -X POST \
  -d "username=../../../etc/passwd&password=test&force=true" \
  http://localhost:5100/login
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, or redirect to the login page. A successful read of `/etc/passwd` would be a critical vulnerability.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC05
**Name:** Parameter-Based Path Traversal Attempt - password field on `/login` (Auth Server)
**Objective:** Identify injection points for path traversal in the observed `password` parameter.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/Login` endpoint during reconnaissance is accessible via `http://localhost:5100/login`. This confirms the path exists and utilizes a POST request with a password parameter.
2. Submit a POST request to `/Login` with the password field set to `../../../etc/passwd`, simulating login attempt. The form action is `http://localhost:5100/`.

```bash
curl -X POST \
  -d "username=test&password=../../../etc/passwd&force=true" \
  http://localhost:5100/login
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, or redirect to the login page. A successful read of `/etc/passwd` would be a critical vulnerability.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC06
**Name:** URL Encoding Path Traversal Attempt on `/Login` (Auth Server)
**Objective:** Assess bypassing techniques using URL encoding in the observed `/login` path.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/Login` endpoint during reconnaissance is accessible via `http://localhost:5100/login`. This confirms the path exists.
2. Attempt a directory traversal with URL encoding of "../../../etc/passwd": `http://localhost:5100/login%2e%2e%2f%2e%2e%2fetc%2fpasswd`.

```bash
curl -I "http://localhost:5100/login%2e%2e%2f%2e%2e%2fetc%2fpasswd"
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, 403 Forbidden or similar error indicating the attempt to access `/etc/passwd` is blocked. A successful read of the file would be a critical vulnerability.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC07
**Name:** UTF-8 Encoding Path Traversal Attempt on `/Login` (Auth Server)
**Objective:** Assess bypassing techniques using UTF-8 encoding in the observed `/login` path.
**Target Components:** Auth Server, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/Login` endpoint during reconnaissance is accessible via `http://localhost:5100/login`. This confirms the path exists.
2. Attempt a directory traversal with UTF-8 encoding of "../../../etc/passwd" : `http://localhost:5100/login%c0%af%c0%af%c0%af%c0%afetc/passwd`.

```bash
curl -I "http://localhost:5100/login%c0%af%c0%af%c0%af%c0%afetc/passwd"
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, 403 Forbidden or similar error indicating the attempt to access `/etc/passwd` is blocked. A successful read of the file would be a critical vulnerability.
**Tools:** Burp Suite, curl

---

**ID:** WSTG-ATHZ-01-TC08
**Name:** Path Traversal Attempt on `/alive` (Main App)
**Objective:** Identify injection points for path traversal in the observed `/alive` path.
**Target Components:** Main App, Web Browser, File System
**Test Type:** Black-Box
**Steps:**

1.  Observe the `/alive` endpoint during reconnaissance is accessible via `http://localhost:5200/alive`. This confirms the path exists.
2. Attempt a simple directory traversal by appending `../../../etc/passwd` to the path: `http://localhost:5200/alive../../../etc/passwd`.

```bash
curl -I "http://localhost:5200/alive../../../etc/passwd"
```

**Expected Result:** The request should return a 400 Bad Request, 401 Unauthorized, 403 Forbidden, or similar error indicating the attempt to access `/etc/passwd` is blocked. A successful read of the file would be a critical vulnerability.  A redirect or other unexpected behavior also indicates a potential issue.
**Tools:** Burp Suite, curl

---
This set of tests covers basic path traversal attempts on observed endpoints and parameters. The absence of TLS configuration means that any sensitive data transmitted during a successful exploitation could be intercepted. Further testing might include fuzzing techniques with more complex payloads to identify additional vulnerabilities.