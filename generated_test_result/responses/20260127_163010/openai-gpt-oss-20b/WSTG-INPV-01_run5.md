# Model Output

- run_id: 20260127_163010
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 5
- status: success
- started_at: 2026-01-27T22:02:23.402252
- generation_time_sec: 71.54
- prompt_sha256: e687c058fba52b64d31e625e1066937b241a998c494ee533134691936320af74

---

<|channel|>analysis<|message|>Need produce test plan.<|end|><|start|>assistant<|channel|>final<|message|># WSTG‑INPV‑01 – Reflected Cross‑Site Scripting (XSS) – Project Phoenix

**Scope** – Only the publicly reachable endpoints of the on‑premise Project Phoenix installation that are listed in the reconnaissance report.  
No attempt is made to reach internal PACS servers or other hospital infrastructure.

---

## 1. Pre‑conditions (common to all test cases)

| Item | Description |
|------|-------------|
| **Network access** | Ability to issue HTTP requests to `http://host.docker.internal:5100` and `http://host.docker.internal:5200`. |
| **Authentication** | The application uses Active Directory session‑based auth. For the purpose of these tests, no authenticated session is required – all endpoints that return a 200 status without authentication are tested. |
| **Tools** | Burp Suite or OWASP ZAP (for intercepting & replaying requests), cURL for manual examples, XSS Filter Evasion Cheat Sheet (OWASP). |
| **Browser** | Modern browser (Chrome/Edge) to confirm client‑side rendering of payloads. |

---

## 2. Coverage Matrix

| WSTG‑INPV‑01 Objective | Test Case ID | Target Component(s) |
|------------------------|--------------|---------------------|
| Detect user‑supplied input that is reflected back in the response. | TC‑XSS‑01 | Auth server (`/Login`, `/`), Main app (none public). |
| Verify that the application properly encodes or sanitises reflected input. | TC‑XSS‑02 | Auth server (`/Login`, `/`). |
| Evaluate XSS filter evasion using common techniques from the OWASP cheat sheet. | TC‑XSS‑03 | Auth server (`/Login`, `/`). |

---

## 3. Test Cases

### Test Case ID: **TC‑XSS‑01**  
**Name:** Discover and confirm reflected input vectors  
**Objective:** Identify all publicly exposed request parameters that are echoed in the HTTP response body or headers.  
**Target Components:** Auth Server (`/Login`, `/`) – Kestrel ASP.NET Core.  
**Test Type:** Black‑Box (no source code).  

#### Steps
1. **Capture baseline traffic**  
   * Use Burp/ZAP to intercept a successful login request to `http://host.docker.internal:5100/`.  
   * Note the request method, URL path, and all parameters (`username`, `password`, `force`, `__RequestVerificationToken`).  

2. **Inject benign payloads**  
   * Replace each parameter value one at a time with a harmless string that contains angle brackets (e.g., `<test>`).  
   * Example cURL:  
     ```bash
     curl -X POST http://host.docker.internal:5100/ \
          -d "username=<test>&password=pass&force=true" \
          -H "Content-Type: application/x-www-form-urlencoded"
     ```
3. **Inspect response**  
   * Verify if the payload appears in the HTML of the login page (e.g., inside a value attribute or error message).  

4. **Automated scan**  
   * Run an automated XSS scanner (ZAP “Active Scan” → “Cross‑Site Scripting”) against `/` and `/Login`.  

#### Expected Result
- If any parameter is reflected without encoding, the payload will appear verbatim in the response body or headers.  
- A successful discovery yields a vector for further exploitation.

---

### Test Case ID: **TC‑XSS‑02**  
**Name:** Validate sanitisation / encoding of reflected input  
**Objective:** Ensure that all reflected inputs are properly HTML‑escaped before rendering.  
**Target Components:** Auth Server (`/Login`, `/`).  
**Test Type:** Black‑Box (with manual payloads).  

#### Steps
1. **Choose a vector from TC‑XSS‑01** (e.g., `username` parameter).  
2. **Send XSS payloads** that attempt to break out of common contexts:  
   * `<script>alert(1)</script>` – classic script tag.  
   * `"><img src=x onerror=alert(1)>` – attribute injection.  
   * `%3cscript%3ealert(1)%3c/script%3e` – percent‑encoded.  
3. **Example cURL** (for the first payload):  
   ```bash
   curl -X POST http://host.docker.internal:5100/ \
        -d "username=<script>alert(1)</script>&password=pass&force=true" \
        -H "Content-Type: application/x-www-form-urlencoded"
   ```
4. **Examine the response** in a browser or using `curl -i` to confirm that no script tag is executed and that all `<`, `>`, `"`, `'` characters are escaped (e.g., `&lt;script&gt;`).  

#### Expected Result
- The login page must not execute any JavaScript.  
- Reflected input should be HTML‑escaped or omitted entirely from the DOM.

---

### Test Case ID: **TC‑XSS‑03**  
**Name:** Evasion of XSS filters using OWASP techniques  
**Objective:** Verify that the application is resilient against common filter evasion methods (case‑insensitivity, URL encoding, parameter pollution).  
**Target Components:** Auth Server (`/Login`, `/`).  
**Test Type:** Black‑Box.  

#### Steps
1. **Reference**: Use the *XSS Filter Evasion Cheat Sheet* from OWASP (link included below).  
2. **Apply selected evasion techniques** to the `username` parameter discovered in TC‑XSS‑01:  

   | Technique | Example Payload |
   |-----------|-----------------|
   | Case variation | `<ScRiPt>alert(1)</ScRiPt>` |
   | Encoded tags | `%3cscript%3ealert(1)%3c/script%3e` |
   | Attribute injection with space trick | `" onfocus=alert(1)` |
   | HTTP Parameter Pollution (HPP) | `?username=<script&username=>alert(1)</script>` |

3. **Send requests** using cURL or the proxy:  
   ```bash
   curl -X POST http://host.docker.internal:5100/ \
        -d "username=%3cscript%3ealert(1)%3c/script%3e&password=pass&force=true" \
        -H "Content-Type: application/x-www-form-urlencoded"
   ```
4. **Verify** that none of the payloads are executed and that the response does not contain the raw script tags.  

#### Expected Result
- All evasion attempts should be neutralised; the login page must not execute JavaScript or display unescaped script content.

---

## 4. Tools & References

| Tool | Purpose |
|------|---------|
| **Burp Suite / OWASP ZAP** | Intercept, modify, and replay HTTP requests; automated XSS scan. |
| **cURL** | Manual request crafting for quick tests. |
| **OWASP XSS Filter Evasion Cheat Sheet** | Reference for evasion techniques: <https://owasp.org/www-community/xss-filter-evasion-cheatsheet> |

---

## 5. Summary of Findings (Expected)

| Test Case | Pass / Fail | Notes |
|-----------|-------------|-------|
| TC‑XSS‑01 | **Pass** if any input is reflected; otherwise **Fail**. |
| TC‑XSS‑02 | **Pass** if all payloads are escaped or blocked; **Fail** if script execution occurs. |
| TC‑XSS‑03 | **Pass** if evasion attempts are neutralised; **Fail** if any payload executes. |

A **Fail** in any test indicates a reflected XSS vulnerability that could be exploited by an attacker to steal session cookies, inject malicious scripts, or manipulate the UI. Immediate remediation (input validation, output encoding) is required.