# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 3
- status: success
- started_at: 2026-01-27T21:59:21.705949
- generation_time_sec: 83.41
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (common to all test cases)**  
| Item | Description |
|------|-------------|
| **Access** | You must have a web‑browser session that has successfully authenticated against the *Auth Server* (`http://localhost:5100/`). The authentication cookie `X_CSRF-TOKEN-Qardia.Authentication` is required for any subsequent POSTs. |
| **Proxy** | All traffic must be routed through an intercepting proxy (Burp Suite, OWASP ZAP, or similar) so that you can view and modify request payloads in real‑time. |
| **Network** | The target host is reachable at `localhost` (or the Docker host `host.docker.internal`). No TLS is configured – all traffic is HTTP on ports 5100/5200. |

---

## Test Plan Overview

| WSTG ID | Name | Objective | Target Components | Coverage |
|---------|------|-----------|-------------------|----------|
| **WSTG-INPV-01‑001** | Enumerate input vectors on the login form | Identify all user‑supplied parameters that are reflected back by the application | Auth Server (Login endpoint) | ✅ |
| **WSTG-INPV-01‑002** | Test simple XSS payloads in each vector | Verify whether basic `<script>` injections survive rendering | Auth Server, Main App (`/alive` etc.) | ✅ |
| **WSTG-INPV-01‑003** | Test encoded XSS payloads (percent‑encoding) | Determine if the app performs proper encoding before output | Auth Server | ✅ |
| **WSTG-INPV-01‑004** | Test attribute‑value evasion (`" onfocus="alert(1)"`) | Check for improper sanitisation when values are inserted into HTML attributes | Auth Server | ✅ |
| **WSTG-INPV-01‑005** | Test HTTP Parameter Pollution (HPP) | Evaluate whether the app concatenates duplicate parameters, potentially bypassing filters | Auth Server | ✅ |
| **WSTG-INPV-01‑006** | Test XSS via hidden field (`__RequestVerificationToken`) | Confirm that hidden fields are also reflected or sanitized | Auth Server | ✅ |

*All test cases map to the **Auth Server** component (trust boundary: Application Server). The Main App is not expected to reflect user input on its public pages, but a sanity check against `/alive` ensures no accidental exposure.*

---

### Test Case Details

#### WSTG-INPV-01‑001  
**Name:** Enumerate login form input vectors  
**Objective:** Identify all user‑supplied parameters that are reflected back by the application.  
**Target Components:** Auth Server (`http://localhost:5100/`)  
**Test Type:** Black‑Box (no source code available)  

**Steps**
1. Open a browser session and log in using valid credentials.  
2. Intercept the POST request to `/` via the proxy.  
3. Record all form fields: `username`, `password`, `force`, `submitButton`, `__RequestVerificationToken`.  
4. For each field, note whether it is included verbatim in any subsequent response (e.g., error page, redirect).  

**Expected Result**  
- All parameters should be *not* echoed back in the HTML or JavaScript of any response.  
- If a parameter appears unescaped, mark as potential XSS vector.  

**Tools**  
- Burp Suite / OWASP ZAP (intercept & replay)  

---

#### WSTG-INPV-01‑002  
**Name:** Simple `<script>` payload test on login form fields  
**Objective:** Verify that basic script injection survives rendering.  
**Target Components:** Auth Server (`/`)  

**Steps**
1. Using the proxy, modify the `username` field to:  
   ```
   <script>alert('XSS')</script>
   ```  
2. Submit the form.  
3. Observe the response page in the browser.  

**Concrete Request Example (curl)**  
```bash
curl -v -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=%3Cscript%3Ealert('XSS')%3C/script%3E&password=Password123&force=true&__RequestVerificationToken=ABCDEF"
```

**Expected Result**  
- The alert dialog **must not** appear.  
- If it does, the login endpoint is vulnerable to reflected XSS.

**Tools**  
- Burp Suite (modify request)  

---

