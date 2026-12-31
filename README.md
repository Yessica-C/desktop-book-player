# desktop-book-player
Multiplatform Desktop Audiobook player and library

Built with Python and PySide6 Qt Widgets.

## Development

Requires Python 3.11 or newer and a graphical desktop session.

Create and activate a virtual environment:

```sh
python -m venv .venv
```

On Linux/macOS: `source .venv/bin/activate`

On Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Install and run:

```sh
python -m pip install -e .
python -m desktop_book_player
```

The installation also provides the `desktop-book-player` command.

On Linux/macOS, after creating the virtual environment, you can also run:

```sh
./start.sh
```

On Windows PowerShell, run:

```powershell
.\start.ps1
```

The scripts use `.venv`, increment the patch version in `pyproject.toml` on each
run (for example, `1.0.0` to `1.0.1`), install the project in editable mode,
and launch the app. The version bump is kept even if installation or launch fails.

Application code lives in `src/desktop_book_player`: `app.py` creates the window,
and `__main__.py` provides the module entry point.
