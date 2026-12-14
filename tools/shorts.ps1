# Separate entry point. Scope media overrides to the child Python process.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$bundled = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$python = if ($env:REEL_PYTHON) { $env:REEL_PYTHON } elseif (Test-Path $bundled) { $bundled } else { 'python' }
$env:PYTHONPATH = "$root;$root/workflows/shorts-factory"
Push-Location -LiteralPath $root
try {
    & $python -B -m shorts @args
    $code = $LASTEXITCODE
} finally { Pop-Location }
exit $code
