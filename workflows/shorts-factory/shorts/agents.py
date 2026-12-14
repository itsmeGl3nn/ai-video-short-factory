"""Read role instructions without granting agent files permission to execute code."""
from pathlib import Path
from workflows.core.files import read_json

def roles():
    folder = Path(__file__).resolve().parents[1]/"agents"
    definitions = sorted((read_json(f) for f in folder.glob("*.json")), key=lambda x:x["order"])
    if [r["order"] for r in definitions] != list(range(1,10)) or len({r["id"] for r in definitions}) != 9:
        raise ValueError("Expected nine ordered agent contracts.")
    return {r["id"]:r for r in definitions}
