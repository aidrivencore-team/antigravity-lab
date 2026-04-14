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
