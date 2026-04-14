import tempfile
from pathlib import Path
import pytest
from scripts.telegraph.registry import Registry, RegistryEntry


def test_registry_entry_creation():
    """Test creating a registry entry."""
    entry = RegistryEntry(
        telegraph_url="https://telegra.ph/Test-01",
        created="2026-04-14",
        updated="2026-04-14"
    )

    assert entry.telegraph_url == "https://telegra.ph/Test-01"
    assert entry.created == "2026-04-14"
    assert entry.updated == "2026-04-14"


def test_registry_load_empty(tmp_path):
    """Test loading empty registry."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    assert len(registry.entries) == 0


def test_registry_load_existing(tmp_path):
    """Test loading existing registry."""
    registry_file = tmp_path / "registry.yaml"
    registry_file.write_text("""docs/test.md:
  telegraph_url: https://telegra.ph/Test-01
  created: "2026-04-14"
  updated: "2026-04-14"
""")

    registry = Registry(str(registry_file))

    assert len(registry.entries) == 1
    assert "docs/test.md" in registry.entries


def test_registry_add_entry(tmp_path):
    """Test adding entry to registry."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    registry.add_entry(
        file_path="docs/test.md",
        telegraph_url="https://telegra.ph/Test-01",
        created="2026-04-14"
    )

    assert "docs/test.md" in registry.entries
    assert registry.entries["docs/test.md"].telegraph_url == "https://telegra.ph/Test-01"


def test_registry_update_entry(tmp_path):
    """Test updating existing entry."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    registry.add_entry("docs/test.md", "https://telegra.ph/Test-01", "2026-04-14")
    registry.update_entry("docs/test.md", "2026-04-15")

    assert registry.entries["docs/test.md"].updated == "2026-04-15"


def test_registry_get_entry(tmp_path):
    """Test getting entry from registry."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    registry.add_entry("docs/test.md", "https://telegra.ph/Test-01", "2026-04-14")
    entry = registry.get_entry("docs/test.md")

    assert entry is not None
    assert entry.telegraph_url == "https://telegra.ph/Test-01"


def test_registry_get_missing_entry(tmp_path):
    """Test getting non-existent entry returns None."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    entry = registry.get_entry("docs/missing.md")

    assert entry is None


def test_registry_save(tmp_path):
    """Test saving registry to YAML file."""
    registry_file = tmp_path / "registry.yaml"
    registry = Registry(str(registry_file))

    registry.add_entry("docs/test.md", "https://telegra.ph/Test-01", "2026-04-14")
    registry.save()

    assert registry_file.exists()
    content = registry_file.read_text()
    assert "docs/test.md:" in content
    assert "https://telegra.ph/Test-01" in content
