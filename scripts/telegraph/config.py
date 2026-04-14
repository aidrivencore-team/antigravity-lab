from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import os
from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration for Telegraph publishing."""
    author: str
    author_url: str
    docs_root: str
    registry_file: str
    telegraph_token: Optional[str] = None


def load_config(env_path: Optional[str] = None) -> Config:
    """
    Load configuration from environment variables.

    Args:
        env_path: Optional path to .env file. If not provided,
                  looks for .env in current directory.

    Returns:
        Config object with all configuration values.

    Raises:
        ValueError: If required config values are missing.
    """
    if env_path:
        load_dotenv(env_path)
    else:
        load_dotenv()

    author = os.getenv('TELEGRAPH_AUTHOR')
    if not author:
        raise ValueError("TELEGRAPH_AUTHOR environment variable is required")

    author_url = os.getenv('TELEGRAPH_AUTHOR_URL', 'https://telegra.ph')
    docs_root = os.getenv('DOCS_ROOT', 'docs')
    registry_file = os.getenv('REGISTRY_FILE', 'docs/telegraph-registry.yaml')
    telegraph_token = os.getenv('TELEGRAPH_TOKEN')

    return Config(
        author=author,
        author_url=author_url,
        docs_root=docs_root,
        registry_file=registry_file,
        telegraph_token=telegraph_token
    )