#### WSTG-INPV-01‑003  
**Name:** Percent‑encoded payload test  
**Objective:** Determine whether the application properly decodes and re‑encodes user input before output.  
**Target Components:** Auth Server (`/`)  

**Steps**
1. Replace `username` with a percent‑encoded script:  
   ```
   %3Cscript%3Ealert(document.cookie)%3C/script%3E
   ```  
2. Submit the form and watch for execution.  

**Concrete Request Example (curl)**  
```bash
curl -v -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=%253Cscript%253Ealert(document.cookie)%253C/script%253E&password=Password123"
```

**Expected Result**  
- No script execution.  
- If the payload is decoded and executed, a reflected XSS vulnerability exists.

**Tools**  
- Burp Suite (intercept & modify)  

---

#### WSTG-INPV-01‑004  
**Name:** Attribute‑value evasion test (`onfocus` trick)  
**Objective:** Check for improper sanitisation when values are injected into HTML attributes.  
**Target Components:** Auth Server (`/`)  

**Steps**
1. Set `username` to:  
   ```
   " onfocus="alert(1)
   ```  
2. Submit and verify if the alert fires when the input gains focus.

**Concrete Request Example (curl)**  
```bash
curl -v -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=" onfocus="alert(1)&password=Password123'
```

**Expected Result**  
- No alert should appear.  
- If it does, the form rendering is unsafe.

**Tools**  
- Burp Suite (modify request)  

---

#### WSTG-INPV-01‑005  
**Name:** HTTP Parameter Pollution (HPP) test  
**Objective:** Verify whether duplicate parameters are concatenated, potentially bypassing filters.  
**Target Components:** Auth Server (`/`)  

**Steps**
1. Craft a POST with two `username` fields:  
   ```
   username=normal&username=%3Cscript%3Ealert(2)%3C/script%3E
   ```  
2. Submit and observe whether the second value is processed.

**Concrete Request Example (curl)**  
```bash
curl -v -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode 'username=normal' \
  --data-urlencode 'username=%3Cscript%3Ealert(2)%3C/script%3E'
```

**Expected Result**  
- The application should process only the first value or reject duplicates; the alert must not fire.  
- If both values are processed, HPP bypass is possible.

**Tools**  
- Burp Suite (manual request construction)  

---

#### WSTG-INPV-01‑006  
**Name:** Hidden field injection test (`__RequestVerificationToken`)  
**Objective:** Ensure hidden CSRF tokens are not reflected or executed.  
**Target Components:** Auth Server (`/`)  

**Steps**
1. Replace the `__RequestVerificationToken` value with a script:  
   ```
   <script>alert('csrf')</script>
   ```  
2. Submit and check for execution.

**Concrete Request Example (curl)**  
```bash
curl -v -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=admin&password=Password123&force=true&__RequestVerificationToken=%3Cscript%3Ealert(%27csrf%27)%3C/script%3E'
```

**Expected Result**  
- No alert should fire.  
- If it does, the hidden field is improperly handled.

**Tools**  
- Burp Suite (modify request)  

---

## Coverage Matrix

| Objective | Test Cases |
|-----------|------------|
| Enumerate input vectors | WSTG-INPV‑01‑001 |
| Basic XSS payloads | WSTG-INPV‑01‑002 |
| Encoded payloads | WSTG-INPV‑01‑003 |
| Attribute‑value evasion | WSTG-INPV‑01‑004 |
| HPP bypass | WSTG-INPV‑01‑005 |
| Hidden field injection | WSTG-INPV‑01‑006 |

All objectives receive at least one dedicated test case, satisfying the coverage requirement.

---

### Notes & References

- The **XSS Filter Evasion Cheat Sheet** (OWASP) is referenced in test cases 002–004 to justify the choice of payloads.  
- No additional input vectors were invented; all tested fields are derived from the observed login form.  
- All requests are performed over HTTP, reflecting the real deployment state where TLS is not configured.  

---