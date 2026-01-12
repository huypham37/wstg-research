#!/usr/bin/env python3
"""
Section Tracer - Verify WSTG section testing completion and quality

Usage:
    python trace_section.py 4.2
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple


class SectionTracer:
    """Traces and validates completion of WSTG testing sections."""

    def __init__(self, base_path: str = ".pentest"):
        self.base_path = Path(base_path)
        self.tasks_dir = self.base_path / "tasks"
        self.evidence_dir = self.base_path / "evidence"
        self.findings_dir = self.base_path / "findings"

    def get_section_name(self, section: str) -> str:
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

    def trace_section(self, section: str) -> Dict:
        """
        Trace all aspects of section testing.

        Returns comprehensive report including:
        - Task completion status
        - Findings generated
        - Evidence collected
        - Quality metrics
        """
        section_name = self.get_section_name(section)
        section_dir = self.tasks_dir / section_name

        report = {
            "section": section,
            "section_name": section_name,
            "tasks": [],
            "summary": {
                "total_tasks": 0,
                "completed": 0,
                "in_progress": 0,
                "pending": 0,
                "failed": 0,
            },
            "findings": [],
            "evidence_files": [],
            "quality_issues": [],
        }

        if not section_dir.exists():
            report["quality_issues"].append(
                f"❌ Section directory not found: {section_dir}"
            )
            return report

        # Scan all tasks in section
        for task_dir in sorted(section_dir.iterdir()):
            if not task_dir.is_dir():
                continue

            task_id = task_dir.name
            state_file = task_dir / "state.json"
            results_file = task_dir / "results.md"

            task_info = {
                "task_id": task_id,
                "status": "unknown",
                "has_state": state_file.exists(),
                "has_results": results_file.exists(),
                "findings": [],
                "started_at": None,
                "completed_at": None,
                "attempts": 0,
            }

            # Read state
            if state_file.exists():
                with open(state_file, "r") as f:
                    state = json.load(f)
                    task_info["status"] = state.get("status", "unknown")
                    task_info["findings"] = state.get("findings", [])
                    task_info["started_at"] = state.get("started_at")
                    task_info["completed_at"] = state.get("completed_at")
                    task_info["attempts"] = state.get("attempts", 0)

                report["summary"]["total_tasks"] += 1
                status = task_info["status"]
                if status in report["summary"]:
                    report["summary"][status] += 1

            # Quality checks
            if not task_info["has_state"]:
                report["quality_issues"].append(
                    f"⚠️  Task {task_id}: Missing state.json"
                )

            if not task_info["has_results"] and task_info["status"] == "completed":
                report["quality_issues"].append(
                    f"⚠️  Task {task_id}: Marked complete but no results.md"
                )

            if (
                task_info["status"] == "completed"
                and not task_info["findings"]
                and not task_info["has_results"]
            ):
                report["quality_issues"].append(
                    f"⚠️  Task {task_id}: Completed with no findings or results"
                )

            report["tasks"].append(task_info)
            report["findings"].extend(task_info["findings"])

        # Check evidence directory
        report["evidence_files"] = self._find_evidence(section_name)

        # Load related findings from vulnerabilities.md
        report["related_findings"] = self._load_related_findings(section)

        return report

    def _find_evidence(self, section_name: str) -> List[str]:
        """Find evidence files related to this section."""
        evidence = []
        if not self.evidence_dir.exists():
            return evidence

        # Look for evidence files matching section
        for item in self.evidence_dir.iterdir():
            if section_name in item.name or item.is_dir():
                if item.is_file():
                    evidence.append(str(item.relative_to(self.base_path)))
                elif item.is_dir():
                    # Count files in subdirectory
                    file_count = len(list(item.rglob("*")))
                    evidence.append(
                        f"{item.relative_to(self.base_path)}/ ({file_count} files)"
                    )

        return evidence

    def _load_related_findings(self, section: str) -> List[str]:
        """Load findings related to this section from vulnerabilities.md."""
        findings = []
        vuln_file = self.findings_dir / "vulnerabilities.md"

        if not vuln_file.exists():
            return findings

        # Simple search for section-related findings
        # This is a basic implementation - could be enhanced
        with open(vuln_file, "r") as f:
            content = f.read()
            # Look for common configuration-related keywords if section is 4.2
            if section == "4.2":
                keywords = [
                    "HTTPS",
                    "TLS",
                    "HSTS",
                    "CORS",
                    "HTTP Methods",
                    "configuration",
                    "deployment",
                    "server",
                    "headers",
                ]
                for keyword in keywords:
                    if keyword.lower() in content.lower():
                        findings.append(f"Found mentions of: {keyword}")

        return findings

    def print_report(self, report: Dict):
        """Print formatted trace report."""
        print(f"\n{'=' * 80}")
        print(f"WSTG Section Trace Report: {report['section']}")
        print(f"Section Name: {report['section_name']}")
        print(f"{'=' * 80}\n")

        # Summary
        summary = report["summary"]
        print("📊 TASK SUMMARY")
        print(f"   Total Tasks: {summary['total_tasks']}")
        print(f"   ✅ Completed: {summary['completed']}")
        print(f"   🔄 In Progress: {summary['in_progress']}")
        print(f"   ⏳ Pending: {summary['pending']}")
        print(f"   ❌ Failed: {summary['failed']}")

        if summary["total_tasks"] > 0:
            completion_rate = (summary["completed"] / summary["total_tasks"]) * 100
            print(f"   📈 Completion Rate: {completion_rate:.1f}%")

        # Task details
        print(f"\n📋 TASK DETAILS ({len(report['tasks'])} tasks)\n")
        for task in report["tasks"]:
            status_icon = {
                "completed": "✅",
                "in_progress": "🔄",
                "pending": "⏳",
                "failed": "❌",
                "unknown": "❓",
            }.get(task["status"], "❓")

            print(f"   {status_icon} {task['task_id']}")
            print(f"      Status: {task['status']}")
            if task["findings"]:
                print(f"      Findings: {len(task['findings'])}")
            if task["has_results"]:
                print(f"      Results: ✓ (results.md exists)")
            if task["attempts"] > 1:
                print(f"      Attempts: {task['attempts']}")
            print()

        # Findings
        if report["findings"]:
            print(f"🔍 FINDINGS GENERATED: {len(report['findings'])}")
            for finding in report["findings"]:
                print(f"   - {finding}")
            print()
        else:
            print("🔍 FINDINGS GENERATED: 0\n")

        # Evidence
        if report["evidence_files"]:
            print(f"📁 EVIDENCE COLLECTED: {len(report['evidence_files'])} items")
            for evidence in report["evidence_files"]:
                print(f"   - {evidence}")
            print()
        else:
            print("📁 EVIDENCE COLLECTED: 0\n")

        # Related findings from vulnerabilities.md
        if report["related_findings"]:
            print(f"📌 RELATED FINDINGS IN REPORT:")
            for finding in report["related_findings"][:5]:  # Show first 5
                print(f"   - {finding}")
            print()

        # Quality issues
        if report["quality_issues"]:
            print(f"⚠️  QUALITY ISSUES ({len(report['quality_issues'])})\n")
            for issue in report["quality_issues"]:
                print(f"   {issue}")
            print()
        else:
            print("✅ NO QUALITY ISSUES DETECTED\n")

        # Overall assessment
        print("=" * 80)
        print("OVERALL ASSESSMENT")
        print("=" * 80)

        if summary["total_tasks"] == 0:
            print("❌ INCOMPLETE: No tasks found for this section")
        elif summary["completed"] == summary["total_tasks"]:
            if report["quality_issues"]:
                print(
                    "⚠️  COMPLETED WITH ISSUES: All tasks complete but quality issues found"
                )
            else:
                print("✅ COMPLETE: All tasks completed successfully")
        else:
            print(
                f"🔄 IN PROGRESS: {summary['completed']}/{summary['total_tasks']} tasks completed"
            )

        print()


def main():
    if len(sys.argv) < 2:
        print("Usage: python trace_section.py <section>")
        print("Example: python trace_section.py 4.2")
        sys.exit(1)

    section = sys.argv[1]
    tracer = SectionTracer()
    report = tracer.trace_section(section)
    tracer.print_report(report)


if __name__ == "__main__":
    main()
