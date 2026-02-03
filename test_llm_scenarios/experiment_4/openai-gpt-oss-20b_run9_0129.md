# Security Scenario Generation Output

- experiment: 4
- model: openai/gpt-oss-20b
- run: 9
- date: 0129
- status: success
- started_at: 2026-01-29T10:34:07.251872
- generation_time_sec: 52.95
- temperature: 0.95

---

<|channel|>analysis<|message|>Need produce 10+ scenarios.<|end|><|start|>assistant<|channel|>final<|message|>## Security Test Scenarios – Project Phoenix

| # | Scenario ID | Name | Threat Category | Interface (Attack Start) | Data Flow(s) Involved | Attack Vector (Step‑by‑step) |
|---|-------------|------|-----------------|---------------------------|-----------------------|--------------------------------|
| 1 | **PHX‑001** | *Active Directory Credential Replay* | Spoofing | Human User → Authentication Service | Auth info ↔ Authentication Service | 1. Capture AD SSO token via network sniffing on the hospital LAN (e.g., ARP spoof). 2. Re‑inject captured token into a different browser session. 3. Authenticate as another clinician and access patient studies. |
| 2 | **PHX‑002** | *Man‑in‑The‑Middle of PACS Query* | Tampering / Information Disclosure | Storage Service ↔ PACS | Query/Retrieve/Store (PACS) | 1. Deploy a rogue DHCP server to hijack the gateway for the storage server. 2. Intercept DICOM query packets. 3. Modify the request payload to retrieve a different patient’s study ID, or inject false metadata into the response. |
| 3 | **PHX‑003** | *Unauthorized File System Read* | Information Disclosure | Project Phoenix Web API → Server File System (Temp Cache) | Storage service ↔ Server File System | 1. Exploit an unvalidated path traversal in the web API endpoint that serves cached DICOM files. 2. Request `../config/secret.cfg` or other protected files. 3. Retrieve AD group membership, license keys, or other sensitive config data. |
| 4 | **PHX‑004** | *Replay of License Validation* | Repudiation / Elevation of Privilege | Project Phoenix Web API ↔ License Server | License request/response | 1. Capture a valid license validation packet from a legitimate client. 2. Replay the packet to the license server at a later time, forging a “new” session. 3. Bypass licensing checks and use the application on an unauthorized machine. |
| 5 | **PHX‑005** | *Cross‑Site Request Forgery (CSRF) to Trigger Study Export* | Spoofing / Information Disclosure | Web Browser ↔ Project Phoenix Web API | Interaction GUI → API | 1. Craft a malicious web page that auto‑submits a POST request to the export endpoint while the user is logged in. 2. Trigger download of patient reports (PDF/XML/CSV) without user consent. |
| 6 | **PHX‑006** | *Denial‑of‑Service via DICOM Flood* | Denial of Service | Storage Service ↔ PACS / US Modality | Query/Retrieve/Store (PACS, US) | 1. Send a large volume of malformed or oversized DICOM queries to the storage service. 2. Exhaust CPU/memory or file descriptors, causing the storage service to crash or become unresponsive. |
| 7 | **PHX‑007** | *Privilege Escalation via Misconfigured File Permissions* | Elevation of Privilege | Storage Service → Server File System | Temporary DICOM Cache | 1. Identify a directory (e.g., `/var/phx/cache/`) with world‑writable permissions. 2. Upload a malicious script or replace a cached study file with one that contains embedded malware. 3. Trigger execution via the web API when a clinician opens the study, compromising the client workstation. |
| 8 | **PHX‑008** | *Tampering of Study Metadata in Transit* | Tampering / Information Disclosure | Storage Service ↔ PACS | Query/Retrieve/Store (PACS) | 1. Intercept DICOM responses using a MITM proxy on the LAN. 2. Alter patient identifiers or study descriptions before forwarding to the storage service. 3. Cause clinicians to view incorrect patient data, leading to misdiagnosis. |
| 9 | **PHX‑009** | *Phishing of AD Credentials via Fake Login Page* | Spoofing / Information Disclosure | Web Browser → Authentication Service | Auth info ↔ Authentication Service | 1. Host a replica of the login page on an internal domain name (e.g., `phx-login.hospital.local`). 2. Trick clinicians into entering their AD credentials, which are captured by the attacker. 3. Use stolen credentials to access sensitive studies from another workstation. |
|10 | **PHX‑010** | *Replay of Study List Request for Unauthorized Access* | Repudiation / Spoofing | Project Phoenix Web API ↔ Studylist Service | Auth info → Studylist Service | 1. Capture a valid study list request containing an AD token. 2. Replay the request to the web API after the user has logged out. 3. Obtain a cached study list for a different user, enabling data leakage. |
|11 | **PHX‑011** | *Exfiltration via Client‑Side Downloads* | Information Disclosure | Web Browser → Client File System | Downloaded PDF/XML/CSV files | 1. Use a malicious browser extension or script injected into the client machine (e.g., through a compromised workstation). 2. Automatically copy downloaded reports to an external USB device or cloud storage, bypassing internal audit logs. |
|12 | **PHX‑012** | *Denial of Service by Exhausting PACS Storage* | Denial of Service | Storage Service ↔ PACS | Store requests | 1. Send a large number of “store” DICOM files with the same patient ID but different series to fill up PACS storage quota. 2. Prevent legitimate uploads, causing workflow interruption and potential regulatory non‑compliance. |

### Prioritisation Rationale

| Priority | Reasoning |
|----------|-----------|
| **High** | PHX‑001 (AD credential replay), PHX‑003 (config file read), PHX‑005 (CSRF export), PHX‑008 (metadata tampering) – direct patient data exposure or misdiagnosis. |
| **Medium** | PHX‑002 (PACS MIM), PHX‑006 (DICOM flood), PHX‑007 (file permission escalation), PHX‑009 (phishing AD creds). |
| **Low** | PHX‑004 (license replay), PHX‑010 (study list replay), PHX‑011 (client exfiltration), PHX‑012 (PACS storage exhaustion). |

These scenarios target the most critical assets: patient imaging data, clinical reports, and authentication mechanisms. Each scenario is grounded in the DFD trust boundaries and data flows provided, ensuring relevance to the on‑premise, single‑tenant deployment model described.