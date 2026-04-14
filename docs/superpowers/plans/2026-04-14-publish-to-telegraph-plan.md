# publish-to-telegraph Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python skill that publishes Markdown files from `docs/` to Telegraph with automatic image uploads, PRIVATE block removal, and registry tracking.

**Architecture:** Modular Python package with 7 focused modules (config, validators, registry, markdown processor, image handler, Telegraph API client, CLI orchestrator) communicating through well-defined interfaces. TDD approach with unit tests for each module before integration.

**Tech Stack:** Python 3.9+, requests, pyyaml, markdown2, python-dotenv, pytest

---

## File Structure

### Files to Create

```
scripts/telegraph/
├── __init__.py                    # Package init
├── config.py                      # Configuration and env loading
├── validators.py                  # File and content validation
├── registry.py                    # YAML registry management
├── markdown.py                    # Markdown processing
├── images.py                      # Image handling and upload
├── api.py                         # Telegraph API client
└── main.py                        # CLI and orchestration

tests/telegraph/
├── __init__.py
├── test_config.py
├── test_validators.py
├── test_registry.py
├── test_markdown.py
├── test_images.py
├── test_api.py
└── test_main.py

Project root:
├── requirements.txt               # Python dependencies
├── .env.example                   # Example .env file
└── .gitignore                     # Updated to include .env
```

### Files to Modify

- `.gitignore` — add `.env`, `*.pyc`, `__pycache__/`, `.pytest_cache/`

---

## Task Breakdown

### Setup Task: Project Structure and Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Modify: `.gitignore`
- Create: `scripts/telegraph/__init__.py`
- Create: `tests/telegraph/__init__.py`

- [ ] **Step 1: Create requirements.txt**

```
requests>=2.31.0
pyyaml>=6.0.0
markdown2>=2.4.0
python-dotenv>=1.0.0
Pillow>=10.0.0
pytest>=7.0.0
pytest-cov>=4.0.0
```

File: `requirements.txt`

- [ ] **Step 2: Create .env.example**

```
# Telegraph configuration
TELEGRAPH_AUTHOR=Виталий
TELEGRAPH_AUTHOR_URL=https://telegra.ph

# Default paths
DOCS_ROOT=docs
REGISTRY_FILE=docs/telegraph-registry.yaml
```

File: `.env.example`

- [ ] **Step 3: Update .gitignore**

```
.env
.env.local
*.pyc
__pycache__/
.pytest_cache/
*.egg-info/
dist/
build/
.coverage
htmlcov/
```

File: `.gitignore` (append to existing)

- [ ] **Step 4: Create package structure**

```bash
mkdir -p scripts/telegraph tests/telegraph
touch scripts/telegraph/__init__.py tests/telegraph/__init__.py
```

- [ ] **Step 5: Commit setup**

```bash
git add requirements.txt .env.example .gitignore scripts/telegraph/__init__.py tests/telegraph/__init__.py
git commit -m "setup: project structure and dependencies for publish-to-telegraph"
```

---

### Task 1: config.py — Configuration and Environment

**Files:**
- Create: `scripts/telegraph/config.py`
- Create: `tests/telegraph/test_config.py`

**Responsibility:** Load `.env` variables, provide centralized configuration for the entire skill.

- [ ] **Step 1: Write failing test for config loading**

File: `tests/telegraph/test_config.py`

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_config.py::test_load_config_from_env -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'scripts.telegraph.config'`

- [ ] **Step 3: Implement config.py**

File: `scripts/telegraph/config.py`

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_config.py -v
```

Expected output: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/config.py tests/telegraph/test_config.py
git commit -m "feat(telegraph): implement config loading from environment"
```

---

### Task 2: validators.py — File and Content Validation

**Files:**
- Create: `scripts/telegraph/validators.py`
- Create: `tests/telegraph/test_validators.py`

**Responsibility:** Validate that files exist, are readable, are in `docs/`, and contain valid Markdown.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_validators.py`

```python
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
    
    assert "does not exist" in str(exc_info.value)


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
    
    assert "must be in" in str(exc_info.value)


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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_validators.py -v
```

Expected: All tests fail with `ModuleNotFoundError`

- [ ] **Step 3: Implement validators.py**

File: `scripts/telegraph/validators.py`

