#!/usr/bin/env python3
"""
Report Generator Utility
Manages results.md files for WSTG testing campaign.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional


class ReportGenerator:
    """Manages task results documentation (results.md)."""

    def __init__(self, base_path: str = ".pentest"):
        """
        Initialize ReportGenerator.

        Args:
            base_path: Root path of pentest campaign (default: .pentest)
        """
        self.base_path = Path(base_path)
        self.tasks_dir = self.base_path / "tasks"

    def get_results_file_path(self, task_id: str) -> Path:
        """
        Get path to results.md file for a task.

        Args:
            task_id: Task identifier (e.g., "4.1.2-fingerprint-webserver")

        Returns:
            Path object pointing to results.md
        """
        # Extract section from task_id
        section = ".".join(task_id.split(".")[:2])
        section_name = self._get_section_name(section)

        task_dir = self.tasks_dir / section_name / task_id
        return task_dir / "results.md"

    def _get_section_name(self, section: str) -> str:
        """Map section number to directory name."""
        section_map = {
            "4.1": "4.1-information-gathering",
            "4.2": "4.2-configuration-testing",
            "4.3": "4.3-identity-management",
            "4.4": "4.4-authentication-testing",
            "4.5": "4.5-authorization-testing",
            "4.6": "4.6-session-management",
            "4.7": "4.7-input-validation",
            "4.8": "4.8-error-handling",
            "4.9": "4.9-cryptography",
            "4.10": "4.10-business-logic",
            "4.11": "4.11-client-side",
            "4.12": "4.12-api-testing",
        }
        return section_map.get(section, f"{section}-testing")

    def create_results_file(
        self, task_id: str, wstg_id: str, objective: str, agent: Optional[str] = None
    ) -> None:
        """
        Create new results.md file with template.

        Args:
            task_id: Task identifier
            wstg_id: WSTG identifier (e.g., "WSTG-INFO-02")
            objective: Test objective description
            agent: Agent name (optional)
        """
        results_file = self.get_results_file_path(task_id)
        results_file.parent.mkdir(parents=True, exist_ok=True)

        task_name = (
            task_id.split("-", 1)[1].replace("-", " ").title()
            if "-" in task_id
            else task_id
        )

        template = f"""# Task Results

**Task ID**: {task_id}  
**WSTG ID**: {wstg_id}  
**Status**: Pending  
**Agent**: {agent or "Manual"}  
**Created**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  

---

## Objective

{objective}

---

## Execution Log

_{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}_ - Task initialized

---

## Findings

_No findings yet._

---

## Evidence

_No evidence collected yet._

---
"""

        with open(results_file, "w") as f:
            f.write(template)

    def append_log(self, task_id: str, message: str) -> None:
        """
        Append timestamped log entry to execution log.

        Args:
            task_id: Task identifier
            message: Log message
        """
        results_file = self.get_results_file_path(task_id)

        if not results_file.exists():
            return

        with open(results_file, "r") as f:
            content = f.read()

        # Find Execution Log section
        log_marker = "## Execution Log"
        findings_marker = "## Findings"

        if log_marker in content and findings_marker in content:
            log_start = content.find(log_marker)
            log_end = content.find(findings_marker)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_log_entry = f"\n_{timestamp}_ - {message}\n"

            # Insert before Findings section
            updated_content = (
                content[: log_end - 1] + new_log_entry + "\n" + content[log_end:]
            )

            with open(results_file, "w") as f:
                f.write(updated_content)

    def update_findings(self, task_id: str, findings: List[str]) -> None:
        """
        Update findings section with list of findings.

        Args:
            task_id: Task identifier
            findings: List of finding descriptions
        """
        results_file = self.get_results_file_path(task_id)

        if not results_file.exists():
            return

        with open(results_file, "r") as f:
            content = f.read()

        # Find Findings section
        findings_marker = "## Findings"
        evidence_marker = "## Evidence"

        if findings_marker in content and evidence_marker in content:
            findings_start = content.find(findings_marker)
            findings_end = content.find(evidence_marker)

            # Build new findings section
            if findings:
                findings_text = "\n".join([f"- {finding}" for finding in findings])
            else:
                findings_text = "_No findings._"

            new_findings_section = f"\n\n{findings_text}\n\n---\n\n"

            updated_content = (
                content[: findings_start + len(findings_marker)]
                + new_findings_section
                + content[findings_end:]
            )

            with open(results_file, "w") as f:
                f.write(updated_content)

    def update_evidence(self, task_id: str, evidence_refs: List[str]) -> None:
        """
        Update evidence section with file references.

        Args:
            task_id: Task identifier
            evidence_refs: List of relative paths to evidence files
        """
        results_file = self.get_results_file_path(task_id)

        if not results_file.exists():
            return

        with open(results_file, "r") as f:
            content = f.read()

        # Find Evidence section
        evidence_marker = "## Evidence"

        if evidence_marker in content:
            evidence_start = content.find(evidence_marker)

            # Find end of section (next ## or end of file)
            next_section = content.find("\n## ", evidence_start + len(evidence_marker))
            if next_section == -1:
                next_section = len(content)

            # Build new evidence section
            if evidence_refs:
                evidence_text = "\n".join([f"- `{ref}`" for ref in evidence_refs])
            else:
                evidence_text = "_No evidence collected yet._"

            new_evidence_section = f"\n\n{evidence_text}\n\n---\n"

            updated_content = (
                content[: evidence_start + len(evidence_marker)]
                + new_evidence_section
                + content[next_section:]
            )

            with open(results_file, "w") as f:
                f.write(updated_content)

    def update_status(
        self, task_id: str, status: str, agent: Optional[str] = None
    ) -> None:
        """
        Update status field in results file header.

        Args:
            task_id: Task identifier
            status: New status value
            agent: Agent name (optional)
        """
        results_file = self.get_results_file_path(task_id)

        if not results_file.exists():
            return

        with open(results_file, "r") as f:
            content = f.read()

        # Update status line
        import re

        content = re.sub(
            r"\*\*Status\*\*: .*", f"**Status**: {status.title()}", content
        )

        # Update agent if provided
        if agent:
            content = re.sub(r"\*\*Agent\*\*: .*", f"**Agent**: {agent}", content)

        with open(results_file, "w") as f:
            f.write(content)
