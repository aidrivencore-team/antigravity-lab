from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict
import yaml
from datetime import datetime


@dataclass
class RegistryEntry:
    """Single registry entry: file path → Telegraph URL."""
    telegraph_url: str
    created: str
    updated: str


class Registry:
    """Manages the registry of published files."""

    def __init__(self, registry_file: str):
        """
        Initialize registry.

        Args:
            registry_file: Path to YAML registry file
        """
        self.registry_file = Path(registry_file)
        self.entries: Dict[str, RegistryEntry] = {}
        self._load()

    def _load(self) -> None:
        """Load registry from YAML file if it exists."""
        if not self.registry_file.exists():
            self.entries = {}
            return

        try:
            with open(self.registry_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}

            self.entries = {}
            for file_path, entry_data in data.items():
                self.entries[file_path] = RegistryEntry(
                    telegraph_url=entry_data['telegraph_url'],
                    created=entry_data['created'],
                    updated=entry_data['updated']
                )
        except Exception as e:
            raise ValueError(f"Реестр повреждён. Исправьте вручную: {self.registry_file}\nОшибка: {e}")

    def add_entry(
        self,
        file_path: str,
        telegraph_url: str,
        created: Optional[str] = None
    ) -> None:
        """
        Add new entry to registry.

        Args:
            file_path: Path to markdown file
            telegraph_url: Published Telegraph URL
            created: Creation date (default: today)
        """
        if created is None:
            created = datetime.now().strftime("%Y-%m-%d")

        updated = datetime.now().strftime("%Y-%m-%d")

        self.entries[file_path] = RegistryEntry(
            telegraph_url=telegraph_url,
            created=created,
            updated=updated
        )

    def update_entry(
        self,
        file_path: str,
        updated: Optional[str] = None
    ) -> None:
        """
        Update existing entry's update date.

        Args:
            file_path: Path to markdown file
            updated: Update date (default: today)
        """
        if file_path not in self.entries:
            raise KeyError(f"Entry not found: {file_path}")

        if updated is None:
            updated = datetime.now().strftime("%Y-%m-%d")

        entry = self.entries[file_path]
        self.entries[file_path] = RegistryEntry(
            telegraph_url=entry.telegraph_url,
            created=entry.created,
            updated=updated
        )

    def get_entry(self, file_path: str) -> Optional[RegistryEntry]:
        """
        Get entry from registry.

        Args:
            file_path: Path to markdown file

        Returns:
            RegistryEntry or None if not found
        """
        return self.entries.get(file_path)

    def save(self) -> None:
        """Save registry to YAML file."""
        self.registry_file.parent.mkdir(parents=True, exist_ok=True)

        data = {}
        for file_path, entry in self.entries.items():
            data[file_path] = {
                'telegraph_url': entry.telegraph_url,
                'created': entry.created,
                'updated': entry.updated
            }

        with open(self.registry_file, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
