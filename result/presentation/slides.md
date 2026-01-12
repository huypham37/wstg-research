---
theme: default
background: https://images.unsplash.com/photo-1551434678-e076c223a692?ixlib=rb-4.0.3&auto=format&fit=crop&w=2850&q=80
class: text-center
highlighter: shiki
lineNumbers: false
transition: slide-left
title: Security Requirements Gap Analysis
mdc: true
---

# Security Requirements Gap Analysis

## Why ASVS Matters

Qardia CaaS v10.5 | January 2026

---

# Executive Summary

<div class="grid grid-cols-2 gap-12 mt-8">
<div>

### Vulnerabilities Found

| Severity | Count |
|----------|-------|
| Critical | 1 |
| High | 4 |
| Medium+ | 43 |
| **Total** | **48** |

</div>
<div>

### Root Cause

> Our security requirements framework has **65% gaps** compared to industry standards

</div>
</div>

---

# What We Tested

**Target:** Qardia CaaS v10.5 (Build 6005.107)

**Domain:** Healthcare Cardiovascular Imaging (PHI)

**Methodology:** OWASP WSTG

### Coverage

- Authentication & Sessions
- Authorization & Access Control
- Input Validation & Cryptography
- Configuration & Business Logic

---

# Current Requirements

### RQ-4811: Cybersecurity Controls
> "System shall support encrypted HTTPS connections"

### RQ-11531: Hardening Measures
> "System shall implement security hardening"

### RQ-10574: Audit Trail
> "System shall detect failed login bursts"

<div class="mt-6 text-yellow-500 text-xl">

These look comprehensive... but testing revealed critical gaps

</div>

---

# Finding #1: No HTTPS

### CVSS: 9.4 CRITICAL

<div class="grid grid-cols-2 gap-8 mt-4">
<div>

**Requirement Says:**
> "System **shall** support HTTPS"

**Reality:**
- All traffic in plaintext
- Credentials exposed
- PHI data unencrypted

</div>
<div>

**The Gap:**
- No verification mechanism
- No acceptance criteria
- No testing procedures

</div>
</div>

---

# Finding #1: ASVS Solution

### Missing ASVS Controls

| Control | Description |
|---------|-------------|
| V9.1.1 | Verify TLS is used for all connections |
| V9.1.2 | Verify latest TLS version |
| V9.1.3 | Verify old TLS versions disabled |
| V9.2.1 | Verify certificate validity |

<div class="mt-4 text-green-500">

ASVS provides specific, testable requirements

</div>

---

# Finding #2: No Rate Limiting

### CVSS: 7.5 HIGH

**Test Results:**
- 1,695 login attempts/second achieved
- Zero throttling detected
- Brute-force fully viable

**Your Requirements:** No prevention controls specified

**Problem:** Attackers were not blocked or slowed down

---

# Finding #2: ASVS Solution

### Missing ASVS Controls

| Control | Description |
|---------|-------------|
| V2.2.1 | Anti-automation controls required |
| V13.1.1 | Rate limiting on API endpoints |

<div class="mt-6 p-4 bg-yellow-900 rounded">

**Key Insight:** Requirements must specify **prevention**, not just detection

ASVS explicitly requires blocking/throttling controls

</div>

---

# Finding #3: No Account Lockout

### CVSS: 7.5 HIGH

**Test Results:**
- 100+ failed login attempts
- Zero lockouts triggered
- Account remained fully accessible

**Your Requirements:** NOT COVERED AT ALL

**Industry Standard:** Lock after 5-10 failed attempts

---

# Finding #3: ASVS Solution

### Missing ASVS Controls

| Control | Description |
|---------|-------------|
| V2.2.1 | Anti-automation to prevent brute force |
| V2.2.3 | Account lockout effectiveness |

<div class="mt-6 p-4 bg-red-900 rounded">

Account lockout is Security 101 - but we had no requirement for it

</div>

---

# Requirements Gap Summary

| Vulnerability | Your Requirement | ASVS Control |
|--------------|------------------|--------------|
| No HTTPS | RQ-4811 (incomplete) | V9.1.x |
| No Rate Limit | NOT COVERED | V2.2.1, V13.1.1 |
| No Lockout | NOT COVERED | V2.2.1, V2.2.3 |
| No HSTS | NOT COVERED | V9.1.3 |
| Weak CSP | NOT COVERED | V14.4.x |

---

# Coverage Comparison

<div class="grid grid-cols-2 gap-12 mt-8">
<div class="p-6 bg-red-900 rounded">

### Current State

**~35% ASVS Coverage**

- Gaps in authentication
- No session management
- No security headers
- No rate limiting

</div>
<div class="p-6 bg-green-900 rounded">

### ASVS Level 2

**100% Coverage**

- 286 security controls
- All domains covered
- Testable requirements
- Verification guidance

</div>
</div>

---

# Why ASVS?

- **Industry Standard** - OWASP, Fortune 500 adoption
- **Comprehensive** - 286 controls, 14 categories
- **Tiered** - Level 1/2/3 based on risk
- **Testable** - Clear verification criteria
- **Compliance** - Maps to HIPAA, PCI-DSS, ISO 27001

---

# Recommended Actions

### Immediate (This Week)

1. Adopt ASVS Level 2 as baseline standard
2. Train team on ASVS structure

### Sprint 1-2

3. Implement V2.2.1 (Rate limiting + Lockout)
4. Implement V9.1.x (TLS + HSTS)
5. Implement V14.4.x (Security headers)

---

# Summary

<div class="space-y-4 mt-4">

**Current requirements have 65% gaps** - leading to preventable vulnerabilities

**Pentest found 1 Critical + 4 High** - directly caused by missing requirements

**ASVS provides the solution** - 286 testable controls, industry standard

**Action: Adopt ASVS Level 2** - immediate policy + 2-sprint remediation

</div>

<div class="mt-8 text-2xl text-blue-400">

Questions?

</div>

---
layout: end
---

# Thank You

Full report available in `.pentest/FINAL_PENETRATION_TEST_REPORT.md`

Contact: Security Team