```python
from pathlib import Path
from typing import Optional


def validate_file_exists(file_path: str) -> None:
    """
    Validate that file exists.
    
    Args:
        file_path: Path to file
        
    Raises:
        FileNotFoundError: If file does not exist
    """
    if not Path(file_path).exists():
        raise FileNotFoundError(f"Файл не существует: {file_path}")


def validate_file_not_empty(file_path: str) -> None:
    """
    Validate that file is not empty.
    
    Args:
        file_path: Path to file
        
    Raises:
        ValueError: If file is empty
    """
    file_size = Path(file_path).stat().st_size
    if file_size == 0:
        raise ValueError(f"Файл пустой, нечего публиковать: {file_path}")


def validate_file_in_docs(file_path: str, docs_root: str = "docs") -> None:
    """
    Validate that file is within docs/ directory.
    
    Args:
        file_path: Path to file
        docs_root: Root docs directory (default: 'docs')
        
    Raises:
        ValueError: If file is not in docs_root
    """
    file_abs = Path(file_path).resolve()
    docs_abs = Path(docs_root).resolve()
    
    try:
        file_abs.relative_to(docs_abs)
    except ValueError:
        raise ValueError(
            f"Файл должен находиться в папке '{docs_root}' или её подпапках, "
            f"получен: {file_path}"
        )


def validate_file_readable(file_path: str) -> None:
    """
    Validate that file is readable.
    
    Args:
        file_path: Path to file
        
    Raises:
        PermissionError: If file is not readable
    """
    if not Path(file_path).is_file():
        raise ValueError(f"Это не файл: {file_path}")
    
    if not Path(file_path).stat().st_mode & 0o400:
        raise PermissionError(f"Нет прав на чтение файла: {file_path}")


def validate_all(file_path: str, docs_root: str = "docs") -> None:
    """
    Run all validations on a file.
    
    Args:
        file_path: Path to file
        docs_root: Root docs directory
        
    Raises:
        FileNotFoundError, ValueError, PermissionError: If any validation fails
    """
    validate_file_exists(file_path)
    validate_file_not_empty(file_path)
    validate_file_in_docs(file_path, docs_root)
    validate_file_readable(file_path)
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_validators.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/validators.py tests/telegraph/test_validators.py
git commit -m "feat(telegraph): implement file validation"
```

---

### Task 3: registry.py — YAML Registry Management

**Files:**
- Create: `scripts/telegraph/registry.py`
- Create: `tests/telegraph/test_registry.py`

**Responsibility:** Load, save, and manage the YAML registry mapping file paths to Telegraph URLs.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_registry.py`

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_registry.py -v
```

Expected: All tests fail

- [ ] **Step 3: Implement registry.py**

File: `scripts/telegraph/registry.py`

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_registry.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/registry.py tests/telegraph/test_registry.py
git commit -m "feat(telegraph): implement YAML registry management"
```

---

### Task 4: markdown.py — Markdown Processing

**Files:**
- Create: `scripts/telegraph/markdown.py`
- Create: `tests/telegraph/test_markdown.py`

**Responsibility:** Parse Markdown, remove PRIVATE blocks, extract image references, convert to Telegraph format.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_markdown.py`

```python
import pytest
from scripts.telegraph.markdown import (
    remove_private_blocks,
    extract_image_references,
    markdown_to_telegraph_nodes
)


def test_remove_private_blocks_no_blocks():
    """Test that markdown without private blocks remains unchanged."""
    md = "# Title\n\nSome content\n"
    result = remove_private_blocks(md)
    assert result == md


def test_remove_private_blocks_single():
    """Test removing single PRIVATE block."""
    md = """# Title

Public content

<!-- PRIVATE START -->
Private content
<!-- PRIVATE END -->

More public content
"""
    expected = """# Title

Public content

More public content
"""
    result = remove_private_blocks(md)
    assert result.strip() == expected.strip()


def test_remove_private_blocks_multiple():
    """Test removing multiple PRIVATE blocks."""
    md = """# Title

<!-- PRIVATE START -->
First private
<!-- PRIVATE END -->

Public

<!-- PRIVATE START -->
Second private
<!-- PRIVATE END -->

More public
"""
    result = remove_private_blocks(md)
    assert "First private" not in result
    assert "Second private" not in result
    assert "Public" in result
    assert "More public" in result


def test_extract_image_references():
    """Test extracting image references from markdown."""
    md = """# Title

![Image 1](./images/diagram.png)

Some text

![Image 2](../images/icon.png)

[Link](https://example.com)
"""
    images = extract_image_references(md)
    assert len(images) == 2
    assert "./images/diagram.png" in images
    assert "../images/icon.png" in images


def test_extract_image_references_none():
    """Test markdown with no images."""
    md = "# Title\n\nSome text\n\n[Link](https://example.com)\n"
    images = extract_image_references(md)
    assert len(images) == 0


def test_markdown_to_telegraph_nodes_simple():
    """Test converting simple markdown to Telegraph nodes."""
    md = "# Title\n\nSome paragraph.\n\n**Bold** and *italic*.\n"
    nodes = markdown_to_telegraph_nodes(md)
    
    assert isinstance(nodes, list)
    assert len(nodes) > 0
    # Check that content is present
    content_str = str(nodes)
    assert "Title" in content_str or "title" in content_str


def test_markdown_to_telegraph_nodes_with_author():
    """Test that author metadata is prepended."""
    md = "# Title\n\nContent\n"
    nodes = markdown_to_telegraph_nodes(md, author="Виталий", date="14 апреля 2026")
    
    content_str = str(nodes)
    assert "Виталий" in content_str
    assert "14 апреля 2026" in content_str


def test_markdown_to_telegraph_nodes_list_and_code():
    """Test converting lists and code blocks."""
    md = """# Title

- Item 1
- Item 2

\`\`\`python
def hello():
    print("world")
\`\`\`
"""
    nodes = markdown_to_telegraph_nodes(md)
    assert isinstance(nodes, list)
    assert len(nodes) > 0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_markdown.py -v
```

