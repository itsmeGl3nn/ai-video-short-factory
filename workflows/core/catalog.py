from pathlib import Path
from .files import read_json


def validate_styles(brief, supported=None):
    styles = {s["id"]: s for s in read_json(Path(__file__).with_name("animation-styles.json"))}
    ids = brief.get("styleIds")
    if not isinstance(ids, list) or not ids or any(type(i) != int for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("validate-brief requires distinct integer styleIds.")
    for i in ids:
        if not styles.get(i, {}).get("accepted") or (supported is not None and i not in supported):
            raise ValueError(f"validate-brief: unsupported style {i}.")
    return [styles[i]["check"] for i in ids]
