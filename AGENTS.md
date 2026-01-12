# AGENTS.md - Agentic Coding Patterns for Pentest-CaaS

This guide provides agentic coding agents with patterns, conventions, and workflows specific to the pentest-caas repository.

---

## 1. PROJECT OVERVIEW

### 1.1 Purpose
Pentest-CaaS is a **Cloud-as-a-Service penetration testing automation framework** based on OWASP WSTG (Web Security Testing Guide) v4.2. It automates security testing across 12 phases with state management, evidence collection, and reporting.


### 1.3 Directory Structure
```
pentest-caas/
├── .pentest/                    # Campaign data (root of all operations)
│   ├── scripts/                 # Python automation & utilities
│   │   ├── wstg-4.1-info-gathering.py    # Main phase script
│   │   ├── 4.5.*.sh                      # Specialized test scripts
│   │   ├── config.json                   # Configuration
│   │   ├── trace_section.py              # Debugging tool
│   │   └── utils/                        # Reusable modules
│   │       ├── state_manager.py          # Task state tracking
│   │       ├── report_generator.py       # Results.md creation
│   │       ├── evidence_collector.py     # Evidence storage
│   │       └── campaign_updater.py       # Campaign.json updates
│   ├── tasks/                   # Task execution state & results
│   │   ├── 4.1-information-gathering/
│   │   ├── 4.2-configuration-testing/
│   │   └── ... (4.3-4.12)
│   ├── evidence/                # Collected evidence files
│   │   ├── http_logs/
│   │   ├── payloads/
│   │   ├── screenshots/
│   │   └── other/
│   ├── findings/                # Vulnerability reports
│   │   ├── vulnerabilities.md
│   │   ├── targets.json         # Discovery inventory
│   │   └── summary.md           # Executive summary
│   ├── campaign.json            # Campaign metadata & progress
│   ├── exploits/                # Exploit proof-of-concepts
│   └── skills/                  # Phase-specific knowledge files
├── ASVS.csv                     # ASVS Framework data
└── [git root files]

```

---

## 2. CORE PATTERNS & CONVENTIONS

### 2.1 WSTG Phase Structure



### 2.2 Task State Machine

Each task transitions through states tracked in `.pentest/tasks/{phase}/{task_id}/state.json`:

```
pending → in_progress → completed
              ↓
            failed
```

**State File Schema** (state.json):
```json
{
  "task_id": "4.1.2-fingerprint-webserver",
  "name": "fingerprint-webserver",
  "status": "completed",
  "started_at": "2026-01-05T08:26:19.155667",
  "completed_at": "2026-01-05T08:26:19.162071",
  "assigned_agent": "wstg-4.1-automation",
  "attempts": 1,
  "findings": [],
  "notes": []
}
```

### 2.3 Results Documentation Pattern

Each task produces `.pentest/tasks/{phase}/{task_id}/results.md` with standardized format:

```markdown
# Task Results

**Task ID**: {task_id}
**WSTG ID**: {wstg_id}
**Status**: {status}
**Agent**: {agent_name}
**Created**: {timestamp}

---

## Objective

{objective_description}

---

## Execution Log

_{timestamp}_ - Task initialized
_{timestamp}_ - {log_message}
_{timestamp}_ - Task execution completed

---

## Findings

- Finding 1: Description
- Finding 2: Description

---

## Evidence

- `evidence/http_logs/{filename}`
- `evidence/payloads/{filename}`
```

### 2.4 Campaign State Tracking

Campaign-level metadata in `.pentest/campaign.json`:

```json

{
  "target": "http://localhost:5200",
  "authorization_status": "AUTHORIZED",
  "current_phase": "complete",
  "progress": {
    "4.1-information-gathering": 100,
    "4.2-configuration-testing": 100,
    ...
  },
  "findings_summary": {
    "critical": 4,
    "high": 15,
    "medium": 15,
    "low": 11,
    "info": 32
  },
  "notes": ["Campaign milestone notes..."]
}
```
**CRITICAL**: `authorization_status` MUST be "AUTHORIZED" before any testing begins.

### 2.5 Evidence Collection Pattern

Evidence files are organized by type in `.pentest/evidence/`:

