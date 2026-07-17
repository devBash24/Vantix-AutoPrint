# Vantix AutoPrint

A lightweight Windows desktop app for drag-and-drop batch printing. Drop documents into the queue, pick a printer, set a delay between jobs, and let AutoPrint work through the list automatically.

## Features

- **Drag & drop** — Add files to the print queue by dropping them into the app
- **Print queue** — View file name and status (Pending, Printing, Completed, Failed); remove items or clear the queue
- **Printer selection** — Detect system printers, choose a default, and persist the choice locally
- **Print interval** — Set a delay in seconds between each job
- **Start / pause** — Toggle auto-print and control the queue manually
- **Manual add** — Use **Add Files** to pick documents from disk
- **Status** — Ready, Printing, Paused, or Error, with queue count and countdown to the next print

### Supported formats

- PDF
- DOC / DOCX
- JPG / PNG / TIFF

## Requirements

- **Windows** (desktop app; uses `pywin32` for printer integration)
- **Python 3.10+** (for development)

## Development setup

```powershell
cd "Vantix AutoPrint"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Runtime dependencies:

- `PySide6` — UI
- `pywin32` — Windows printing APIs

## Building executables

Install build tools and produce distributables with `build.py`:

```powershell
python build.py
```

| Mode | Command | Output |
|------|---------|--------|
| Both (default) | `python build.py` or `python build.py all` | Folder + portable exe |
| One-folder | `python build.py onedir` | `dist\VantixAutoPrint\VantixAutoPrint.exe` |
| Single-file | `python build.py onefile` | `dist\VantixAutoPrint-Portable.exe` |

Options:

- `--clean` — Remove `build/` and `dist/` before building
- `--no-install` — Skip `pip install -r requirements-build.txt`

You can also use `build.bat` or `build.ps1`; they run the same PyInstaller spec as `build.py all`.

## Project layout

```
app/        Application bootstrap, styles, logging
domain/     Core models and business rules
services/   Printing and file handling
ui/         PySide6 windows and widgets
workers/    Background queue / print workers
tools/      Bundled utilities (e.g. SumatraPDF.exe)
assets/     Icons and static resources
main.py     Entry point
```

## Release notes

Before shipping a Windows build:

1. Build both one-folder and portable artifacts (`python build.py all --clean`).
2. Test on a clean VM without Microsoft Word or installed printers.
3. Confirm PDF and image printing still works.
4. Code-sign executables before wide distribution to reduce SmartScreen and antivirus warnings.

See `product.md` for the full product requirements and release checklist.
