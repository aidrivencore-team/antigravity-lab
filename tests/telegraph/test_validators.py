import tempfile
from pathlib import Path
import pytest
from scripts.telegraph.validators import (
    validate_file_exists,
    validate_file_not_empty,
    validate_file_in_docs,
    validate_file_readable
)


def test_validate_file_exists_success(tmp_path):
    """Test file existence check passes for existing file."""
    test_file = tmp_path / "test.md"
    test_file.write_text("# Test")

    # Should not raise
    validate_file_exists(str(test_file))


def test_validate_file_exists_fails_missing():
    """Test file existence check fails for missing file."""
    with pytest.raises(FileNotFoundError) as exc_info:
        validate_file_exists("/nonexistent/file.md")

    assert "не существует" in str(exc_info.value)


def test_validate_file_not_empty(tmp_path):
    """Test non-empty file passes validation."""
    test_file = tmp_path / "test.md"
    test_file.write_text("# Content")

    validate_file_not_empty(str(test_file))


def test_validate_file_not_empty_fails_empty(tmp_path):
    """Test empty file fails validation."""
    test_file = tmp_path / "test.md"
    test_file.write_text("")

    with pytest.raises(ValueError) as exc_info:
        validate_file_not_empty(str(test_file))

    assert "empty" in str(exc_info.value)


def test_validate_file_in_docs_success(tmp_path):
    """Test file in docs/ passes validation."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    test_file = docs_dir / "test.md"
    test_file.write_text("# Test")

    validate_file_in_docs(str(test_file), docs_root=str(docs_dir))


def test_validate_file_in_docs_fails_outside(tmp_path):
    """Test file outside docs/ fails validation."""
    test_file = tmp_path / "test.md"
    test_file.write_text("# Test")
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()

    with pytest.raises(ValueError) as exc_info:
        validate_file_in_docs(str(test_file), docs_root=str(docs_dir))

    assert "должен находиться" in str(exc_info.value)


def test_validate_file_readable(tmp_path):
    """Test file readability check."""
    test_file = tmp_path / "test.md"
    test_file.write_text("# Content")

    validate_file_readable(str(test_file))


def test_validate_file_readable_fails_no_permission(tmp_path):
    """Test unreadable file fails validation."""
    test_file = tmp_path / "test.md"
    test_file.write_text("# Content")
    test_file.chmod(0o000)

    try:
        with pytest.raises(PermissionError):
            validate_file_readable(str(test_file))
    finally:
        test_file.chmod(0o644)
