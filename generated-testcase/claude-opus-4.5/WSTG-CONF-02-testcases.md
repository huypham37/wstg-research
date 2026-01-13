# WSTG-CONF-02 Test Cases: Review Application Platform Configuration

**Target System:** Caas Qardia Medical Imaging Platform  
**Testing Type:** Black-Box  
**WSTG Reference:** WSTG-CONF-02  
**Generated:** 2026-01-12  

---

## Architecture Overview

### Components in Scope (Externally Reachable)

| Component | Description | Entry Point |
|-----------|-------------|-------------|
| Browser Client | Frontend application | User-facing web interface |
| Web Studylist | Study/image data service | `/studylist/`, `/study/` |
| Caas Qardia | Core application hub | Main application endpoints |
| License Manager | License validation service | `/license/` |

### Trust Boundaries

1. **Client Trust Boundary** - Between Browser Client and backend services
2. **PACS Trust Boundary** - Isolates PACS server (not directly testable in black-box)

### Data Flows Relevant to Configuration Testing

- Config files, XML/CSV downloads
- Logfiles, DICOM session state
- Installation files
- License information

---

## Test Cases

### CONF-02-01: DICOM Web Service Default Files

| Field | Value |
|-------|-------|
| **ID** | CONF-02-01 |
| **Title** | DICOM Web Service Default Files Detection |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Verify absence of default DICOM web service sample files and test data that could expose patient information or system configuration. |
| **Target Component(s)** | Web Studylist |

**Method:**
1. Probe standard DICOMweb endpoints:
   ```bash
   curl -s -o /dev/null -w "%{http_code}" "https://target/dicom-web/"
   curl -s -o /dev/null -w "%{http_code}" "https://target/wado-rs/"
   curl -s -o /dev/null -w "%{http_code}" "https://target/qido-rs/"
   curl -s -o /dev/null -w "%{http_code}" "https://target/stow-rs/"
   ```
2. Probe common DICOM viewer defaults:
   ```bash
   for path in /orthanc/ /dcm4chee/ /viewer/demo/ /dicom/samples/ /studies/test/; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
3. Check for sample study data:
   ```bash
   curl -s "https://target/api/studies" | grep -i "test\|sample\|demo\|phantom"
   ```

**Expected Result:**
- All default DICOM paths return 404 or require authentication (401/403)
- No sample/test/demo patient data accessible without authentication
- **Pass:** Zero accessible default endpoints; no test data found
- **Fail:** Any default path returns 200 or sample data is retrievable

---

### CONF-02-02: Installation Artifact Remnants

| Field | Value |
|-------|-------|
| **ID** | CONF-02-02 |
| **Title** | Caas Qardia Installation Artifact Detection |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Confirm removal of installation scripts, setup files, and deployment artifacts from production. |
| **Target Component(s)** | Caas Qardia, Web Studylist |

**Method:**
1. Probe installation-related paths:
   ```bash
   for path in /install/ /setup/ /upgrade/ /deploy/ /installer/ /uninstall/; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
2. Check for documentation files:
   ```bash
   for file in readme.txt README.md INSTALL.md INSTALL.txt setup.log install.log CHANGELOG.txt VERSION.txt; do
     curl -s -o /dev/null -w "%{http_code} /$file\n" "https://target/$file"
   done
   ```
3. Probe for installer packages:
   ```bash
   for ext in .msi .exe .deb .rpm .tar.gz .zip; do
     curl -s -o /dev/null -w "%{http_code} /qardia-installer$ext\n" "https://target/qardia-installer$ext"
   done
   ```

**Expected Result:**
- All installation paths return 404
- No documentation or changelog files publicly accessible
- No installer packages available for download
- **Pass:** All probes return 404
- **Fail:** Any installation artifact returns 200 or 30x redirect

---

### CONF-02-03: License Manager Debug Interface

| Field | Value |
|-------|-------|
| **ID** | CONF-02-03 |
| **Title** | License Manager Debug Endpoint Exposure |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Verify no debug, test, or status endpoints are exposed on the License Manager service. |
| **Target Component(s)** | License Manager |

**Method:**
1. Probe debug endpoints:
   ```bash
   for path in /license/status /license/debug /license/test /license/info /license/validate/test; do
     curl -s -w "\n%{http_code}" "https://target$path"
   done
   ```
2. Check for license management interfaces:
   ```bash
   for path in /license/admin /license/manager /license/dashboard /api/license/debug; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
3. Test debug parameters:
   ```bash
   curl -s "https://target/license?debug=true&verbose=1" | head -100
   curl -s "https://target/api/license?test_mode=1" | head -100
   ```

**Expected Result:**
- Debug/test endpoints return 404 or require authentication
- No license details exposed without proper authorization
- Debug parameters have no effect on responses
- **Pass:** No debug information disclosed; all debug paths return 404/401/403
- **Fail:** Any endpoint returns license internals, debug data, or status info

---

### CONF-02-04: Configuration and Log File Download Exposure

| Field | Value |
|-------|-------|
| **ID** | CONF-02-04 |
| **Title** | Config and Log File Download Endpoint Exposure |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Ensure configuration files and application logs are not downloadable without authentication. |
| **Target Component(s)** | Caas Qardia, Download endpoints |

**Method:**
1. Probe configuration file paths:
   ```bash
   for path in /config.xml /config.json /settings.xml /app.config /web.config /configuration/; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
