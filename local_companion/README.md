# Local Desktop Companion

A clean, offline Windows desktop preferences application built with Python's standard library.

## Scope

This is a standalone project. It does not connect to the internet, require an account or license key, install drivers, inspect other processes, or interact with any game. It intentionally contains no game-memory access, automation, overlays, or gameplay modification.

## Features

- Local JSON settings stored under the current user's application data directory.
- Theme preference (System, Light, Dark).
- Language preference (English, Arabic).
- Compact layout and desktop notification preference toggles.
- Save, load, and delete named local preference profiles.\n- Reset to defaults.
- Import/export settings as JSON.
- Automated unit tests for settings validation, persistence, and profile management.
- Windows executable packaging workflow; the built EXE is published as a short-lived GitHub Actions artifact.

## Requirements

- Windows 10/11
- Python 3.10+ (Tkinter included with the standard Windows installer)

## Run

From the repository root:

```powershell
py -3.10 -m local_companion
```

Or:

```powershell
python -m local_companion
```

## Build a Windows executable

The Windows Build workflow creates `RRLocalCompanion.exe` on pull requests and pushes to the project branch. On pushes, the executable is published as an asset in the **Local Companion Windows Build** pre-release (`local-companion-build`), avoiding GitHub Actions artifact storage quotas. Pull-request runs only verify that the executable builds.

To build locally on Windows:

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean --windowed --onefile --name RRLocalCompanion --paths . launcher.py
```

The executable is written to `dist\\RRLocalCompanion.exe`.

## Test

```powershell
python -m unittest discover -s tests -v
```

## Data location

Settings are stored in:

`%APPDATA%\RRLocalCompanion\settings.json`

No settings are uploaded or synchronized.