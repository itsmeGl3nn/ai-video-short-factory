$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = $env:REEL_PYTHON
if (-not $python) {
    $choices = @(
        (Join-Path $root '.venv/Scripts/python.exe'),
        (Join-Path $root '.venv/bin/python'),
        (Join-Path $HOME '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
    )
    $python = $choices | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if (-not $python) { $python = (Get-Command python -CommandType Application -ErrorAction Stop).Source }
}
& $python -B -X utf8 "$PSScriptRoot/video.py" @args
exit $LASTEXITCODE