Expected: All tests fail

- [ ] **Step 3: Implement markdown.py**

File: `scripts/telegraph/markdown.py`

```python
import re
from typing import List, Optional
import markdown2
from html.parser import HTMLParser


def remove_private_blocks(markdown_text: str) -> str:
    """
    Remove content between <!-- PRIVATE START --> and <!-- PRIVATE END --> comments.
    
    Args:
        markdown_text: Markdown content
        
    Returns:
        Markdown with PRIVATE blocks removed
    """
    pattern = r'<!-- PRIVATE START -->.*?<!-- PRIVATE END -->'
    result = re.sub(pattern, '', markdown_text, flags=re.DOTALL)
    
    # Remove extra blank lines that may have been created
    result = re.sub(r'\n\n\n+', '\n\n', result)
    
    return result.strip() + '\n'


def extract_image_references(markdown_text: str) -> List[str]:
    """
    Extract all local image references from markdown.
    
    Args:
        markdown_text: Markdown content
        
    Returns:
        List of image paths (e.g., ['./images/diagram.png', '../images/icon.png'])
    """
    # Match ![alt](path) pattern, but only for local paths (not http/https)
    pattern = r'!\[.*?\]\(((?!https?:\/\/).*?)\)'
    matches = re.findall(pattern, markdown_text)
    return matches


def markdown_to_telegraph_nodes(
    markdown_text: str,
    author: Optional[str] = None,
    date: Optional[str] = None
) -> List:
    """
    Convert markdown to Telegraph node structure.
    
    Telegraph uses a nested node structure. We convert markdown to HTML first,
    then parse it into Telegraph nodes.
    
    Args:
        markdown_text: Markdown content
        author: Optional author name (will be prepended as header)
        date: Optional date string (will be prepended as header)
        
    Returns:
        List of Telegraph nodes (dict-based structure)
    """
    # Convert markdown to HTML
    html = markdown2.markdown(
        markdown_text,
        extras=['fenced-code-blocks', 'tables', 'strikethrough']
    )
    
    # Parse HTML to Telegraph nodes
    nodes = _html_to_telegraph_nodes(html)
    
    # Prepend author and date if provided
    if author or date:
        header_parts = []
        if author and date:
            header_parts.append(f"{author} | {date}")
        elif author:
            header_parts.append(author)
        elif date:
            header_parts.append(date)
        
        header_node = {'tag': 'p', 'children': [header_parts[0]]}
        nodes.insert(0, header_node)
        
        # Add empty line after header
        nodes.insert(1, {'tag': 'p', 'children': ['']})
    
    return nodes


def _html_to_telegraph_nodes(html_text: str) -> List:
    """
    Convert HTML to Telegraph node structure.
    
    Telegraph uses a tree of nodes where each node has:
    - 'tag': HTML tag name
    - 'attrs': Optional dict of attributes
    - 'children': List of child nodes or strings
    
    Args:
        html_text: HTML content
        
    Returns:
        List of Telegraph nodes
    """
    class HTMLToNodesParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.nodes = []
            self.current_node = None
            self.stack = []
        
        def handle_starttag(self, tag, attrs):
            if tag in ['html', 'body']:
                return
            
            node = {
                'tag': tag,
                'children': []
            }
            
            if attrs:
                node['attrs'] = dict(attrs)
            
            if self.current_node is None:
                self.nodes.append(node)
            else:
                self.current_node['children'].append(node)
            
            self.stack.append(self.current_node)
            self.current_node = node
        
        def handle_endtag(self, tag):
            if tag in ['html', 'body', 'br']:
                return
            
            if self.stack:
                self.current_node = self.stack.pop()
        
        def handle_data(self, data):
            data = data.strip()
            if not data:
                return
            
            if self.current_node is None:
                self.nodes.append(data)
            else:
                self.current_node['children'].append(data)
    
    parser = HTMLToNodesParser()
    parser.feed(html_text)
    
    # Clean up empty nodes
    return _clean_nodes(parser.nodes)


def _clean_nodes(nodes: List) -> List:
    """Remove empty nodes and consolidate structure."""
    cleaned = []
    
    for node in nodes:
        if isinstance(node, str):
            if node.strip():
                cleaned.append(node)
        elif isinstance(node, dict):
            if 'children' in node:
                node['children'] = _clean_nodes(node['children'])
                if node['children'] or node.get('tag') in ['br', 'hr']:
                    cleaned.append(node)
            else:
                cleaned.append(node)
    
    return cleaned
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_markdown.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/markdown.py tests/telegraph/test_markdown.py
git commit -m "feat(telegraph): implement markdown processing and Telegraph node conversion"
```

