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
if (-not $env:HYPERFRAMES_BROWSER_PATH) {
    $chromeHome = if ($env:HYPERFRAMES_CHROME_HOME) { $env:HYPERFRAMES_CHROME_HOME } else {
        Join-Path $HOME '.cache/hyperframes/chrome/chrome-headless-shell'
    }
    $shell = Get-ChildItem -Path (Join-Path $chromeHome '*/*/chrome-headless-shell.exe') -File -ErrorAction SilentlyContinue |
        Sort-Object -Property LastWriteTimeUtc -Descending | Select-Object -First 1
    if ($shell) { $env:HYPERFRAMES_BROWSER_PATH = $shell.FullName }
}
$env:HYPERFRAMES_CLI = "$factoryRoot\js\node_modules\hyperframes\bin\hyperframes.mjs"
$env:FFMPEG = "$factoryRoot\bin\ffmpeg.exe"
$env:FFPROBE = "$factoryRoot\bin\ffprobe.exe"
$env:PATH = "$factoryRoot\bin;$factoryRoot\js\node_modules\.bin;$env:PATH"
$env:npm_config_offline = 'true'
$env:npm_config_yes = 'false'
