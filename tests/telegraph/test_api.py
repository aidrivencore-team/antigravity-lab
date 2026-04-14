import pytest
from unittest.mock import Mock, patch
from pathlib import Path
import tempfile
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

    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        temp_file = f.name

    try:
        result = api.upload_file(file_path=temp_file)
        assert result == 'https://telegra.ph/file/abc123.png'
    finally:
        Path(temp_file).unlink()


@patch('requests.post')
def test_upload_file_not_found(mock_post):
    """Test upload with missing file."""
    api = TelegraphAPI(author_name="TestAuthor")

    with pytest.raises(FileNotFoundError):
        api.upload_file(file_path='/nonexistent/file.png')
