#!/usr/bin/env bash
set -euo pipefail

# Resolve paths relative to this script, regardless of the caller's directory.
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ! -x .venv/bin/python ]]; then
    echo "Missing .venv/bin/python. Create the virtual environment as described in README.md first." >&2
    exit 1
fi

source .venv/bin/activate

python - <<'PY'
from pathlib import Path
import re
import tomllib

path = Path("pyproject.toml")
text = path.read_text()
version = tomllib.loads(text)["project"]["version"]
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise SystemExit(f"Expected a major.minor.patch version, got {version!r}")
major, minor, patch = map(int, version.split("."))
new_version = f"{major}.{minor}.{patch + 1}"
updated, count = re.subn(
    rf'(?m)^(version\s*=\s*[\x22\x27]){re.escape(version)}([\x22\x27])',
    lambda match: f"{match[1]}{new_version}{match[2]}",
    text,
)
if count != 1:
    raise SystemExit("Expected exactly one matching version assignment in pyproject.toml")
path.write_text(updated)
print(f"Version: {version} -> {new_version}", flush=True)
PY

python -m pip install -e .
exec python -m desktop_book_player "$@"
