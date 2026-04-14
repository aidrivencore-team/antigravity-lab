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
