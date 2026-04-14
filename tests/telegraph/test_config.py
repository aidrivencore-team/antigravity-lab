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

def test_config_defaults():
    """Test default values when env vars not set."""
    # Clear env vars
    for key in ['TELEGRAPH_AUTHOR', 'TELEGRAPH_AUTHOR_URL', 'DOCS_ROOT', 'REGISTRY_FILE']:
        os.environ.pop(key, None)

    config = load_config()

    assert config.author is None  # Or required, will fail if not set
    assert config.docs_root == 'docs'
    assert config.registry_file == 'docs/telegraph-registry.yaml'

def test_config_from_dotenv(tmp_path):
    """Test loading from .env file."""
    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=FromFile\nDOCS_ROOT=custom_docs\n")

    config = load_config(env_path=str(env_file))

    assert config.author == 'FromFile'
    assert config.docs_root == 'custom_docs'
