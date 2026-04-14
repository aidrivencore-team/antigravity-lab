import os
import tempfile
from pathlib import Path
import pytest
from scripts.telegraph.config import Config, load_config

def test_load_config_from_env():
    """Test loading configuration from environment variables."""
    os.environ['TELEGRAPH_AUTHOR'] = 'TestAuthor'
    os.environ['TELEGRAPH_AUTHOR_URL'] = 'https://test.com'
    os.environ['DOCS_ROOT'] = 'docs'
    os.environ['REGISTRY_FILE'] = 'docs/registry.yaml'

    config = load_config()

    assert config.author == 'TestAuthor'
    assert config.author_url == 'https://test.com'
    assert config.docs_root == 'docs'
    assert config.registry_file == 'docs/registry.yaml'

def test_config_defaults_missing_author():
    """Test that ValueError is raised when TELEGRAPH_AUTHOR is missing."""
    # Clear env vars including TELEGRAPH_AUTHOR
    for key in ['TELEGRAPH_AUTHOR', 'TELEGRAPH_AUTHOR_URL', 'DOCS_ROOT', 'REGISTRY_FILE']:
        os.environ.pop(key, None)

    with pytest.raises(ValueError) as exc_info:
        load_config()

    assert "TELEGRAPH_AUTHOR" in str(exc_info.value)


def test_config_defaults_with_author():
    """Test default values when only TELEGRAPH_AUTHOR is set."""
    os.environ['TELEGRAPH_AUTHOR'] = 'TestAuthor'
    # Clear other env vars
    for key in ['TELEGRAPH_AUTHOR_URL', 'DOCS_ROOT', 'REGISTRY_FILE']:
        os.environ.pop(key, None)

    config = load_config()

    assert config.author == 'TestAuthor'
    assert config.author_url == 'https://telegra.ph'
    assert config.docs_root == 'docs'
    assert config.registry_file == 'docs/telegraph-registry.yaml'

def test_config_from_dotenv(tmp_path):
    """Test loading from .env file."""
    # Clear env vars to avoid interference
    for key in ['TELEGRAPH_AUTHOR', 'TELEGRAPH_AUTHOR_URL', 'DOCS_ROOT', 'REGISTRY_FILE']:
        os.environ.pop(key, None)

    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=FromFile\nDOCS_ROOT=custom_docs\n")

    config = load_config(env_path=str(env_file))

    assert config.author == 'FromFile'
    assert config.docs_root == 'custom_docs'
