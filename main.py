#!/usr/bin/env python3
"""Command-line interface for the Automated File Organizer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import organizer
from organizer import (
    ALL_CATEGORIES,
    OrganizationSummary,
    organize_directory,
    validate_directory,
)

LINE_WIDTH = 36


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Automatically organize files in a directory into category folders "
            "based on their file extensions."
        )
    )
    parser.add_argument(
        "directory",
        help="Path to the directory whose files should be organized.",
    )
    return parser


def print_banner() -> None:
    """Display the application title banner."""
    print("=" * LINE_WIDTH)
    print("       AUTOMATED FILE ORGANIZER")
    print("=" * LINE_WIDTH)


def print_summary(summary: OrganizationSummary) -> None:
    """Print the categorized counts, totals, and final status report."""
    for category in ALL_CATEGORIES:
        count = summary.categorized[category]
        noun = "file" if count == 1 else "files"
        print(f"{category}: {count} {noun} moved")

    print()
    print("-" * LINE_WIDTH)
    print(f"Total Files Scanned: {summary.scanned}")
    print(f"Successfully Moved: {summary.moved}")
    print(f"Skipped Files: {summary.skipped}")
    print(f"Errors: {summary.errors}")
    print("-" * LINE_WIDTH)

    if summary.errors:
        print("Organization Completed With Errors.")
    else:
        print("Organization Completed Successfully!")


def get_protected_scripts() -> set[Path]:
    """Return script paths that must never be moved during execution."""
    protected: set[Path] = {
        Path(__file__).resolve(),
        Path(organizer.__file__).resolve(),
    }
    if sys.argv and sys.argv[0]:
        try:
            protected.add(Path(sys.argv[0]).resolve())
        except OSError:
            pass
    return protected


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, validate the directory, and organize its files."""
    parser = build_parser()
    args = parser.parse_args(argv)

    print_banner()

    try:
        target_directory = validate_directory(args.directory)
    except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print("Scanning directory...\n")
    summary = organize_directory(
        target_directory,
        protected_paths=get_protected_scripts(),
    )

    if summary.messages:
        for message in summary.messages:
            print(message)
        print()

    print_summary(summary)
    return 1 if summary.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
