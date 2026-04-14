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