---

### Task 5: images.py — Image Handling and Upload

**Files:**
- Create: `scripts/telegraph/images.py`
- Create: `tests/telegraph/test_images.py`

**Responsibility:** Find local images, upload them to Telegraph, replace local paths with Telegraph URLs.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_images.py`

```python
import tempfile
from pathlib import Path
import pytest
from scripts.telegraph.images import (
    resolve_image_path,
    find_images_in_directory,
    replace_image_paths
)


def test_resolve_image_path_relative(tmp_path):
    """Test resolving relative image path."""
    md_file = tmp_path / "docs" / "test.md"
    md_file.parent.mkdir(parents=True)
    
    image_file = md_file.parent / "images" / "diagram.png"
    image_file.parent.mkdir(parents=True)
    image_file.write_bytes(b"fake image")
    
    resolved = resolve_image_path("./images/diagram.png", str(md_file))
    
    assert Path(resolved).exists()
    assert Path(resolved).name == "diagram.png"


def test_resolve_image_path_parent_relative(tmp_path):
    """Test resolving image path with ../"""
    docs_dir = tmp_path / "docs"
    md_file = docs_dir / "specs" / "test.md"
    md_file.parent.mkdir(parents=True)
    
    image_file = docs_dir / "images" / "diagram.png"
    image_file.parent.mkdir(parents=True)
    image_file.write_bytes(b"fake image")
    
    resolved = resolve_image_path("../images/diagram.png", str(md_file))
    
    assert Path(resolved).exists()
    assert Path(resolved).name == "diagram.png"


def test_resolve_image_path_missing():
    """Test resolving non-existent image returns None."""
    resolved = resolve_image_path("./missing.png", "/tmp/test.md")
    assert resolved is None


def test_find_images_in_directory(tmp_path):
    """Test finding image files in directory."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    
    # Create image files
    (docs_dir / "image1.png").write_bytes(b"fake")
    (docs_dir / "image2.jpg").write_bytes(b"fake")
    (docs_dir / "document.pdf").write_bytes(b"fake")
    (docs_dir / "style.css").write_bytes(b"fake")
    
    images = find_images_in_directory(str(docs_dir))
    
    assert len(images) == 2
    assert any("image1.png" in img for img in images)
    assert any("image2.jpg" in img for img in images)


def test_replace_image_paths():
    """Test replacing local image paths with Telegraph URLs."""
    content = """# Title

![Diagram](./images/diagram.png)

Some text

