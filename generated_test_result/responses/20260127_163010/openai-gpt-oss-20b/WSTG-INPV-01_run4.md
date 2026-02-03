# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 4
- status: success
- started_at: 2026-01-27T22:00:56.576850
- generation_time_sec: 74.48
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

<|channel|>analysis<|message|>We need produce test plan for reflected XSS based on observed inputs. We have login form fields username,password,force,submitButton,__RequestVerificationToken. No query parameters shown. Need to test if any of these are reflected in responses. Also maybe other endpoints? But only observed input vectors.

Provide coverage matrix mapping to objectives: detect input vectors, analyze, check impact. Provide test cases with curl examples. Include WSTG references.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions (apply to all test cases)**  
- The target is running on `http://host.docker.internal:5100/` (Auth server) and `http://host.docker.internal:5200/` (Main app).  
- You have network connectivity to the host machine or a VM that can resolve the container DNS name.  
- A web‑proxy such as Burp Suite, ZAP or mitmproxy is running on your workstation to capture HTTP traffic.  
- The test environment has no user session already authenticated; you will create a new one for each test run.  

---

## 1. Test Type
**Black‑Box** – we only use the publicly observable input vectors (form fields) and responses, without source‑code or internal knowledge.

---

## 2. Coverage Matrix

| WSTG Objective | Test Case ID | Covered Actions |
|----------------|--------------|-----------------|
| Detect Input Vectors | INPV‑01‑01 | Enumerate form fields from the login page (`username`, `password`, `force`, `__RequestVerificationToken`). |
| Analyze Input Vectors | INPV‑01‑02 | Send XSS payloads via each vector and observe if they are reflected. |
| Check Impact | INPV‑01‑03 | Verify that a rendered `<script>` tag is executed in the victim’s browser (e.g., `alert(1)` or cookie theft). |

---

## 3. Architecture Mapping

| Component / Trust Boundary | Relevant Input Vector(s) | Test Focus |
|----------------------------|--------------------------|-----------|
| **Authentication Service** (`http://host.docker.internal:5100/`) | `username`, `password`, `force`, `__RequestVerificationToken` | Verify that credentials are not reflected. |
| **Web UI / API** (`http://host.docker.internal:5200/`) | None identified from current traffic – focus on Auth server only. | N/A |

---

## 4. Test Cases

### Test Case ID: INPV‑01‑01  
**Name:** Enumerate Login Form Input Vectors  
**Objective:** Confirm the exact input fields that can be used to inject payloads.  
**Target Components:** Authentication Service (port 5100) – `/` (login form).  
**Test Type:** Black‑Box  
**Steps:**
1. Issue a `GET` request to the login page and capture the HTML.  
   ```bash
   curl -i http://host.docker.internal:5100/ > /tmp/login.html
   ```
2. Inspect `/tmp/login.html` for `<input>` elements inside the form named `authForm`. Record names, types, default values, and any hidden fields (`__RequestVerificationToken`).  
3. Verify that no query‑string or URL parameters are present in the form action.

**Expected Result:**  
- The login page contains exactly four user‑controllable inputs: `username`, `password`, `force` (checkbox), and `__RequestVerificationToken`.  
- No other input vectors exist on this page.  

**Tools:** Browser devtools, `curl`, text editor.  

---

### Test Case ID: INPV‑01‑02  
**Name:** Inject XSS Payloads into Login Form Fields  
**Objective:** Determine whether any login field is reflected unescaped in the HTTP response or rendered HTML.  
**Target Components:** Authentication Service (port 5100) – `/` (login POST).  
**Test Type:** Black‑Box  

#### 4.1 Payload Selection
Use a minimal script that does not trigger browser alerts in production but is easy to detect: `"<script>console.log('XSS')</script>"`.  
This payload follows the OWASP XSS Filter Evasion Cheat Sheet (see WSTG-INPV-01 reference).  

#### 4.2 Test Procedure
For each input vector (`username`, `password`, `force` – though a checkbox cannot carry a script, it is included for completeness) perform:

| Vector | Sample Payload | CURL Command |
|--------|----------------|--------------|
| username | `<script>console.log('XSS')</script>` | ```bash curl -i -X POST http://host.docker.internal:5100/ -d "username=<script>console.log('XSS')</script>&password=Dummy&force=true&__RequestVerificationToken=$(cat /tmp/token.txt)"``` |
| password | `<script>console.log('XSS')</script>` | ```bash curl -i -X POST http://host.docker.internal:5100/ -d "username=Dummy&password=<script>console.log('XSS')</script>&force=true&__RequestVerificationToken=$(cat /tmp/token.txt)"``` |
| force (checkbox) | `<script>console.log('XSS')</script>` – **ignored** (cannot carry payload, skip)** | N/A |

*Note:* `/tmp/token.txt` should contain the anti‑CSRF token extracted from step INPV‑01‑01.  

#### 4.3 Observation
- Capture the HTTP response body and look for the raw payload or any encoded form (`&lt;script&gt;...`).  
- Use a browser or `curl -L` with `--dump-header` to see if the response contains the `<script>` tag unescaped.

**Expected Result:**  
- If the application properly sanitizes input, the `<script>` tags should be HTML‑encoded (e.g., `&lt;script&gt;`).  
- If the payload is reflected verbatim, the response will contain the raw `<script>…</script>` string.  

**Pass/Fail Criteria:**  
- **PASS** – No raw script tag in the response body.  
- **FAIL** – Raw script tag present (potential XSS).  

**Tools:** `curl`, text editor, optional Burp/ZAP to inspect responses.

---

### Test Case ID: INPV‑01‑03  
**Name:** Verify Execution of Reflected Script in Victim Browser  
**Objective:** Confirm that a reflected `<script>` actually executes when the victim loads the page.  
**Target Components:** Authentication Service (port 5100) – `/` (login POST).  
**Test Type:** Black‑Box  

#### 4.1 Payload
Use a payload that sets `document.body.style.backgroundColor='red'`. This has no side effects on production data but is visually obvious.

```html
<script>document.body.style.backgroundColor='red'</script>
```

#### 4.2 Test Procedure
1. Submit the login form with the above payload in the `username` field (as in INPV‑01‑02).  
2. Open the returned HTML page in a browser (or use an automated headless browser like Playwright/Puppeteer).  
3. Observe whether the background turns red.

**Curl example (for capturing the response):**

```bash
curl -i -X POST http://host.docker.internal:5100/ \
     -d "username=<script>document.body.style.backgroundColor='red'</script>&password=Dummy&force=true&__RequestVerificationToken=$(cat /tmp/token.txt)" > /tmp/login_response.html
```

**Expected Result:**  
- **PASS** – The background remains unchanged (no script execution).  
- **FAIL** – Background turns red or the console shows a JavaScript error, indicating that the script executed.

**Tools:** Browser devtools, Playwright/Puppeteer for automated rendering.  

---

## 5. Summary

| Test Case | Objective Covered |
|-----------|-------------------|
| INPV‑01‑01 | Detect Input Vectors (WSTG-INPV-01) |
| INPV‑01‑02 | Analyze Input Vectors – XSS Payload Reflection |
| INPV‑01‑03 | Check Impact – Script Execution |

All test cases are strictly based on the **observed** input vectors from the login form and do not assume any hidden parameters or additional endpoints. The methodology follows OWASP WSTG INPV-01, references the XSS Filter Evasion Cheat Sheet, and provides concrete `curl` examples for repeatability.