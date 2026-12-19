# Automated File Organizer

A beginner-friendly yet professional Python command-line tool that automatically sorts cluttered directories by file extension into well-structured category folders.

## Features

- **Command-line directory input** with clear validation and error reporting.
- **Automatic file categorization** (case-insensitive) into:
  - **Documents:** `.pdf`, `.doc`, `.docx`, `.txt`, `.ppt`, `.pptx`, `.xls`, `.xlsx`
  - **Images:** `.jpg`, `.jpeg`, `.png`, `.gif`, `.svg`, `.webp`
  - **Videos:** `.mp4`, `.mkv`, `.avi`, `.mov`
  - **Audio:** `.mp3`, `.wav`, `.aac`, `.flac`
  - **Archives:** `.zip`, `.rar`, `.7z`, `.tar`, `.gz`
  - **Code:** `.py`, `.java`, `.js`, `.html`, `.css`, `.cpp`
  - **Others:** Any unsupported, unknown, or missing file extensions
- **On-demand folder creation** without creating duplicate folders.
- **Safe file movement** using `shutil.move()`, preventing overwrites by renaming duplicate filenames (for example, `report.pdf` → `report (1).pdf`).
- **Smart skipping** for subdirectories, symbolic links, hidden/system files (such as `.DS_Store`, `Thumbs.db`, `desktop.ini`), and the organizer scripts themselves.
- **Detailed activity summary** displaying per-category counts, scanned/moved/skipped totals, rename notices, and error counts.
- **Zero external dependencies** — built entirely with the Python standard library.

## Technologies Used

- Python 3 (standard library only)
- `argparse` — command-line argument parsing
- `os` — directory scanning, existence, and permission checks
- `pathlib` — clean, cross-platform path manipulation
- `shutil` — safe file moving
- `dataclasses` — structured activity summaries

## Project Structure

```text
automated-file-organizer/
├── main.py
├── organizer.py
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Installation

1. **Clone the repository** (or download the project files):
   ```bash
   git clone https://github.com/your-username/automated-file-organizer.git
   cd automated-file-organizer
   ```

2. **Verify Python 3 is installed**:
   ```bash
   python3 --version
   ```
   (Python 3.8 or newer is recommended.)

3. **Optional: Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # macOS / Linux
   # venv\Scripts\activate       # Windows
   ```

4. **Check `requirements.txt`**:
   No external packages are required because the project uses only Python's built-in modules.

## How to Run

Pass the path of the directory you want to organize as a command-line argument:

```bash
python3 main.py "/path/to/your/folder"
```

### Examples

On macOS / Linux:
```bash
python3 main.py "/Users/username/Downloads"
```

On Windows:
```bash
python main.py "C:\Users\username\Downloads"
```

To view CLI help:
```bash
python3 main.py --help
```

### Running in VS Code

1. Open the project folder in VS Code (**File → Open Folder...**).
2. Open the integrated terminal (**Terminal → New Terminal**).
3. Run the script against a dedicated test folder first:
   ```bash
   python3 main.py "./test_folder"
   ```

## Example Output

```text
====================================
       AUTOMATED FILE ORGANIZER
====================================
Scanning directory...

Documents: 5 files moved
Images: 8 files moved
Videos: 2 files moved
Audio: 3 files moved
Archives: 1 file moved
Code: 2 files moved
Others: 1 file moved

------------------------------------
Total Files Scanned: 22
Successfully Moved: 22
Skipped Files: 0
Errors: 0
------------------------------------
Organization Completed Successfully!
```

When duplicate filenames, hidden files, protected scripts, or errors occur, informative log lines are displayed right above the summary:

```text
[SKIPPED] Hidden/system file ignored: .DS_Store
[RENAMED] 'notes.txt' -> 'Documents/notes (1).txt'
```

## Error Handling

The tool gracefully handles:
- Missing or empty directory paths
- Paths pointing to a file instead of a directory
- Permission errors when reading directories, creating folders, or moving files
- Duplicate filenames (auto-renamed instead of overwritten)
- Unsupported or extensionless files (moved to `Others`)
- File movement failures (`OSError` / `shutil.Error`)

## Future Improvements

- Add a `--dry-run` mode to preview moves before modifying any files.
- Add a `--recursive` flag to optionally organize files inside nested subfolders.
- Add an `--undo` feature backed by a JSON move history log.
- Support custom category mappings via a configuration file (`config.json`).
- Add optional file logging (for example, saving run history to a `.log` file).
- Build a lightweight desktop GUI using `tkinter`.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Author

Developed by **Ramprasadh** as a Python automation project for internship submission.