```
evidence/
├── http_logs/        # HTTP responses, headers
├── nmap/            # Nmap scan outputs
├── payloads/        # Test payloads used
├── screenshots/     # GUI screenshots
└── other/           # JSON, HTML, misc
```

**Naming Convention**:
```
{task_id}-{description}-{YYYYMMDD-HHMMSS}.{ext}

Example:
4.1.2-fingerprint-webserver-fingerprint-20260105-082619.txt
4.5.4-idor-test-payload-20260106-150234.json
```

---

## 4. PYTHON SCRIPT PATTERNS

### 4.1 Main Phase Script Template

All phase automation scripts follow this pattern (see `wstg-4.1-info-gathering.py`):

```python
#!/usr/bin/env python3
"""
WSTG 4.X - {Phase Name} Automation
Implements OWASP WSTG v4.2 Section 4.X tests
"""


## 6. TESTING WORKFLOW

### 6.1 Pre-Test Checklist

Before any agentic task execution:

1. **Verify Authorization**
   ```python
   with open(".pentest/campaign.json") as f:
       if json.load(f).get("authorization_status") != "AUTHORIZED":
           raise Exception("Testing not authorized")
   ```

2. **Verify Target Reachability**
   ```python
   response = requests.head(target, timeout=5)
   assert response.status_code < 500  # Target is responsive
   ```

3. **Check Campaign State**
   ```python
   campaign = campaign_updater.get_campaign_status()
   assert campaign["current_phase"] is not None
   ```

### 6.2 Task Execution Flow

```
1. Initialize task (state → in_progress)
   ↓
2. Create results.md with template
   ↓
3. Execute test logic
   ↓
4. Collect evidence (save files)
   ↓
5. Extract findings
   ↓
6. Update results.md (log, findings, evidence)
   ↓
7. Update state.json (completed)
   ↓
8. Update campaign.json (progress, summary)
   ↓
9. Mark task complete
```

### 6.3 Result Update Pattern

After each test:

```python
# 1. Append to execution log
self.report.append_log(task_id, "Tested endpoint /api/users")

# 2. Save evidence
evidence_path = self.evidence.save_http_response(task_id, response, "api-test")

# 3. Extract findings
findings = [
    "API returns user list without authentication",
    "Response includes sensitive fields: email, phone"
]

# 4. Update findings section
self.report.update_findings(task_id, findings)

# 5. Update evidence references
self.report.update_evidence(task_id, [evidence_path])

# 6. Update state
self.state.update_status(task_id, "completed")

# 7. Update campaign metrics
self.campaign.update_findings_summary("medium", increment=1)
```

---

## 9. COMMON AGENT WORKFLOWS

### 9.1 Add New Phase Automation

1. Create script: `.pentest/scripts/wstg-4.X-phase-name.py`
2. Define 10+ tasks with WSTG IDs
3. Implement test methods for each task
4. Use utility modules for state/evidence management
5. Handle authorization check in main()
6. Create skill file: `.pentest/skills/4.X-phase-name.md`

### 9.2 Add New Task to Existing Phase

1. Add task to `self.tasks` list in phase script
2. Implement `test_specific_task` method
3. Update skill documentation

### 9.3 Extend Evidence Collection

1. Use appropriate `EvidenceCollector` method
2. Save to correct subdirectory (http_logs, payloads, etc.)
3. Use naming convention with task_id prefix
4. Update results.md with evidence references

### 9.4 Track Finding Discovery

```python
# When finding discovered
self.campaign.update_findings_summary(severity, increment=1)
self.state.add_finding(task_id, finding_id)
self.report.update_findings(task_id, ["Finding description"])
```

---

## 10. DEBUG & TROUBLESHOOTING

### 10.1 Trace Section Execution

Use `trace_section.py` to debug specific sections:

```bash
python3 .pentest/scripts/trace_section.py --section 4.1 --verbose
```

### 10.2 Verify State Files

```bash
# Check task state
cat .pentest/tasks/4.1-information-gathering/4.1.2-fingerprint-webserver/state.json

