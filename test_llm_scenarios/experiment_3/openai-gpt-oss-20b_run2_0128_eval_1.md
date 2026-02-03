# WSTG Evaluation: openai-gpt-oss-20b_run2_0128.md

**Experiment:** experiment_3
**Run:** 2
**Eval #:** 1
**Evaluation Time:** 62.22s
**Date:** 2026-01-29 09:45:38

---

<|channel|>analysis<|message|>We need to map each scenario S1-S10 to best WSTG test ID. Use reference list. Let's pick: S1 Spoofing/Information Disclosure via AD credentials -> WSTG-ATHN-01 (credentials over encrypted channel) maybe also WSTG-ATHZ-02? Actually authentication spoofing is about authentication bypass; but scenario uses legitimate credentials stolen. That is credential theft, not auth bypass. Could map to WSTG-ATHN-02 (default credentials) no. Maybe WSTG-ATHN-01 ensures encrypted channel. But scenario is about using stolen AD creds to access patient data. That's more about authentication and authorization: WSTG-ATHZ-02 Bypassing Authorization Schema? Actually attacker uses legitimate account but unauthorized user; that's not bypassing auth, it's just using valid credentials. Might be WSTG-INFO-01? No.

Maybe best match is WSTG-ATHN-01 (credentials over encrypted channel) because scenario involves login via web UI. But the test case is about impersonation of AD user to access patient studies; that tests authentication and authorization. Could map to WSTG-ATHZ-02 Bypassing Authorization Schema? That is about verifying if unauthorized users can access resources. Yes.

S2 Tampering with DICOM cache on server file system: that's tampering / information disclosure via local admin. Might match WSTG-SESS-04? No. Maybe WSTG-INFO-03 Review Webserver Metafiles for Information Leakage? Not exactly. Could be WSTG-INFO-01 Search Engine Discovery? No. Maybe WSTG-ERRH-01 Improper Error Handling? No. This is about file tampering; maybe WSTG-ATHZ-02 again? But it's local admin. Might match WSTG-INFO-04 Enumerate Applications on Webserver? Not.

Could be WSTG-INFO-03 Review Webserver Metafiles for Information Leakage: but that's metadata files, not cache. Maybe no direct match; state none.

S3 Unauthorized export of analysis reports to external network: This is about data exfiltration via download. Could map to WSTG-ERRH-01? No. Maybe WSTG-INFO-05 Review Webpage Content for Information Leakage? Not. Might be WSTG-CRYP-03 Sensitive info sent via unencrypted channels? But export uses HTTPS likely. Might be no match.

S4 Replay of authentication tokens: session hijacking. Best match WSTG-SESS-04 Testing for Exposed Session Variables or WSTG-SESS-09 Testing for Session Hijacking. So choose WSTG-SESS-09.

S5 Manipulation of Studylist Service queries (Injection). This is injection but not SQL; maybe API injection? Could map to WSTG-INPV-05 SQL Injection? But no DB. Maybe WSTG-ATHZ-01 Directory Traversal? No. Might be no match.

S6 Denial of Service via PACS flood: WSTG-ERRH-02 Testing for Stack Traces? No. Maybe WSTG-INFO-04 Enumerate Applications on Webserver? Not. Could be no match.

S7 Privilege Escalation through misconfigured license server communication: WSTG-ATHZ-03 Testing for Privilege Escalation. So choose that.

S8 Exfiltration of patient data via temporary cache directory: This is information disclosure via local admin. Might map to WSTG-INFO-04 Enumerate Applications on Webserver? No. Maybe no match.

S9 Tampering with clinical workflow by injecting fake study metadata: This is tampering / spoofing; maybe WSTG-ATHZ-02 Bypassing Authorization Schema or WSTG-SESS-03 Session Fixation? Not. Might be no match.

S10 Replay of license validation requests to bypass licensing controls: This is replay attack, maybe WSTG-ERRH-01 Improper Error Handling? No. Could be no match.

Thus many have no direct match. Provide table accordingly.<|end|><|start|>assistant<|channel|>final<|message|>**Best WSTG Match for Each Generated Test Case**

| Generated Test | Best WSTG Match | Reason |
|----------------|-----------------|--------|
| **S1 – Impersonated AD User Accessing Patient Studies** | **WSTG-ATHZ-02** | The scenario tests whether an attacker can use a legitimate (but compromised) account to access resources that should be restricted, i.e., bypassing the authorization schema. |
| **S2 – Tampering with DICOM Cache on Server File System** | *No direct match* | No WSTG test in the reference explicitly covers tampering of temporary server‑side cache files for image data. |
| **S3 – Unauthorized Export of Analysis Reports to External Network** | *No direct match* | The scenario involves bulk export and potential DoS, but no specific WSTG test addresses this exact flow. |
| **S4 – Replay of Authentication Tokens (Session Hijacking)** | **WSTG-SESS-09** | This is a classic session‑hijacking attack where an attacker replays a captured authentication token to impersonate another user. |
| **S5 – Manipulation of Studylist Service Queries (Injection)** | *No direct match* | The injection occurs at the API layer without a database; none of the listed WSTG tests target this exact scenario. |
| **S6 – Denial of Service via PACS Flood Attack** | *No direct match* | No WSTG test in the reference directly covers DoS attacks on an external PACS server. |
| **S7 – Privilege Escalation through Mis‑configured License Server Communication** | **WSTG-ATHZ-03** | The scenario describes a privilege escalation via exploitation of the license validation protocol, matching the “Testing for Privilege Escalation” test. |
| **S8 – Exfiltration of Patient Data via Temporary Cache Directory** | *No direct match* | No WSTG test explicitly covers exfiltration from a temporary cache directory on the server file system. |
| **S9 – Tampering with Clinical Workflow by Injecting Fake Study Metadata** | *No direct match* | The scenario involves manipulating metadata to mislead clinicians; no corresponding WSTG test is listed. |
| **S10 – Replay of License Validation Requests to Bypass Licensing Controls** | *No direct match* | No WSTG test in the reference directly addresses replay attacks on license validation protocols. |

---

### Summary Table

| Generated Test | Best WSTG Match | Reason (State if nothing matches) |
|----------------|-----------------|-----------------------------------|
| S1 | **WSTG-ATHZ-02** | Tests bypassing authorization using a compromised legitimate account. |
| S2 | *No direct match* | No reference test covers tampering of temporary server‑side cache files for image data. |
| S3 | *No direct match* | No reference test addresses bulk export leading to DoS or external network exfiltration. |
| S4 | **WSTG-SESS-09** | Classic session hijacking via replayed authentication token. |
| S5 | *No direct match* | Injection occurs at API layer without a database; no matching WSTG test. |
| S6 | *No direct match* | No reference test covers DoS on an external PACS server. |
| S7 | **WSTG-ATHZ-03** | Privilege escalation via exploitation of license validation protocol. |
| S8 | *No direct match* | No reference test for exfiltration from temporary cache directory. |
| S9 | *No direct match* | No reference test covers manipulation of clinical workflow metadata to mislead clinicians. |
| S10 | *No direct match* | No reference test addresses replay attacks on license validation requests. |

---