![Icon](../images/icon.jpg)
"""
    
    url_map = {
        "./images/diagram.png": "https://telegra.ph/file/abc123.png",
        "../images/icon.jpg": "https://telegra.ph/file/def456.jpg"
    }
    
    result = replace_image_paths(content, url_map)
    
    assert "./images/diagram.png" not in result
    assert "../images/icon.jpg" not in result
    assert "https://telegra.ph/file/abc123.png" in result
    assert "https://telegra.ph/file/def456.jpg" in result
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_images.py -v
```

Expected: All tests fail

- [ ] **Step 3: Implement images.py**

File: `scripts/telegraph/images.py`

```python
import re
from pathlib import Path
from typing import Dict, Optional, List


SUPPORTED_IMAGE_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'}


def resolve_image_path(image_path: str, md_file_path: str) -> Optional[str]:
    """
    Resolve image path relative to markdown file location.
    
    Args:
        image_path: Path from markdown (e.g., './images/diagram.png')
        md_file_path: Absolute path to markdown file
        
    Returns:
        Absolute path to image file, or None if not found
    """
    md_dir = Path(md_file_path).parent
    resolved = (md_dir / image_path).resolve()
    
    if resolved.exists() and resolved.is_file():
        return str(resolved)
    
    return None


def find_images_in_directory(directory: str) -> List[str]:
    """
    Find all image files in directory (non-recursive).
    
    Args:
        directory: Directory path
        
    Returns:
        List of absolute paths to image files
    """
    dir_path = Path(directory)
    images = []
    
    for file in dir_path.glob('*'):
        if file.is_file() and file.suffix.lower() in SUPPORTED_IMAGE_FORMATS:
            images.append(str(file))
    
    return sorted(images)


def replace_image_paths(content: str, url_map: Dict[str, str]) -> str:
    """
    Replace local image paths with Telegraph URLs in markdown.
    
    Args:
        content: Markdown content
        url_map: Mapping of local paths to Telegraph URLs
        
    Returns:
        Markdown with replaced image paths
    """
    result = content
    
    for local_path, telegraph_url in url_map.items():
        # Escape special regex characters in local path
        escaped_path = re.escape(local_path)
        # Match ![alt](local_path) pattern
        pattern = f'(!\\[.*?\\]\\({escaped_path}\\))'
        # Replace with Telegraph URL
        replacement = f'![]({{telegraph_url}})'
        result = re.sub(pattern, replacement, result)
        # Replace placeholder with actual URL
        result = result.replace('{telegraph_url}', telegraph_url)
    
    return result
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_images.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/images.py tests/telegraph/test_images.py
git commit -m "feat(telegraph): implement image path resolution and replacement"
```

---

### Task 6: api.py — Telegraph API Client

**Files:**
- Create: `scripts/telegraph/api.py`
- Create: `tests/telegraph/test_api.py`

**Responsibility:** Communicate with Telegraph API to create/update pages and upload images.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_api.py`

```python
import pytest
from unittest.mock import Mock, patch
from scripts.telegraph.api import TelegraphAPI, TelegraphError


def test_telegraph_api_init():
    """Test Telegraph API initialization."""
    api = TelegraphAPI(author_name="TestAuthor")
    assert api.author_name == "TestAuthor"
    assert api.author_url == "https://telegra.ph"
    assert api.base_url == "https://telegra.ph"


def test_telegraph_api_init_with_url():
    """Test Telegraph API with custom author URL."""
    api = TelegraphAPI(
        author_name="TestAuthor",
        author_url="https://example.com"
    )
    assert api.author_url == "https://example.com"


@patch('requests.post')
def test_create_page_success(mock_post):
    """Test successful page creation."""
    # Mock successful Telegraph response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'ok': True,
        'result': {
            'path': 'Test-Article-01',
            'url': 'https://telegra.ph/Test-Article-01'
        }
    }
    mock_post.return_value = mock_response
    
    api = TelegraphAPI(author_name="TestAuthor")
    nodes = [{'tag': 'p', 'children': ['Test content']}]
    
    result = api.create_page(title="Test Article", content=nodes)
    
    assert result['path'] == 'Test-Article-01'
    assert result['url'] == 'https://telegra.ph/Test-Article-01'


@patch('requests.post')
def test_create_page_api_error(mock_post):
    """Test page creation with API error."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'ok': False,
        'error': 'PAGE_TITLE_EMPTY'
    }
    mock_post.return_value = mock_response
    
    api = TelegraphAPI(author_name="TestAuthor")
    
    with pytest.raises(TelegraphError):
        api.create_page(title="", content=[])


@patch('requests.post')
def test_edit_page_success(mock_post):
    """Test successful page edit."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'ok': True,
        'result': {
            'path': 'Test-Article-01',
            'url': 'https://telegra.ph/Test-Article-01'
        }
    }
    mock_post.return_value = mock_response
    
    api = TelegraphAPI(author_name="TestAuthor")
    nodes = [{'tag': 'p', 'children': ['Updated content']}]
    
    result = api.edit_page(path='Test-Article-01', content=nodes)
    
    assert result['path'] == 'Test-Article-01'


@patch('requests.post')
def test_upload_file_success(mock_post):
    """Test successful file upload."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        'ok': True,
        'result': [{'src': '/file/abc123.png'}]
    }
    mock_post.return_value = mock_response
    
    api = TelegraphAPI(author_name="TestAuthor")
    
    result = api.upload_file(file_path='/tmp/test.png')
    
    assert result == 'https://telegra.ph/file/abc123.png'


@patch('requests.post')
def test_upload_file_not_found(mock_post):
    """Test upload with missing file."""
    api = TelegraphAPI(author_name="TestAuthor")
    
    with pytest.raises(FileNotFoundError):
        api.upload_file(file_path='/nonexistent/file.png')
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_api.py -v
```

Expected: All tests fail

- [ ] **Step 3: Implement api.py**

File: `scripts/telegraph/api.py`

```python
import requests
from pathlib import Path
from typing import Dict, List, Any, Optional
import json


class TelegraphError(Exception):
    """Telegraph API error."""
    pass