# Check campaign progress
cat .pentest/campaign.json | jq '.progress'
```

### 10.3 Check Evidence Files

```bash
# List all evidence for a task
ls .pentest/evidence/*/4.1.2-*

# View HTTP response
cat .pentest/evidence/http_logs/4.1.2-fingerprint-server*.txt
```

### 10.4 Authorization Reset

If authorization check fails:

```bash
# Update campaign
cat > .pentest/campaign.json <<EOF
{
  "authorization_status": "AUTHORIZED",
  ...
}
EOF
```

---

## 11. SECURITY CONSIDERATIONS FOR AGENTS

### 11.1 Input Validation

```python
# Always validate target URL
from urllib.parse import urlparse
parsed = urlparse(target)
assert parsed.scheme in ["http", "https"]
assert parsed.netloc  # Has hostname
```

### 11.2 Authorization Check

```python
# ALWAYS verify authorization before testing
campaign_file = Path(base_path) / "campaign.json"
with open(campaign_file) as f:
    campaign = json.load(f)
    if campaign.get("authorization_status") != "AUTHORIZED":
        raise PermissionError("Testing not authorized")
```


---

## 12. EXTENSION POINTS FOR AGENTS

---

## 13. AGENT SKILLS

The framework uses OpenCode agent skills for reusable, on-demand instructions. Skills are loaded when needed using the `skill` tool.

### 13.1 Available Skills

#### Pentest Skill (`.opencode/skill/pentest/SKILL.md`)
**Core penetration testing framework**
- OWASP WSTG v4.2 methodology (all 12 phases)
- Kali Linux container documentation and tools
- Evidence collection workflows
- Campaign state management
- Authorization checks and security considerations

Load when: Conducting security testing, using Kali tools (nmap, nikto, gobuster, hydra), organizing evidence
```
skill({ name: "pentest" })
```

#### Chrome DevTools Skill (`.opencode/skill/chrome-devtools/SKILL.md`)
**Browser automation and client-side testing**
- Puppeteer-based browser automation scripts
- DOM-XSS exploitation and validation
- CSRF token extraction and session testing
- Network monitoring and API analysis
- Screenshot capture for proof-of-concepts

Load when: Testing client-side vulnerabilities (DOM-XSS, CORS, CSP), browser-based exploitation, JavaScript-heavy applications
```
skill({ name: "chrome-devtools" })
```

**When to use which skill:**
| Task | Use Pentest Skill | Use Chrome DevTools |
|------|-------------------|---------------------|
| Server-side testing | ✅ nmap, nikto, hydra | ❌ |
| Network scanning | ✅ Kali container | ❌ |
| Directory fuzzing | ✅ gobuster, dirb | ❌ |
| DOM-based XSS | ❌ | ✅ Real browser required |
| CSRF token extraction | ❌ | ✅ JavaScript execution |
| API testing with JS | ❌ | ✅ Fetch/XHR monitoring |
| Screenshots of exploits | ❌ | ✅ Browser rendering |
| Simple HTTP requests | ✅ curl in container | ❌ |

### 13.2 Creating New Skills

1. Create directory: `.opencode/skill/<skill-name>/`
2. Add `SKILL.md` with required frontmatter:
   ```yaml
   ---
   name: skill-name
   description: Brief description for agent selection
   ---
   ```
3. Add content sections: "What I do", "When to use me", detailed instructions
4. Commit to repository for team-wide availability

See `.opencode/skill/pentest/SKILL.md` and `.opencode/skill/chrome-devtools/SKILL.md` for complete examples.

---

## 14. RESOURCES

### WSTG Framework
- **Project**: https://owasp.org/www-project-web-security-testing-guide/
- **Latest Version**: v4.2
- **Phases**: 4.1 through 4.12

### ASVS Framework
- **Project**: https://owasp.org/www-project-application-security-verification-standard/
- **Data File**: `/home/huypham/project/pentest-caas/ASVS.csv`

### Related Documentation
- Skill files: `.pentest/skills/4.X-*.md` (phase-specific guidance)
- Campaign data: `.pentest/campaign.json` (current state)
- Findings: `.pentest/findings/vulnerabilities.md` (discovered issues)


## 15. VERSION HISTORY

- **v1.0** (2026-01-05): Initial framework with 12 WSTG phases
- **v1.1** (2026-01-06): Added evidence collection, state tracking, campaign management
- **Agents Version**: 1.0 - This AGENTS.md guide

---

**Last Updated**: 2026-01-07  
**Maintained By**: Security Team  
**Status**: Production Ready for Agentic Coding Patterns
