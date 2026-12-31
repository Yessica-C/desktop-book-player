# Resolve paths relative to this script, regardless of the caller's directory.
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    Write-Error "Missing .venv\Scripts\python.exe. Create the virtual environment as described in README.md first."
    exit 1
}

$bumpVersion = @'
from pathlib import Path
import re
import tomllib

path = Path("pyproject.toml")
text = path.read_text(encoding="utf-8")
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
path.write_text(updated, encoding="utf-8")
print(f"Version: {version} -> {new_version}", flush=True)
'@

$bumpVersionFile = [System.IO.Path]::GetTempFileName()
try {
    [System.IO.File]::WriteAllText(
        $bumpVersionFile,
        $bumpVersion,
        (New-Object System.Text.UTF8Encoding($false))
    )
    & $venvPython $bumpVersionFile
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Remove-Item -LiteralPath $bumpVersionFile -Force -ErrorAction SilentlyContinue
}

& $venvPython -m pip install -e .
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

& $venvPython -m desktop_book_player @args
exit $LASTEXITCODE
