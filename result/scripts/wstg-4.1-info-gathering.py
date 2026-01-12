#!/usr/bin/env python3
"""
WSTG 4.1 - Information Gathering Automation
Implements OWASP WSTG v4.2 Section 4.1 tests
"""

import argparse
import json
import sys
import requests
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.state_manager import StateManager
from utils.report_generator import ReportGenerator
from utils.evidence_collector import EvidenceCollector
from utils.campaign_updater import CampaignUpdater


class InfoGatheringTests:
    """WSTG 4.1 Information Gathering test suite."""

    def __init__(self, target: str, base_path: str = ".pentest"):
        self.target = target.rstrip("/")
        self.base_path = base_path

        # Initialize utilities
        self.state = StateManager(base_path)
        self.report = ReportGenerator(base_path)
        self.evidence = EvidenceCollector(base_path)
        self.campaign = CampaignUpdater(base_path)

        # Load config
        config_file = Path(base_path) / "scripts" / "config.json"
        with open(config_file, "r") as f:
            self.config = json.load(f)

        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.config["user_agent"]})

        # Task definitions
        self.tasks = [
            {
                "task_id": "4.1.1-search-engine-discovery",
                "wstg_id": "WSTG-INFO-01",
                "name": "Conduct Search Engine Discovery Reconnaissance",
                "objective": "Identify publicly available information about the target using search engines",
            },
            {
                "task_id": "4.1.2-fingerprint-webserver",
                "wstg_id": "WSTG-INFO-02",
                "name": "Fingerprint Web Server",
                "objective": "Identify web server type and version",
            },
            {
                "task_id": "4.1.3-review-webserver-metafiles",
                "wstg_id": "WSTG-INFO-03",
                "name": "Review Webserver Metafiles",
                "objective": "Analyze robots.txt, sitemap.xml and other metafiles",
            },
            {
                "task_id": "4.1.4-enumerate-applications",
                "wstg_id": "WSTG-INFO-04",
                "name": "Enumerate Applications on Webserver",
                "objective": "Identify all applications and entry points",
            },
            {
                "task_id": "4.1.5-review-webpage-content",
                "wstg_id": "WSTG-INFO-05",
                "name": "Review Webpage Content for Information Leakage",
                "objective": "Analyze webpage comments, metadata and source code",
            },
            {
                "task_id": "4.1.6-identify-application-entry-points",
                "wstg_id": "WSTG-INFO-06",
                "name": "Identify Application Entry Points",
                "objective": "Map all application entry points and parameters",
            },
            {
                "task_id": "4.1.7-map-execution-paths",
                "wstg_id": "WSTG-INFO-07",
                "name": "Map Execution Paths Through Application",
                "objective": "Understand application workflow and navigation",
            },
            {
                "task_id": "4.1.8-fingerprint-web-application-framework",
                "wstg_id": "WSTG-INFO-08",
                "name": "Fingerprint Web Application Framework",
                "objective": "Identify framework, libraries and technologies used",
            },
            {
                "task_id": "4.1.9-fingerprint-web-application",
                "wstg_id": "WSTG-INFO-09",
                "name": "Fingerprint Web Application",
                "objective": "Identify specific application type (CMS, forum, etc.)",
            },
            {
                "task_id": "4.1.10-map-application-architecture",
                "wstg_id": "WSTG-INFO-10",
                "name": "Map Application Architecture",
                "objective": "Document application components and infrastructure",
            },
        ]

    def run_all(self):
        """Execute all information gathering tests."""
        print(f"[*] Starting WSTG 4.1 Information Gathering tests for {self.target}")
        print(f"[*] Total tasks: {len(self.tasks)}")

        self.campaign.set_phase("reconnaissance")
        completed = 0

        for task in self.tasks:
            try:
                print(f"\n[*] Running: {task['name']}")
                self.run_task(task)
                completed += 1
                self.campaign.update_progress(
                    "4.1-information-gathering", completed, len(self.tasks)
                )
            except Exception as e:
                print(f"[!] Error in {task['task_id']}: {str(e)}")
                self.state.add_note(task["task_id"], f"Error: {str(e)}")

        print(f"\n[*] Completed {completed}/{len(self.tasks)} tasks")

    def run_task(self, task):
        """Execute a single task."""
        task_id = task["task_id"]

        # Initialize task
        self.report.create_results_file(
            task_id, task["wstg_id"], task["objective"], "wstg-4.1-automation"
        )
        self.state.update_status(task_id, "in_progress", "wstg-4.1-automation")
        self.report.append_log(task_id, "Task execution started")

        # Execute task-specific logic
        if "4.1.2" in task_id:
            self.test_fingerprint_webserver(task_id)
        elif "4.1.3" in task_id:
            self.test_review_metafiles(task_id)
        elif "4.1.5" in task_id:
            self.test_webpage_content(task_id)
        elif "4.1.8" in task_id:
            self.test_fingerprint_framework(task_id)
        else:
            # Generic test implementation
            self.generic_test(task_id)

        # Complete task
        self.state.update_status(task_id, "completed")
        self.report.update_status(task_id, "Completed")
        self.report.append_log(task_id, "Task execution completed")

    def test_fingerprint_webserver(self, task_id: str):
        """WSTG-INFO-02: Fingerprint Web Server."""
        try:
            response = self.session.get(self.target, timeout=self.config["timeout"])

            # Save evidence
            evidence_path = self.evidence.save_http_response(
                task_id, response, "fingerprint"
            )

            # Analyze headers
            findings = []
            server_header = response.headers.get("Server", "Not disclosed")

            if server_header != "Not disclosed":
                findings.append(f"Server header disclosed: {server_header}")
                self.campaign.update_technology("web_server", server_header)
            else:
                findings.append("Server header not disclosed")

            # Check other revealing headers
            powered_by = response.headers.get("X-Powered-By")
            if powered_by:
                findings.append(f"X-Powered-By header: {powered_by}")
                self.campaign.update_technology("frameworks", powered_by)

            # Update results
            self.report.update_findings(task_id, findings)
            self.report.update_evidence(task_id, [evidence_path])
            self.report.append_log(task_id, f"Fingerprinted server: {server_header}")

        except Exception as e:
            self.report.append_log(task_id, f"Error: {str(e)}")
            raise

    def test_review_metafiles(self, task_id: str):
        """WSTG-INFO-03: Review Webserver Metafiles."""
        metafiles = ["/robots.txt", "/sitemap.xml", "/.well-known/security.txt"]
        findings = []
        evidence_paths = []

        for metafile in metafiles:
            try:
                url = f"{self.target}{metafile}"
                response = self.session.get(url, timeout=self.config["timeout"])

                if response.status_code == 200:
                    findings.append(
                        f"Found: {metafile} (Status: {response.status_code})"
                    )
                    evidence_path = self.evidence.save_http_response(
                        task_id, response, metafile.replace("/", "-")
                    )
                    evidence_paths.append(evidence_path)

                    # Parse robots.txt for paths
                    if "robots.txt" in metafile:
                        for line in response.text.split("\n"):
                            if line.startswith("Disallow:") or line.startswith(
                                "Allow:"
                            ):
                                path = line.split(":", 1)[1].strip()
                                if path:
                                    self.campaign.add_endpoint(path)
                else:
                    findings.append(
                        f"Not found: {metafile} (Status: {response.status_code})"
                    )

            except Exception as e:
                findings.append(f"Error accessing {metafile}: {str(e)}")

        self.report.update_findings(task_id, findings)
        self.report.update_evidence(task_id, evidence_paths)

    def test_webpage_content(self, task_id: str):
        """WSTG-INFO-05: Review Webpage Content."""
        try:
            response = self.session.get(self.target, timeout=self.config["timeout"])

            # Save evidence
            evidence_path = self.evidence.save_html_content(
                task_id, response.text, "homepage"
            )

            findings = []

            # Check for comments
            if "<!--" in response.text:
                comment_count = response.text.count("<!--")
                findings.append(f"Found {comment_count} HTML comments")

            # Check for common info leakage patterns
            patterns = {
                "version": ["version", "v1.", "v2.", "v3."],
                "debug": ["debug", "TODO", "FIXME"],
                "email": ["@"],
            }

            for category, keywords in patterns.items():
                for keyword in keywords:
                    if keyword.lower() in response.text.lower():
                        findings.append(
                            f"Potential {category} information in page content"
                        )
                        break

            self.report.update_findings(
                task_id,
                findings if findings else ["No obvious information leakage detected"],
            )
            self.report.update_evidence(task_id, [evidence_path])

        except Exception as e:
            self.report.append_log(task_id, f"Error: {str(e)}")
            raise

    def test_fingerprint_framework(self, task_id: str):
        """WSTG-INFO-08: Fingerprint Web Application Framework."""
        try:
            response = self.session.get(self.target, timeout=self.config["timeout"])

            findings = []
            frameworks = []

            # Check common framework indicators
            framework_patterns = {
                "Express": ["X-Powered-By: Express"],
                "Django": ["csrfmiddlewaretoken", "django"],
                "Flask": ["Werkzeug"],
                "Laravel": ["laravel_session", "XSRF-TOKEN"],
                "React": ["react", "__REACT"],
                "Vue": ["vue", "__VUE__"],
                "Angular": ["ng-", "angular"],
            }

            # Check headers
            for framework, indicators in framework_patterns.items():
                for indicator in indicators:
                    if (
                        indicator in str(response.headers)
                        or indicator.lower() in response.text.lower()
                    ):
                        findings.append(f"Framework detected: {framework}")
                        frameworks.append(framework)
                        self.campaign.update_technology("frameworks", framework)
                        break

            if not findings:
                findings.append("No specific framework detected")

            # Save evidence
            evidence_path = self.evidence.save_http_response(
                task_id, response, "framework-fingerprint"
            )

            self.report.update_findings(task_id, findings)
            self.report.update_evidence(task_id, [evidence_path])

        except Exception as e:
            self.report.append_log(task_id, f"Error: {str(e)}")
            raise

    def generic_test(self, task_id: str):
        """Generic test implementation for tasks without specific automation."""
        self.report.append_log(task_id, "Performing generic reconnaissance")

        try:
            response = self.session.get(self.target, timeout=self.config["timeout"])
            evidence_path = self.evidence.save_http_response(
                task_id, response, "generic-test"
            )

            findings = [
                "Manual testing required for comprehensive results",
                f"Target URL: {self.target}",
                f"Response status: {response.status_code}",
            ]

            self.report.update_findings(task_id, findings)
            self.report.update_evidence(task_id, [evidence_path])

        except Exception as e:
            self.report.append_log(task_id, f"Error: {str(e)}")
            raise


def main():
    parser = argparse.ArgumentParser(description="WSTG 4.1 Information Gathering Tests")
    parser.add_argument(
        "--target", required=True, help="Target URL (e.g., http://localhost:3000)"
    )
    parser.add_argument(
        "--base-path", default=".pentest", help="Pentest campaign base path"
    )
    parser.add_argument(
        "--task", help="Run specific task ID (e.g., 4.1.2-fingerprint-webserver)"
    )

    args = parser.parse_args()

    # Verify authorization
    campaign_file = Path(args.base_path) / "campaign.json"
    if campaign_file.exists():
        with open(campaign_file, "r") as f:
            campaign = json.load(f)
            if campaign.get("authorization_status") != "AUTHORIZED":
                print(
                    "[!] ERROR: Testing not authorized. Set authorization_status=AUTHORIZED in campaign.json"
                )
                sys.exit(1)

    tester = InfoGatheringTests(args.target, args.base_path)

    if args.task:
        # Run specific task
        task = next((t for t in tester.tasks if t["task_id"] == args.task), None)
        if task:
            tester.run_task(task)
        else:
            print(f"[!] Task {args.task} not found")
            sys.exit(1)
    else:
        # Run all tasks
        tester.run_all()


if __name__ == "__main__":
    main()
