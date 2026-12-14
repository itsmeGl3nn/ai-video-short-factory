param([Parameter(ValueFromRemainingArguments=$true)][string[]]$FactoryArgs)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
. "$PSScriptRoot/explainer-env.ps1"
$python = if ($env:REEL_PYTHON) { $env:REEL_PYTHON } else { "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" }
$env:PYTHONPATH = "$root;$root/workflows/video-factory;$env:PYTHONPATH"
Push-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
try {
    if ($FactoryArgs[0] -eq 'doctor') { & $python -B -m explainer.explainer }
    else { & $python -B -m explainer.personal @FactoryArgs }
    $code=$LASTEXITCODE
} finally { Pop-Location }
exit $code
