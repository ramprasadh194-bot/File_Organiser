"""Core file organization logic for the Automated File Organizer."""

from __future__ import annotations

import os
import shutil
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

# Mapping of destination folder names to their supported file extensions.
FILE_CATEGORIES: dict[str, tuple[str, ...]] = {
    "Documents": (
        ".pdf",
        ".doc",
        ".docx",
        ".txt",
        ".ppt",
        ".pptx",
        ".xls",
        ".xlsx",
    ),
    "Images": (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"),
    "Videos": (".mp4", ".mkv", ".avi", ".mov"),
    "Audio": (".mp3", ".wav", ".aac", ".flac"),
    "Archives": (".zip", ".rar", ".7z", ".tar", ".gz"),
    "Code": (".py", ".java", ".js", ".html", ".css", ".cpp"),
}

DEFAULT_CATEGORY = "Others"

# Ordered list of all category folder names for consistent reporting.
ALL_CATEGORIES: tuple[str, ...] = (*FILE_CATEGORIES.keys(), DEFAULT_CATEGORY)

# Reverse lookup table for fast extension-to-category matching.
EXTENSION_TO_CATEGORY: dict[str, str] = {
    extension: category
    for category, extensions in FILE_CATEGORIES.items()
    for extension in extensions
}

# Common hidden or OS-generated system filenames to skip (lowercase).
SYSTEM_FILES: frozenset[str] = frozenset(
    {
        ".ds_store",
        "desktop.ini",
        "thumbs.db",
    }
)


@dataclass
class OrganizationSummary:
    """Tracks activity counts and messages from an organization run."""

    scanned: int = 0
    moved: int = 0
    skipped: int = 0
    errors: int = 0
    renamed: int = 0
    categorized: dict[str, int] = field(
        default_factory=lambda: {category: 0 for category in ALL_CATEGORIES}
    )
    messages: list[str] = field(default_factory=list)


def validate_directory(directory_path: str | Path) -> Path:
    """Validate that a given path exists, is a directory, and is accessible.

    Args:
        directory_path: Path provided by the user.

    Returns:
        The resolved Path object for the validated directory.

    Raises:
        FileNotFoundError: If the path does not exist.
        NotADirectoryError: If the path points to a file instead of a folder.
        PermissionError: If the program lacks permission to access the folder.
    """
    raw_text = str(directory_path).strip()
    if not raw_text:
        raise FileNotFoundError("Directory path cannot be empty.")

    path = Path(raw_text).expanduser()

    if not os.path.exists(path):
        raise FileNotFoundError(f"Directory does not exist: {path}")

    if not path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {path}")

    if not os.access(path, os.R_OK | os.X_OK):
        raise PermissionError(f"Permission denied accessing directory: {path}")

    return path.resolve()


def is_hidden_or_system_file(file_path: Path) -> bool:
    """Return True if the file is hidden or a known OS system file."""
    name = file_path.name
    return name.startswith(".") or name.lower() in SYSTEM_FILES


def get_file_category(file_path: Path) -> str:
    """Determine the target category folder for a file based on its extension.

    Files with unknown or missing extensions are placed in "Others".
    """
    extension = file_path.suffix.lower()
    return EXTENSION_TO_CATEGORY.get(extension, DEFAULT_CATEGORY)


def ensure_category_folder(base_dir: Path, category: str) -> Path:
    """Create a category folder inside base_dir if it does not already exist.

    Args:
        base_dir: Root directory being organized.
        category: Category folder name (for example, "Documents").

    Returns:
        Path to the ensured category folder.
    """
    category_dir = base_dir / category
    category_dir.mkdir(parents=True, exist_ok=True)
    return category_dir


def get_unique_destination(destination_dir: Path, filename: str) -> Path:
    """Build a non-colliding file path inside destination_dir.

    If a file with the same name already exists, appends " (1)", " (2)", etc.
    before the file extension so existing files are never overwritten.
    """
    candidate = destination_dir / filename
    if not candidate.exists():
        return candidate

    source_path = Path(filename)
    stem = source_path.stem
    suffix = source_path.suffix
    counter = 1

    while True:
        new_name = f"{stem} ({counter}){suffix}"
        candidate = destination_dir / new_name
        if not candidate.exists():
            return candidate
        counter += 1


def move_file_safely(source: Path, category_dir: Path) -> tuple[Path, bool]:
    """Move source into category_dir without overwriting existing files.

    Args:
        source: Existing file path to move.
        category_dir: Destination category directory.

    Returns:
        A tuple of (final_destination_path, was_renamed).
    """
    destination = get_unique_destination(category_dir, source.name)
    was_renamed = destination.name != source.name
    shutil.move(str(source), str(destination))
    return destination, was_renamed


def _resolve_protected_paths(protected_paths: Iterable[Path] | None) -> set[Path]:
    """Normalize script paths that must never be moved during organization."""
    resolved: set[Path] = {Path(__file__).resolve()}
    if protected_paths:
        for path in protected_paths:
            try:
                resolved.add(path.resolve())
            except OSError:
                continue
    return resolved


def organize_directory(
    directory: Path,
    protected_paths: Iterable[Path] | None = None,
) -> OrganizationSummary:
    """Organize top-level files inside directory into category subfolders.

    Directories, hidden/system files, symbolic links, and protected script
    files are safely skipped. Duplicate filenames are automatically renamed.

    Args:
        directory: Validated directory path to organize.
        protected_paths: Optional iterable of file paths that must not be moved.

    Returns:
        An OrganizationSummary containing counts and activity messages.
    """
    summary = OrganizationSummary()
    protected = _resolve_protected_paths(protected_paths)

    try:
        entries = sorted(os.scandir(directory), key=lambda item: item.name.lower())
    except PermissionError as exc:
        summary.errors += 1
        summary.messages.append(
            f"[ERROR] Permission denied reading directory '{directory}': {exc}"
        )
        return summary
    except OSError as exc:
        summary.errors += 1
        summary.messages.append(
            f"[ERROR] Could not read directory '{directory}': {exc}"
        )
        return summary

    for entry in entries:
        entry_path = Path(entry.path)

        # Skip subdirectories (including existing category folders).
        try:
            if entry.is_dir(follow_symlinks=False):
                continue
        except OSError as exc:
            summary.scanned += 1
            summary.errors += 1
            summary.messages.append(
                f"[ERROR] Could not inspect '{entry.name}': {exc}"
            )
            continue

        summary.scanned += 1

        # Skip symbolic links so external targets are not unintentionally altered.
        if entry.is_symlink():
            summary.skipped += 1
            summary.messages.append(
                f"[SKIPPED] Symbolic link ignored: {entry.name}"
            )
            continue

        # Never move hidden or OS-generated system files.
        if is_hidden_or_system_file(entry_path):
            summary.skipped += 1
            summary.messages.append(
                f"[SKIPPED] Hidden/system file ignored: {entry.name}"
            )
            continue

        # Never move the script files themselves if placed inside the target folder.
        try:
            resolved_entry = entry_path.resolve()
        except OSError:
            resolved_entry = entry_path

        if resolved_entry in protected:
            summary.skipped += 1
            summary.messages.append(
                f"[SKIPPED] Protected script file: {entry.name}"
            )
            continue

        category = get_file_category(entry_path)

        try:
            category_dir = ensure_category_folder(directory, category)
            destination, was_renamed = move_file_safely(entry_path, category_dir)
        except PermissionError as exc:
            summary.errors += 1
            summary.messages.append(
                f"[ERROR] Permission denied moving '{entry.name}': {exc}"
            )
            continue
        except (shutil.Error, OSError) as exc:
            summary.errors += 1
            summary.messages.append(
                f"[ERROR] Failed to move '{entry.name}': {exc}"
            )
            continue

        summary.moved += 1
        summary.categorized[category] += 1
        if was_renamed:
            summary.renamed += 1
            summary.messages.append(
                f"[RENAMED] '{entry.name}' -> '{category}/{destination.name}'"
            )

    return summary