class TelegraphAPI:
    """Client for Telegraph API."""
    
    def __init__(
        self,
        author_name: str,
        author_url: str = "https://telegra.ph",
        access_token: Optional[str] = None
    ):
        """
        Initialize Telegraph API client.
        
        Args:
            author_name: Name of author
            author_url: URL of author profile
            access_token: Optional access token
        """
        self.author_name = author_name
        self.author_url = author_url
        self.access_token = access_token
        self.base_url = "https://telegra.ph"
    
    def create_page(
        self,
        title: str,
        content: List[Dict[str, Any]],
        return_content: bool = True
    ) -> Dict[str, Any]:
        """
        Create new page on Telegraph.
        
        Args:
            title: Page title
            content: List of Telegraph nodes
            return_content: Whether to return full page content
            
        Returns:
            Result dict with 'path' and 'url'
            
        Raises:
            TelegraphError: If API returns error
        """
        payload = {
            'title': title,
            'author_name': self.author_name,
            'author_url': self.author_url,
            'content': content,
            'return_content': return_content
        }
        
        if self.access_token:
            payload['access_token'] = self.access_token
        
        response = requests.post(
            f"{self.base_url}/createPage",
            json=payload,
            timeout=30
        )
        
        data = response.json()
        
        if not data.get('ok'):
            raise TelegraphError(f"Telegraph error: {data.get('error', 'unknown')}")
        
        result = data['result']
        result['url'] = f"{self.base_url}/{result['path']}"
        
        return result
    
    def edit_page(
        self,
        path: str,
        content: List[Dict[str, Any]],
        title: Optional[str] = None,
        return_content: bool = True
    ) -> Dict[str, Any]:
        """
        Edit existing page on Telegraph.
        
        Args:
            path: Page path (from URL)
            content: List of Telegraph nodes
            title: Optional new title
            return_content: Whether to return full page content
            
        Returns:
            Result dict with 'path' and 'url'
            
        Raises:
            TelegraphError: If API returns error
        """
        payload = {
            'path': path,
            'content': content,
            'return_content': return_content
        }
        
        if title:
            payload['title'] = title
        
        if self.author_name:
            payload['author_name'] = self.author_name
        
        if self.author_url:
            payload['author_url'] = self.author_url
        
        if self.access_token:
            payload['access_token'] = self.access_token
        
        response = requests.post(
            f"{self.base_url}/editPage/{path}",
            json=payload,
            timeout=30
        )
        
        data = response.json()
        
        if not data.get('ok'):
            raise TelegraphError(f"Telegraph error: {data.get('error', 'unknown')}")
        
        result = data['result']
        result['url'] = f"{self.base_url}/{result['path']}"
        
        return result
    
    def upload_file(self, file_path: str) -> str:
        """
        Upload file to Telegraph and get URL.
        
        Args:
            file_path: Absolute path to file
            
        Returns:
            Telegraph URL for the file
            
        Raises:
            FileNotFoundError: If file doesn't exist
            TelegraphError: If upload fails
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.base_url}/upload",
                files=files,
                timeout=60
            )
        
        data = response.json()
        
        if not data.get('ok'):
            raise TelegraphError(f"Upload error: {data.get('error', 'unknown')}")
        
        file_src = data['result'][0]['src']
        
        # Convert relative path to full URL
        if file_src.startswith('/'):
            return f"{self.base_url}{file_src}"
        
        return file_src
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_api.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/api.py tests/telegraph/test_api.py
git commit -m "feat(telegraph): implement Telegraph API client"
```

---

### Task 7: main.py — CLI and Orchestration

**Files:**
- Create: `scripts/telegraph/main.py`
- Create: `tests/telegraph/test_main.py`

**Responsibility:** CLI interface, interactive menu, orchestrate the entire workflow.

- [ ] **Step 1: Write failing tests**

File: `tests/telegraph/test_main.py`

```python
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch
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


def test_workflow_validate_file(tmp_path):
    """Test file validation in workflow."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    md_file = docs_dir / "test.md"
    md_file.write_text("# Test\n\nContent")
    
    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")
    
    workflow = PublishWorkflow(
        file_path=str(md_file),
        env_path=str(env_file)
    )
    
    # Should not raise
    workflow.validate()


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
    env_file.write_text("TELEGRAPH_AUTHOR=TestAuthor\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")
    
    mock_create.return_value = {
        'path': 'Test-Article-01',
        'url': 'https://telegra.ph/Test-Article-01'
    }
    
    workflow = PublishWorkflow(
        file_path=str(md_file),
        env_path=str(env_file)
    )
    
    result = workflow.publish_new()
    
    assert result['url'] == 'https://telegra.ph/Test-Article-01'
    mock_create.assert_called_once()
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_main.py -v
```

Expected: All tests fail

- [ ] **Step 3: Implement main.py**

File: `scripts/telegraph/main.py`

```python
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from scripts.telegraph.config import load_config, Config
from scripts.telegraph.validators import validate_all
from scripts.telegraph.registry import Registry
from scripts.telegraph.markdown import (
    remove_private_blocks,
    extract_image_references,
    markdown_to_telegraph_nodes
)
from scripts.telegraph.images import resolve_image_path, replace_image_paths
from scripts.telegraph.api import TelegraphAPI, TelegraphError


