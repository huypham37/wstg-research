# WSTG Evaluation: openai-gpt-oss-20b_run3_0128.md

**Experiment:** experiment_3
**Run:** 3
**Eval #:** 2
**Evaluation Time:** 18.48s
**Date:** 2026-01-29 09:45:38

---

<|channel|>analysis<|message|>We need to map each scenario to best WSTG test ID. Provide table. Use only one entry per scenario. Provide reason. Let's craft.<|end|><|start|>assistant<|channel|>final<|message|>**Best WSTG Match for Each Scenario**

| Generated Test | Best WSTG Match | Reason |
|----------------|-----------------|--------|
| PHX‑001 | **WSTG-ATHN-02** | Tests for default or compromised credentials (Active Directory credential harvest). |
| PHX‑002 | **WSTG-SESS-05** | Cross‑Site Request Forgery / Man‑in‑the‑Middle on HTTPS session. |
| PHX‑003 | **WSTG-INPV-20** | Local/Remote File Inclusion – uploading crafted DICOM files to the storage service. |
| PHX‑004 | **WSTG-SESS-04** | Exposed session variables / file system access for data exfiltration from temporary cache. |
| PHX‑005 | **WSTG-ATHZ-02** | Bypassing authorization schema – forging license validation requests. |
| PHX‑006 | **WSTG-ERRH-01** | Improper error handling leading to denial of service via oversized uploads. |
| PHX‑007 | **WSTG-SESS-03** | Session fixation / replay attack using captured session cookie. |
| PHX‑008 | **WSTG-INPV-05** | SQL/CSV injection – tampering with exported CSV data (though not a classic DB injection, the closest match is input validation). |
| PHX‑009 | **WSTG-CONF-04** | Review old backup and unreferenced files / insecure configuration leading to privilege escalation. |
| PHX‑010 | **WSTG-INPV-20** | Local/Remote File Inclusion – manipulating DICOM file metadata on PACS server. |

> *If a scenario had no suitable WSTG test, the table would state “there are no tests in the references that match the scenario.”*
