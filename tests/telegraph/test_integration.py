import tempfile
import os
from pathlib import Path
from unittest.mock import patch, Mock
import pytest
from scripts.telegraph.main import PublishWorkflow


@pytest.fixture(autouse=True)
def clean_env():
    """Clean environment variables between tests."""
    # Save original env
    original_env = os.environ.copy()

    # Clear telegraph-related env vars
    for key in list(os.environ.keys()):
        if key.startswith('TELEGRAPH_') or key in ['DOCS_ROOT', 'REGISTRY_FILE']:
            del os.environ[key]

    yield

    # Restore original env
    os.environ.clear()
    os.environ.update(original_env)


@patch('scripts.telegraph.api.TelegraphAPI.create_page')
@patch('scripts.telegraph.api.TelegraphAPI.upload_file')
def test_full_workflow_new_article(mock_upload, mock_create, tmp_path):
    """Test complete workflow: create new article with images."""
    # Setup
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()

    images_dir = docs_dir / "images"
    images_dir.mkdir()
    (images_dir / "diagram.png").write_bytes(b"fake")

    md_file = docs_dir / "test.md"
    md_file.write_text("""# Test Article

This is a test.

![Diagram](./images/diagram.png)

More text.

<!-- PRIVATE START -->
Private content
<!-- PRIVATE END -->

Public content.
""")

    env_file = tmp_path / ".env"
    docs_root_abs = str(docs_dir)
    registry_file_abs = str(docs_dir / "registry.yaml")
    env_file.write_text(f"TELEGRAPH_AUTHOR=Виталий\nDOCS_ROOT={docs_root_abs}\nREGISTRY_FILE={registry_file_abs}\n")

    mock_upload.return_value = "https://telegra.ph/file/abc123.png"
    mock_create.return_value = {
        'path': 'Test-Article-01',
        'url': 'https://telegra.ph/Test-Article-01'
    }

    # Run workflow
    workflow = PublishWorkflow(str(md_file), env_path=str(env_file))
    result = workflow.publish_new()

    # Verify
    assert result['url'] == 'https://telegra.ph/Test-Article-01'
    mock_upload.assert_called_once()
    mock_create.assert_called_once()

    # Check registry was updated
    registry_file = tmp_path / "docs" / "registry.yaml"
    assert registry_file.exists()
    content = registry_file.read_text()
    assert "Test Article" not in content  # Registry stores paths, not titles
    assert "https://telegra.ph/Test-Article-01" in content


@patch('scripts.telegraph.api.TelegraphAPI.edit_page')
def test_full_workflow_update_article(mock_edit, tmp_path):
    """Test complete workflow: update existing article."""
    # Setup
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()

    md_file = docs_dir / "test.md"
    md_file.write_text("# Updated Article\n\nNew content")

    registry_file = docs_dir / "registry.yaml"
    registry_file.write_text("""test.md:
  telegraph_url: https://telegra.ph/Test-Article-01
  created: "2026-04-14"
  updated: "2026-04-14"
""")

    env_file = tmp_path / ".env"
    docs_root_abs = str(docs_dir)
    registry_file_abs = str(docs_dir / "registry.yaml")
    env_file.write_text(f"TELEGRAPH_AUTHOR=Виталий\nDOCS_ROOT={docs_root_abs}\nREGISTRY_FILE={registry_file_abs}\n")

    mock_edit.return_value = {
        'path': 'Test-Article-01',
        'url': 'https://telegra.ph/Test-Article-01'
    }

    # Run workflow
    workflow = PublishWorkflow(str(md_file), env_path=str(env_file))
    result = workflow.publish_update('Test-Article-01')

    # Verify
    assert result['url'] == 'https://telegra.ph/Test-Article-01'
    mock_edit.assert_called_once()
