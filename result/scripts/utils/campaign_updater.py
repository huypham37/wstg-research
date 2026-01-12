#!/usr/bin/env python3
"""
Campaign Updater Utility
Manages campaign.json and targets.json updates for WSTG testing campaign.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class CampaignUpdater:
    """Manages campaign state and target inventory updates."""

    def __init__(self, base_path: str = ".pentest"):
        """
        Initialize CampaignUpdater.

        Args:
            base_path: Root path of pentest campaign (default: .pentest)
        """
        self.base_path = Path(base_path)
        self.campaign_file = self.base_path / "campaign.json"
        self.targets_file = self.base_path / "findings" / "targets.json"

    def _read_campaign(self) -> Dict:
        """Read campaign.json file."""
        with open(self.campaign_file, "r") as f:
            return json.load(f)

    def _write_campaign(self, data: Dict) -> None:
        """Write campaign.json file."""
        with open(self.campaign_file, "w") as f:
            json.dump(data, f, indent=2)

    def _read_targets(self) -> Dict:
        """Read targets.json file."""
        with open(self.targets_file, "r") as f:
            return json.load(f)

    def _write_targets(self, data: Dict) -> None:
        """Write targets.json file."""
        with open(self.targets_file, "w") as f:
            json.dump(data, f, indent=2)

    def update_progress(self, section: str, completed: int, total: int) -> None:
        """
        Update section progress percentage.

        Args:
            section: Section identifier (e.g., "4.1-information-gathering")
            completed: Number of completed tasks
            total: Total number of tasks
        """
        campaign = self._read_campaign()

        if total > 0:
            percentage = int((completed / total) * 100)
        else:
            percentage = 0

        campaign["progress"][section] = percentage
        self._write_campaign(campaign)

    def update_findings_summary(self, severity: str, increment: int = 1) -> None:
        """
        Update findings count for a severity level.

        Args:
            severity: Severity level (critical, high, medium, low, info)
            increment: Number to increment (default: 1)
        """
        campaign = self._read_campaign()

        if severity in campaign["findings_summary"]:
            campaign["findings_summary"][severity] += increment

        self._write_campaign(campaign)

    def set_target(self, url: str) -> None:
        """
        Set primary target URL.

        Args:
            url: Target URL
        """
        campaign = self._read_campaign()
        campaign["target"] = url
        self._write_campaign(campaign)

        targets = self._read_targets()
        targets["primary_target"] = url
        self._write_targets(targets)

    def update_technology(self, category: str, value: str) -> None:
        """
        Update discovered technology.

        Args:
            category: Technology category (web_server, cms, etc.)
            value: Technology value
        """
        targets = self._read_targets()

        if category in targets["technologies"]:
            if isinstance(targets["technologies"][category], list):
                # Array type - append if not exists
                if value not in targets["technologies"][category]:
                    targets["technologies"][category].append(value)
            else:
                # String type - set value
                targets["technologies"][category] = value

        self._write_targets(targets)

    def add_endpoint(self, path: str) -> None:
        """
        Add discovered endpoint.

        Args:
            path: Endpoint path
        """
        targets = self._read_targets()

        if path not in targets["endpoints"]:
            targets["endpoints"].append(path)

        self._write_targets(targets)

    def add_parameter(self, param: str) -> None:
        """
        Add discovered parameter.

        Args:
            param: Parameter name
        """
        targets = self._read_targets()

        if param not in targets["parameters"]:
            targets["parameters"].append(param)

        self._write_targets(targets)

    def add_api_endpoint(self, api_type: str, path: str) -> None:
        """
        Add discovered API endpoint.

        Args:
            api_type: API type (rest, graphql, soap)
            path: API endpoint path
        """
        targets = self._read_targets()

        if api_type in targets["api_endpoints"]:
            if path not in targets["api_endpoints"][api_type]:
                targets["api_endpoints"][api_type].append(path)

        self._write_targets(targets)

    def add_subdomain(self, subdomain: str) -> None:
        """
        Add discovered subdomain.

        Args:
            subdomain: Subdomain URL
        """
        targets = self._read_targets()

        if subdomain not in targets["subdomains"]:
            targets["subdomains"].append(subdomain)

        self._write_targets(targets)

    def add_ip_address(self, ip: str) -> None:
        """
        Add discovered IP address.

        Args:
            ip: IP address
        """
        targets = self._read_targets()

        if ip not in targets["ip_addresses"]:
            targets["ip_addresses"].append(ip)

        self._write_targets(targets)

    def add_form(self, form_description: str) -> None:
        """
        Add discovered form.

        Args:
            form_description: Form description
        """
        targets = self._read_targets()

        if form_description not in targets["forms"]:
            targets["forms"].append(form_description)

        self._write_targets(targets)

    def set_authorization_status(self, status: str) -> None:
        """
        Set authorization status.

        Args:
            status: Authorization status (AUTHORIZED, PENDING, EXPIRED)
        """
        campaign = self._read_campaign()
        campaign["authorization_status"] = status
        self._write_campaign(campaign)

    def set_phase(self, phase: str) -> None:
        """
        Set current testing phase.

        Args:
            phase: Phase name (reconnaissance, configuration-testing, etc.)
        """
        campaign = self._read_campaign()
        campaign["current_phase"] = phase
        self._write_campaign(campaign)

    def add_note(self, note: str) -> None:
        """
        Add note to campaign.

        Args:
            note: Note text
        """
        campaign = self._read_campaign()
        campaign["notes"].append(note)
        self._write_campaign(campaign)

    def get_campaign_status(self) -> Dict:
        """
        Get current campaign status.

        Returns:
            Campaign data dictionary
        """
        return self._read_campaign()

    def get_targets_data(self) -> Dict:
        """
        Get targets inventory.

        Returns:
            Targets data dictionary
        """
        return self._read_targets()
