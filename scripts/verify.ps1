param([string]$PythonExecutable = "")

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $PythonExecutable) { $PythonExecutable = Join-Path $Root ".venv\Scripts\python.exe" }

Push-Location $Root
try {
    & $PythonExecutable -m pytest
    if ($LASTEXITCODE -ne 0) { throw "Backend tests failed" }
    Push-Location (Join-Path $Root "frontend")
    try {
        & npx --yes pnpm@10.20.0 install --frozen-lockfile
        if ($LASTEXITCODE -ne 0) { throw "Frontend frozen installation failed" }
        foreach ($Check in @("test", "typecheck", "lint", "build")) {
            & npx --yes pnpm@10.20.0 run $Check
            if ($LASTEXITCODE -ne 0) { throw "Frontend $Check failed" }
        }
        & npx --yes pnpm@10.20.0 audit
        if ($LASTEXITCODE -ne 0) { throw "Production dependency audit failed" }
    } finally { Pop-Location }
} finally { Pop-Location }