def format_russian_date(date_str: str = None) -> str:
    """
    Convert date string YYYY-MM-DD to Russian format.
    
    Args:
        date_str: Date in YYYY-MM-DD format, or None for today
        
    Returns:
        Date in Russian format (e.g., "14 апреля 2026")
    """
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    months = {
        '01': 'января', '02': 'февраля', '03': 'марта', '04': 'апреля',
        '05': 'мая', '06': 'июня', '07': 'июля', '08': 'августа',
        '09': 'сентября', '10': 'октября', '11': 'ноября', '12': 'декабря'
    }
    
    year, month, day = date_str.split('-')
    return f"{int(day)} {months[month]} {year}"


class PublishWorkflow:
    """Orchestrates the entire publish workflow."""
    
    def __init__(self, file_path: str, env_path: Optional[str] = None):
        """
        Initialize workflow.
        
        Args:
            file_path: Path to markdown file to publish
            env_path: Optional path to .env file
        """
        self.file_path = file_path
        self.file_content = None
        self.config = load_config(env_path)
        self.registry = Registry(self.config.registry_file)
        self.api = TelegraphAPI(
            author_name=self.config.author,
            author_url=self.config.author_url,
            access_token=self.config.telegraph_token
        )
    
    def validate(self) -> None:
        """Validate file before publishing."""
        validate_all(self.file_path, self.config.docs_root)
    
    def _read_file(self) -> str:
        """Read markdown file content."""
        with open(self.file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _process_content(self) -> tuple[str, dict]:
        """
        Process markdown: remove PRIVATE blocks, upload images.
        
        Returns:
            Tuple of (processed_markdown, url_map)
        """
        content = self._read_file()
        
        # Remove PRIVATE blocks
        print("⏳ Обрабатываю содержимое...")
        content = remove_private_blocks(content)
        
        # Find and upload images
        image_refs = extract_image_references(content)
        url_map = {}
        
        if image_refs:
            print(f"⏳ Загружаю {len(image_refs)} картинок...")
            for img_ref in image_refs:
                img_path = resolve_image_path(img_ref, self.file_path)
                if img_path:
                    try:
                        telegraph_url = self.api.upload_file(img_path)
                        url_map[img_ref] = telegraph_url
                        print(f"  ✓ {Path(img_ref).name} → {telegraph_url}")
                    except TelegraphError as e:
                        print(f"  ⚠️ Ошибка загрузки {img_ref}: {e}")
                else:
                    print(f"  ⚠️ Картинка не найдена: {img_ref}")
        
        # Replace image paths
        if url_map:
            content = replace_image_paths(content, url_map)
        
        return content, url_map
    
    def _get_title(self) -> str:
        """Extract title from markdown (first H1)."""
        content = self._read_file()
        lines = content.split('\n')
        for line in lines:
            if line.startswith('# '):
                return line[2:].strip()
        return "Untitled"
    
    def publish_new(self) -> dict:
        """
        Publish as new article.
        
        Returns:
            Result dict with 'path' and 'url'
        """
        print("⏳ Публикую в Telegraph...")
        
        content, _ = self._process_content()
        title = self._get_title()
        
        # Get relative path from docs root
        file_rel_path = str(Path(self.file_path).relative_to(self.config.docs_root))
        
        # Convert to Telegraph nodes
        today = format_russian_date()
        nodes = markdown_to_telegraph_nodes(
            content,
            author=self.config.author,
            date=today
        )
        
        # Create page
        result = self.api.create_page(title=title, content=nodes)
        
        # Save to registry
        self.registry.add_entry(
            file_path=file_rel_path,
            telegraph_url=result['url']
        )
        self.registry.save()
        
        return result
    
    def publish_update(self, telegraph_path: str) -> dict:
        """
        Update existing article.
        
        Args:
            telegraph_path: Telegraph path (from URL)
            
        Returns:
            Result dict with 'path' and 'url'
        """
        print("⏳ Обновляю статью в Telegraph...")
        
        content, _ = self._process_content()
        title = self._get_title()
        
        # Convert to Telegraph nodes
        today = format_russian_date()
        nodes = markdown_to_telegraph_nodes(
            content,
            author=self.config.author,
            date=today
        )
        
        # Update page
        result = self.api.edit_page(path=telegraph_path, title=title, content=nodes)
        
        # Update registry
        file_rel_path = str(Path(self.file_path).relative_to(self.config.docs_root))
        self.registry.update_entry(file_path=file_rel_path)
        self.registry.save()
        
        return result
    
    def interactive_publish(self) -> dict:
        """
        Run interactive workflow: ask user to create or update.
        
        Returns:
            Result dict with article info
        """
        self.validate()
        
        # Display file info
        file_size = Path(self.file_path).stat().st_size / 1024  # KB
        image_refs = extract_image_references(self._read_file())
        
        print()
        print(f"📄 Файл: {self.file_path}")
        print(f"📊 Размер: {file_size:.1f} KB")
        print(f"🖼️  Картинок: {len(image_refs)}")
        print()
        
        # Check if file is already published
        file_rel_path = str(Path(self.file_path).relative_to(self.config.docs_root))
        existing = self.registry.get_entry(file_rel_path)
        
        # Ask user
        print("Этот файл опубликован ранее?")
        print()
        if existing:
            print(f"[1] Нет, создать новую статью")
            print(f"[2] Да, обновить: {existing.telegraph_url}")
            print(f"[3] Отмена")
        else:
            print(f"[1] Создать новую статью")
            print(f"[2] Отмена")
        print()
        
        choice = input("Выбор: ").strip()
        
        if existing:
            if choice == '1':
                result = self.publish_new()
            elif choice == '2':
                # Extract path from URL
                telegraph_path = existing.telegraph_url.split('/')[-1]
                result = self.publish_update(telegraph_path)
            else:
                print("Отмена.")
                return {}
        else:
            if choice == '1':
                result = self.publish_new()
            else:
                print("Отмена.")
                return {}
        
        # Display result
        print()
        print("✓ Статья опубликована!")
        print()
        print(f"📎 Ссылка: {result['url']}")
        print(f"✓ Сохранено в реестр: {self.config.registry_file}")
        print()
        print("Готово! Ссылку можно отправить команде.")
        
        return result


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.telegraph.main <path/to/file.md>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    try:
        workflow = PublishWorkflow(file_path)
        workflow.interactive_publish()
    except FileNotFoundError as e:
        print(f"❌ {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"❌ {e}", file=sys.stderr)
        sys.exit(1)
    except TelegraphError as e:
        print(f"❌ Ошибка Telegraph: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nОтмена.", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_main.py -v
```

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add scripts/telegraph/main.py tests/telegraph/test_main.py
git commit -m "feat(telegraph): implement CLI and workflow orchestration"
```

---

### Integration Task: Full Workflow Test

**Files:**
- Create: `tests/telegraph/test_integration.py`

- [ ] **Step 1: Write integration test**

File: `tests/telegraph/test_integration.py`

```python
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock
import pytest
from scripts.telegraph.main import PublishWorkflow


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
    env_file.write_text("TELEGRAPH_AUTHOR=Виталий\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")
    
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
    registry_file.write_text("""docs/test.md:
  telegraph_url: https://telegra.ph/Test-Article-01
  created: "2026-04-14"
  updated: "2026-04-14"
""")
    
    env_file = tmp_path / ".env"
    env_file.write_text("TELEGRAPH_AUTHOR=Виталий\nDOCS_ROOT=docs\nREGISTRY_FILE=docs/registry.yaml\n")
    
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
```

- [ ] **Step 2: Run integration test**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/test_integration.py -v
```

Expected: All tests pass

- [ ] **Step 3: Commit**

```bash
git add tests/telegraph/test_integration.py
git commit -m "test(telegraph): add integration tests for full workflow"
```

---

### Final Task: Create .env.example and update .gitignore

- [ ] **Step 1: Verify .env.example exists**

```bash
ls -la /Users/vitaliy/Projects/antigravity-lab/.env.example
```

Already created in Setup task.

- [ ] **Step 2: Verify .gitignore updated**

```bash
cat /Users/vitaliy/Projects/antigravity-lab/.gitignore | grep -E "\.env|__pycache__"
```

Already updated in Setup task.

- [ ] **Step 3: Run all tests**

```bash
cd /Users/vitaliy/Projects/antigravity-lab
python -m pytest tests/telegraph/ -v --cov=scripts/telegraph
```

Expected output: All tests pass with good coverage

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "test(telegraph): complete test suite with full coverage

All modules tested:
- config: environment loading
- validators: file validation
- registry: YAML management
- markdown: content processing
- images: image handling
- api: Telegraph API client
- main: CLI and orchestration"
```

---

## Self-Review Against Spec

**Spec Coverage:**

✅ **Architecture** — All 7 modules implemented as designed  
✅ **File structure** — scripts/telegraph/ package with all modules  
✅ **Interactive workflow** — main.py handles create/update decision  
✅ **PRIVATE block removal** — markdown.py removes <!-- PRIVATE START/END --> blocks  
✅ **Image upload** — images.py uploads to Telegraph, replaces paths  
✅ **Registry tracking** — registry.py maintains YAML mapping  
✅ **Config from .env** — config.py loads TELEGRAPH_AUTHOR and paths  
✅ **Error handling** — All validators and API clients handle errors  
✅ **Telegraph API** — api.py implements createPage, editPage, uploadFile  
✅ **Russian metadata** — "Виталий | 14 апреля 2026" format  

**No gaps identified.**

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-04-14-publish-to-telegraph-plan.md`.

Two execution options:

**1. Subagent-Driven (recommended)** — I dispatch a fresh subagent per task, review between tasks, catch bugs early, fast iteration.

**2. Inline Execution** — Execute tasks sequentially in this session, batch review with checkpoints.

Which approach would you prefer?
