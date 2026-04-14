import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pytest
from scripts.telegraph.main import PublishWorkflow


def test_workflow_init(tmp_path):
    """Test workflow initialization."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()

    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")

    workflow = PublishWorkflow(
        file_path=str(docs_dir / "test.md"),
        env_path=str(env_file)
    )

    assert workflow.config.author == "TestAuthor"


@patch('scripts.telegraph.main.validate_all')
def test_workflow_validate_file(mock_validate, tmp_path):
    """Test file validation in workflow."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    md_file = docs_dir / "test.md"
    md_file.write_text("# Test\n\nContent")

    env_file = tmp_path / ".env"
    env_file.write_text(f"TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT={str(docs_dir)}\nREGISTRY_FILE={str(docs_dir / 'registry.yaml')}\n")

    workflow = PublishWorkflow(
        file_path=str(md_file),
        env_path=str(env_file)
    )

    # Should not raise
    workflow.validate()
    mock_validate.assert_called_once()


def test_workflow_validate_missing_file(tmp_path):
    """Test validation fails for missing file."""
    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")

    workflow = PublishWorkflow(
        file_path="/nonexistent/file.md",
        env_path=str(env_file)
    )

    with pytest.raises(FileNotFoundError):
        workflow.validate()


@patch('scripts.telegraph.api.TelegraphAPI.create_page')
def test_workflow_publish_new_article(mock_create, tmp_path):
    """Test publishing new article."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    md_file = docs_dir / "test.md"
    md_file.write_text("# Test Article\n\nSome content")

    env_file = tmp_path / ".env"
    env_file.write_text(f"TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT={str(docs_dir)}\nREGISTRY_FILE={str(docs_dir / 'registry.yaml')}\n")

    mock_create.return_value = {
        'path': 'Test-Article-01',
        'url': 'https://telegra.ph/Test-Article-01'
    }

    with patch('scripts.telegraph.main.validate_all'):
        workflow = PublishWorkflow(
            file_path=str(md_file),
            env_path=str(env_file)
        )
        # Patch the config.docs_root to be absolute to avoid relative path issues
        workflow.config.docs_root = str(docs_dir)

        result = workflow.publish_new()

    assert result['url'] == 'https://telegra.ph/Test-Article-01'
    mock_create.assert_called_once()
