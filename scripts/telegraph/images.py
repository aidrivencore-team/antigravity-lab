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
