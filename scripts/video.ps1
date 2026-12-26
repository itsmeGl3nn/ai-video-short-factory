$ErrorActionPreference = 'Stop'
$python = if ($env:REEL_PYTHON) { $env:REEL_PYTHON } else { "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" }
& $python -B -X utf8 "$PSScriptRoot/video.py" @args
exit $LASTEXITCODE
