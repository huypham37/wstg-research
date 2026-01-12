#!/usr/bin/env python3
"""
Evidence Collector Utility
Manages evidence file storage for WSTG testing campaign.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


class EvidenceCollector:
    """Manages evidence collection and storage."""

    def __init__(self, base_path: str = ".pentest"):
        """
        Initialize EvidenceCollector.

        Args:
            base_path: Root path of pentest campaign (default: .pentest)
        """
        self.base_path = Path(base_path)
        self.evidence_dir = self.base_path / "evidence"

        # Create subdirectories
        self.http_logs_dir = self.evidence_dir / "http_logs"
        self.nmap_dir = self.evidence_dir / "nmap"
        self.other_dir = self.evidence_dir / "other"
        self.payloads_dir = self.evidence_dir / "payloads"
        self.screenshots_dir = self.evidence_dir / "screenshots"

        # Ensure directories exist
        for directory in [
            self.http_logs_dir,
            self.nmap_dir,
            self.other_dir,
            self.payloads_dir,
            self.screenshots_dir,
        ]:
            directory.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, task_id: str, description: str, extension: str) -> str:
        """
        Generate timestamped filename.

        Args:
            task_id: Task identifier
            description: File description
            extension: File extension (without dot)

        Returns:
            Formatted filename
        """
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"{task_id}-{description}-{timestamp}.{extension}"

    def save_http_log(
        self, task_id: str, content: str, log_type: str = "headers"
    ) -> str:
        """
        Save HTTP log (headers, request, response).

        Args:
            task_id: Task identifier
            content: Log content
            log_type: Type of log (headers, request, response)

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, log_type, "txt")
        filepath = self.http_logs_dir / filename

        with open(filepath, "w") as f:
            f.write(content)

        return f"evidence/http_logs/{filename}"

    def save_nmap_scan(self, task_id: str, content: str) -> str:
        """
        Save nmap scan output.

        Args:
            task_id: Task identifier
            content: Scan output

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, "nmap-scan", "txt")
        filepath = self.nmap_dir / filename

        with open(filepath, "w") as f:
            f.write(content)

        return f"evidence/nmap/{filename}"

    def save_json_data(
        self, task_id: str, content: str, data_type: str = "data"
    ) -> str:
        """
        Save JSON data (API responses, config files).

        Args:
            task_id: Task identifier
            content: JSON content
            data_type: Type of data

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, data_type, "json")
        filepath = self.other_dir / filename

        with open(filepath, "w") as f:
            f.write(content)

        return f"evidence/other/{filename}"

    def save_html_content(
        self, task_id: str, content: str, page_name: str = "page"
    ) -> str:
        """
        Save HTML content.

        Args:
            task_id: Task identifier
            content: HTML content
            page_name: Name/description of page

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, page_name, "html")
        filepath = self.other_dir / filename

        with open(filepath, "w") as f:
            f.write(content)

        return f"evidence/other/{filename}"

    def save_generic(
        self, task_id: str, content: str, file_type: str, extension: str
    ) -> str:
        """
        Save generic evidence file.

        Args:
            task_id: Task identifier
            content: File content
            file_type: Description of file type
            extension: File extension (without dot)

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, file_type, extension)
        filepath = self.other_dir / filename

        with open(filepath, "w") as f:
            f.write(content)

        return f"evidence/other/{filename}"

    def save_http_response(
        self, task_id: str, response: Any, name: str = "response"
    ) -> str:
        """
        Save HTTP response object (from requests library).

        Args:
            task_id: Task identifier
            response: requests.Response object
            name: Name/description of response

        Returns:
            Relative path to saved file
        """
        # Format response as readable text
        content = f"""HTTP Response
===============

URL: {response.url}
Status Code: {response.status_code}
Reason: {response.reason}

Headers:
--------
"""
        for key, value in response.headers.items():
            content += f"{key}: {value}\n"

        content += f"\nBody:\n-----\n{response.text}\n"

        return self.save_http_log(task_id, content, name)

    def save_payload(
        self, task_id: str, payload: str, payload_type: str = "test"
    ) -> str:
        """
        Save test payload.

        Args:
            task_id: Task identifier
            payload: Payload content
            payload_type: Type of payload (xss, sqli, etc.)

        Returns:
            Relative path to saved file
        """
        filename = self._generate_filename(task_id, payload_type, "txt")
        filepath = self.payloads_dir / filename

        with open(filepath, "w") as f:
            f.write(payload)

        return f"evidence/payloads/{filename}"

    def get_evidence_list(self, task_id: str) -> list:
        """
        Get list of all evidence files for a task.

        Args:
            task_id: Task identifier

        Returns:
            List of relative paths to evidence files
        """
        evidence_files = []

        # Search all evidence directories
        for directory in [
            self.http_logs_dir,
            self.nmap_dir,
            self.other_dir,
            self.payloads_dir,
            self.screenshots_dir,
        ]:
            for file in directory.glob(f"{task_id}-*"):
                rel_path = file.relative_to(self.base_path)
                evidence_files.append(str(rel_path))

        return sorted(evidence_files)
