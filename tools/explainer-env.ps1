# Dot-source in a dedicated process. Only this process and its children see the tools.
$factoryRoot = Join-Path (Split-Path $PSScriptRoot -Parent) '.factory'
$env:TALKING_EXPLAINER_HOME = Join-Path (Split-Path $factoryRoot -Parent) 'assets/projects/video/g-edge/home'
$env:PYTHONPATH = "$factoryRoot\av-compat;$factoryRoot\python"
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:HF_HUB_OFFLINE = '1'
$env:HYPERFRAMES_NO_AUTO_INSTALL = '1'
$env:HYPERFRAMES_NO_UPDATE_CHECK = '1'
$env:HYPERFRAMES_NO_TELEMETRY = '1'
$env:HYPERFRAMES_CACHE_DIR = Join-Path $factoryRoot 'cache'
$env:HYPERFRAMES_BROWSER_PATH = "$env:USERPROFILE\.cache\hyperframes\chrome\chrome-headless-shell\win64-152.0.7977.30\chrome-headless-shell-win64\chrome-headless-shell.exe"
$env:HYPERFRAMES_CLI = "$factoryRoot\js\node_modules\hyperframes\bin\hyperframes.mjs"
$env:FFMPEG = "$factoryRoot\bin\ffmpeg.exe"
$env:FFPROBE = "$factoryRoot\bin\ffprobe.exe"
$env:PATH = "$factoryRoot\bin;$factoryRoot\js\node_modules\.bin;$env:PATH"
$env:npm_config_offline = 'true'
$env:npm_config_yes = 'false'
