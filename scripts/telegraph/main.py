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
