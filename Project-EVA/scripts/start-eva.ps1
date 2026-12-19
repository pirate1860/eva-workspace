param([int]$Port=8765)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) { throw "Run setup-eva.ps1 first." }
& $Python (Join-Path $Root "apps\eva-server\integration\server.py") serve --port $Port
exit $LASTEXITCODE
