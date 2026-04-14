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
