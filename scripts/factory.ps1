$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$python = if ($env:REEL_PYTHON) { $env:REEL_PYTHON } else { "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" }
$factoryArgs = $args
if ($factoryArgs[1] -eq 'video') { . "$root/tools/explainer-env.ps1" }
& $python -B "$PSScriptRoot/factory.py" @factoryArgs
exit $LASTEXITCODE
