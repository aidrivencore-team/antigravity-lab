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