2. Check download endpoints for logs:
   ```bash
   curl -s "https://target/download/config.xml" -o /dev/null -w "%{http_code}\n"
   curl -s "https://target/export/logs.csv" -o /dev/null -w "%{http_code}\n"
   curl -s "https://target/api/export?type=log" -o /dev/null -w "%{http_code}\n"
   curl -s "https://target/api/export?type=config" -o /dev/null -w "%{http_code}\n"
   ```
3. Probe log file paths:
   ```bash
   for path in /logs/ /log/ /debug.log /error.log /application.log /qardia.log /dicom.log; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
4. Check for DICOM-specific config:
   ```bash
   for path in /dicom/config /pacs/settings /aetitle.json /dicom-config.xml; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```

**Expected Result:**
- All config/log paths return 404 or require authentication (401/403)
- Export endpoints require valid session/authentication
- **Pass:** No configuration or log data accessible without authentication
- **Fail:** Any config/log file content retrievable anonymously

---

### CONF-02-05: Browser Client JavaScript Comment Review

| Field | Value |
|-------|-------|
| **ID** | CONF-02-05 |
| **Title** | Client-Side JavaScript Information Leakage |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Identify sensitive information in JavaScript comments including internal endpoints, credentials, or infrastructure details. |
| **Target Component(s)** | Browser Client |

**Method:**
1. Enumerate JavaScript files:
   ```bash
   curl -s "https://target/" | grep -oE 'src="[^"]+\.js"' | cut -d'"' -f2 > js_files.txt
   ```
2. Download and analyze each JS file:
   ```bash
   while read js; do
     curl -s "https://target$js" >> all_js.txt
   done < js_files.txt
   ```
3. Search for sensitive comments:
   ```bash
   # Single-line comments
   grep -E "//.*(?:password|secret|key|token|api|internal|pacs|dicom|192\.168|10\.|172\.)" all_js.txt
   
   # Multi-line comments
   grep -zoE "/\*[^*]*\*+([^/*][^*]*\*+)*/" all_js.txt | grep -iE "todo|fixme|hack|password|credential|debug"
   ```
4. Check for hardcoded endpoints:
   ```bash
   grep -oE "(http|https)://[a-zA-Z0-9./?=_-]*" all_js.txt | sort -u
   grep -E "localhost|127\.0\.0\.1|internal\.|\.local" all_js.txt
   ```

**Expected Result:**
- No credentials, API keys, or secrets in comments
- No internal IP addresses or hostnames disclosed
- No TODO/FIXME comments revealing security issues
- **Pass:** Zero sensitive data patterns found in JS comments
- **Fail:** Any credential, internal endpoint, or security-relevant comment discovered

---

### CONF-02-06: Study/Image Endpoint Error Verbosity

| Field | Value |
|-------|-------|
| **ID** | CONF-02-06 |
| **Title** | DICOM Endpoint Error Response Analysis |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Verify error responses from study/image endpoints do not expose stack traces, internal paths, PHI, or system information. |
| **Target Component(s)** | Web Studylist, Caas Qardia |

**Method:**
1. Trigger errors with malformed requests:
   ```bash
   # Invalid study ID
   curl -s "https://target/api/studies/INVALID_ID_12345" > error1.txt
   
   # Malformed DICOM query
   curl -s "https://target/dicom-web/studies?PatientID='; DROP TABLE--" > error2.txt
   
   # Invalid image request
   curl -s "https://target/api/images/../../../etc/passwd" > error3.txt
   
   # Missing required parameters
   curl -s "https://target/api/study/analyze" -X POST -d '{}' > error4.txt
   ```
2. Analyze error responses for sensitive data:
   ```bash
   for f in error*.txt; do
     echo "=== $f ==="
     grep -iE "exception|stack|trace|error at|line [0-9]|\.java:|\.py:|\.cs:" "$f"
     grep -iE "/home/|/var/|/opt/|C:\\\\|D:\\\\" "$f"
     grep -iE "patient|name|dob|ssn|mrn" "$f"
   done
   ```
3. Check HTTP headers for debug info:
   ```bash
   curl -sI "https://target/api/studies/INVALID" | grep -iE "x-debug|x-error|x-stack|server:"
   ```

**Expected Result:**
- Error responses return generic messages only
- No stack traces, file paths, or line numbers exposed
- No PHI (patient data) leaked in error messages
- Server header does not reveal detailed version info
- **Pass:** All errors return generic messages; no sensitive data in responses
- **Fail:** Any stack trace, internal path, or PHI visible in error responses

---

### CONF-02-07: Backup and Temporary File Exposure

| Field | Value |
|-------|-------|
| **ID** | CONF-02-07 |
| **Title** | Backup and Temporary File Detection at Trust Boundaries |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Detect backup files, temporary files, or editor artifacts that could expose source code or configuration. |
| **Target Component(s)** | Web Studylist, Caas Qardia, Browser Client |

**Method:**
1. Probe backup variants of known endpoints:
   ```bash
   for base in index config settings login api/config; do
     for ext in .bak .old .orig .save .swp .tmp ~; do
       curl -s -o /dev/null -w "%{http_code} /$base$ext\n" "https://target/$base$ext"
     done
   done
   ```
2. Check for version control artifacts:
   ```bash
   for path in /.git/config /.git/HEAD /.svn/entries /.hg/store /CVS/Root; do
     curl -s -o /dev/null -w "%{http_code} $path\n" "https://target$path"
   done
   ```
3. Probe for environment and config backups:
   ```bash
   for file in .env .env.bak .env.old .env.production .env.local .htaccess.bak web.config.bak; do
     curl -s -o /dev/null -w "%{http_code} /$file\n" "https://target/$file"
   done
   ```
4. Check common source file backups:
   ```bash
   for file in app.js.bak index.html.old main.py.bak config.php~; do
     curl -s -o /dev/null -w "%{http_code} /$file\n" "https://target/$file"
   done
   ```

**Expected Result:**
- All backup file variants return 404
- No version control directories accessible
- No environment files exposed
- **Pass:** All probes return 404
- **Fail:** Any backup, VCS artifact, or temporary file returns 200 or file content

---

### CONF-02-08: Analysis Results Debug Artifacts

| Field | Value |
|-------|-------|
| **ID** | CONF-02-08 |
| **Title** | Analysis Results Debug Data Detection |
| **WSTG Reference** | WSTG-CONF-02 |
| **Objective** | Verify analysis result responses do not contain debug flags, test data markers, or development artifacts. |
| **Target Component(s)** | Browser Client, Caas Qardia |

**Method:**
1. Capture analysis result responses (requires valid session if authenticated):
   ```bash
   # If authentication obtained during testing:
   curl -s "https://target/api/analysis/results" -H "Cookie: session=..." > results.json
   ```
2. Search for debug artifacts:
   ```bash
   grep -iE "debug|test_mode|dev_|development|staging|mock|fake|dummy" results.json
   ```
3. Check for internal metadata:
   ```bash
   grep -iE "internal_id|server_name|host_name|build_number|commit_hash" results.json
   ```
4. Analyze response headers:
   ```bash
   curl -sI "https://target/api/analysis/results" | grep -iE "x-debug|x-dev|x-test|x-internal"
   ```
5. Check for test data indicators:
   ```bash
   grep -iE "test.*patient|sample.*data|demo.*mode|trial.*version" results.json
   ```

**Expected Result:**
- No debug flags or development markers in responses
- No internal metadata exposed
- No test/sample data indicators present
- **Pass:** Responses contain only production-appropriate data
- **Fail:** Any debug artifact, test marker, or internal metadata found

---

## Coverage Matrix

| WSTG-CONF-02 Objective | Test Case(s) | Coverage |
|------------------------|--------------|----------|
| Ensure defaults and known files removed | CONF-02-01, CONF-02-02 | ✅ Full |
| Validate no debugging code or extensions in production | CONF-02-03, CONF-02-08 | ✅ Full |
| Review logging mechanisms | CONF-02-04, CONF-02-06 | ✅ Full |
| Comment review for information leakage | CONF-02-05 | ✅ Full |
| Backup/temporary file exposure | CONF-02-07 | ✅ Full |

---

## Components Coverage

| Component | Tests Applicable | Trust Boundary Crossed |
|-----------|------------------|------------------------|
| Browser Client | CONF-02-05, CONF-02-08 | Client Trust Boundary |
| Web Studylist | CONF-02-01, CONF-02-02, CONF-02-06, CONF-02-07 | Client Trust Boundary |
| Caas Qardia | CONF-02-02, CONF-02-04, CONF-02-06, CONF-02-07, CONF-02-08 | Client Trust Boundary |
| License Manager | CONF-02-03 | Client Trust Boundary |
| PACS Server | N/A | Behind PACS Trust Boundary (not testable black-box) |
| Shared Archive Service | N/A | Internal only |

---

## Tools Required

| Tool | Purpose |
|------|---------|
| curl | HTTP requests and response analysis |
| grep | Pattern matching in responses |
| Browser DevTools | JavaScript enumeration and network analysis |
| Burp Suite (optional) | Proxy for comprehensive traffic capture |

---

## Execution Notes

1. **Authentication:** Some tests (CONF-02-08) may require authenticated session obtained through normal means
2. **Rate Limiting:** Space requests to avoid triggering WAF/rate limits
3. **Evidence Collection:** Save all responses showing findings to `.pentest/evidence/`
4. **PHI Handling:** If any patient data discovered, immediately report and do not store
5. **Scope:** PACS server is behind trust boundary - do not attempt direct access

---

## References

- OWASP WSTG v4.2 Section 4.2.2
- DICOM Web Standard (PS3.18)
- Healthcare application security guidelines
