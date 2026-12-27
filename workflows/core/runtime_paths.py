"""Offline dependency resolution, relative to this checkout unless explicitly configured."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .files import ROOT


def resources():
    return Path(os.environ.get("FACTORY_TOOLS") or ROOT).expanduser().resolve()/".factory"


def binary(name):
    override = os.environ.get(name.upper())
    if override:
        return shutil.which(override) or str(Path(override).expanduser().resolve())
    local = resources()/"bin"/(name + (".exe" if os.name=="nt" else ""))
    return str(local) if local.is_file() else shutil.which(name) or name


def model_path():
    return Path(os.environ.get("FACTORY_WHISPER_MODEL") or
                resources()/"models/faster-whisper-base.en").expanduser().resolve()


def font_path(bold=True):
    override = os.environ.get("FACTORY_FONT_BOLD" if bold else "FACTORY_FONT")
    if override:
        return Path(override).expanduser().resolve()
    filename = "arialbd.ttf" if bold else "arial.ttf"
    dirs = [resources()/"fonts"]
    if "WINDIR" in os.environ:
        dirs.append(Path(os.environ["WINDIR"])/"Fonts")
    return next((d/filename for d in dirs if (d/filename).is_file()), dirs[0]/filename)


def browser_path():
    supplied = os.environ.get("HYPERFRAMES_BROWSER_PATH")
    if supplied:
        return supplied
    home = Path(os.environ.get("HYPERFRAMES_CHROME_HOME") or
                Path.home()/".cache/hyperframes/chrome/chrome-headless-shell")
    found = list(home.glob("*/*/chrome-headless-shell.exe"))
    return str(max(found,key=lambda f:f.stat().st_mtime)) if found else shutil.which("chrome-headless-shell")


def health():
    """Inspect only. No probe encodes, network clients, package installers or writes."""
    checks = {}
    for tool in ("ffmpeg","ffprobe"):
        path = binary(tool)
        try:
            result = subprocess.run([path,"-version"],capture_output=True,timeout=10)
            ok = result.returncode == 0 and result.stdout.startswith(tool.encode()+b" version")
        except (OSError,subprocess.TimeoutExpired):
            ok = False
        checks[tool] = dict(path=path,ok=ok)
    for name,path in (("font",font_path()),("model",model_path()/"model.bin"),
                      ("tokenizer",model_path()/"tokenizer.json"),("model_config",model_path()/"config.json")):
        checks[name]=dict(path=str(path),ok=path.is_file() and path.stat().st_size>0)
    base=resources()
    for name in ("numpy","PIL","faster_whisper","ctranslate2","av","onnxruntime"):
        local=next((base/d/name for d in ("av-compat","python") if (base/d/name/"__init__.py").is_file()),None)
        spec=importlib.util.find_spec(name) if local is None else None
        checks[name]=dict(path=str(local or (spec.origin if spec else "")),ok=bool(local or spec))
    missing=[name for name,test in checks.items() if not test["ok"]]
    return dict(ok=not missing, missing=missing, checks=checks, root=str(ROOT),python=sys.executable)
