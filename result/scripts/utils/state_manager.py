#!/usr/bin/env python3
"""
State Manager Utility
Manages task state files (state.json) for WSTG testing campaign.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class StateManager:
    """Manages task execution state tracking."""

    def __init__(self, base_path: str = ".pentest"):
        """
        Initialize StateManager.

        Args:
            base_path: Root path of pentest campaign (default: .pentest)
        """
        self.base_path = Path(base_path)
        self.tasks_dir = self.base_path / "tasks"

    def get_state_file_path(self, task_id: str) -> Path:
        """
        Get path to state.json file for a task.

        Args:
            task_id: Task identifier (e.g., "4.1.2-fingerprint-webserver")

        Returns:
            Path object pointing to state.json
        """
        # Extract section from task_id (e.g., "4.1" from "4.1.2-fingerprint-webserver")
        section = ".".join(task_id.split(".")[:2])
        section_name = self._get_section_name(section)

        task_dir = self.tasks_dir / section_name / task_id
        return task_dir / "state.json"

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

    def read_state(self, task_id: str) -> Dict:
        """
        Read state from state.json file.

        Args:
            task_id: Task identifier

        Returns:
            Dictionary containing task state, or empty state if file doesn't exist
        """
        state_file = self.get_state_file_path(task_id)

        if not state_file.exists():
            return self._create_empty_state(task_id)

        with open(state_file, "r") as f:
            return json.load(f)

    def write_state(self, task_id: str, state: Dict) -> None:
        """
        Write state to state.json file.

        Args:
            task_id: Task identifier
            state: State dictionary to write
        """
        state_file = self.get_state_file_path(task_id)
        state_file.parent.mkdir(parents=True, exist_ok=True)

        with open(state_file, "w") as f:
            json.dump(state, f, indent=2)

    def update_status(
        self, task_id: str, status: str, agent: Optional[str] = None
    ) -> None:
        """
        Update task status with automatic timestamp handling.

        Args:
            task_id: Task identifier
            status: New status (pending, in_progress, completed, failed)
            agent: Agent name (optional)
        """
        state = self.read_state(task_id)
        state["status"] = status

        if agent:
            state["assigned_agent"] = agent

        # Set timestamps based on status transitions
        if status == "in_progress" and not state.get("started_at"):
            state["started_at"] = datetime.now().isoformat()
            state["attempts"] = state.get("attempts", 0) + 1
        elif status in ["completed", "failed"]:
            state["completed_at"] = datetime.now().isoformat()

        self.write_state(task_id, state)

    def add_finding(self, task_id: str, finding_id: str) -> None:
        """
        Add finding ID to task state.

        Args:
            task_id: Task identifier
            finding_id: Finding identifier to add
        """
        state = self.read_state(task_id)

        if "findings" not in state:
            state["findings"] = []

        if finding_id not in state["findings"]:
            state["findings"].append(finding_id)

        self.write_state(task_id, state)

    def add_note(self, task_id: str, note: str) -> None:
        """
        Add note to task state.

        Args:
            task_id: Task identifier
            note: Note text to add
        """
        state = self.read_state(task_id)

        if "notes" not in state:
            state["notes"] = []

        state["notes"].append(note)
        self.write_state(task_id, state)

    def _create_empty_state(self, task_id: str) -> Dict:
        """Create empty state structure for new task."""
        return {
            "task_id": task_id,
            "name": task_id.split("-", 1)[1] if "-" in task_id else task_id,
            "status": "pending",
            "started_at": None,
            "completed_at": None,
            "assigned_agent": None,
            "attempts": 0,
            "findings": [],
            "notes": [],
        }

    def get_all_states(self, section: Optional[str] = None) -> List[Dict]:
        """
        Get all task states, optionally filtered by section.

        Args:
            section: Optional section filter (e.g., "4.1")

        Returns:
            List of state dictionaries
        """
        states = []

        if section:
            section_name = self._get_section_name(section)
            section_dir = self.tasks_dir / section_name
            if section_dir.exists():
                for task_dir in section_dir.iterdir():
                    if task_dir.is_dir():
                        state_file = task_dir / "state.json"
                        if state_file.exists():
                            with open(state_file, "r") as f:
                                states.append(json.load(f))
        else:
            # Get all states from all sections
            for section_dir in self.tasks_dir.iterdir():
                if section_dir.is_dir():
                    for task_dir in section_dir.iterdir():
                        if task_dir.is_dir():
                            state_file = task_dir / "state.json"
                            if state_file.exists():
                                with open(state_file, "r") as f:
                                    states.append(json.load(f))

        return states
