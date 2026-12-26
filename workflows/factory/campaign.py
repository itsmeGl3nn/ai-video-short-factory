"""Confirmed, local campaign rules. Confirmation never grants release authority."""
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
import re

from workflows.core.files import digest, read_json
from workflows.core.hand_cut import source_file
from .model import inside, require, slug

FIELDS = {
    "campaign_id", "version", "sources", "allowed_uses", "platforms",
    "duration_seconds", "format", "caption_text", "hashtags", "disclosure",
    "watermark", "credits", "exclusions", "deadline",
}
FORMAT = {"width": 1080, "height": 1920, "fps": 30, "container": "mp4"}
PLATFORMS = {"youtube_shorts", "facebook_reels"}


def directory(root, name):
    return inside(root, ".factory", "work", slug(name))


def strings(values):
    return isinstance(values, list) and all(isinstance(s, str) and s.strip() for s in values)


def instant(value):
    t = datetime.fromisoformat(value)
    require(t.tzinfo is not None, "Include a timezone")
    return t


def validate(r):
    require(isinstance(r, dict) and r.keys() == FIELDS, "Incomplete or unknown rules fields")
    require(isinstance(r["campaign_id"], str) and r["campaign_id"].strip()
            and type(r["version"]) is int and r["version"] > 0, "Invalid campaign or version")
    for field in ("allowed_uses", "platforms", "credits", "hashtags", "exclusions"):
        require(strings(r[field]), "Expected text list for " + field)
    require(r["allowed_uses"] and r["platforms"] and set(r["platforms"]) <= PLATFORMS,
            "Supply campaign uses and supported platforms")
    require(isinstance(r["sources"], list) and r["sources"], "Missing source permissions")
    for s in r["sources"]:
        require(isinstance(s, dict) and isinstance(s.get("permission_evidence"), str)
                and s["permission_evidence"].strip(), "Missing source permission evidence")
        if "path" in s:
            require(set(s) == {"path", "sha256", "permission_evidence"}
                    and isinstance(s["path"], str) and Path(s["path"]).is_absolute()
                    and re.fullmatch("[a-f0-9]{64}", s["sha256"]), "Invalid local source grant")
        else:
            require(set(s) == {"url", "permission_evidence"} and isinstance(s["url"], str)
                    and s["url"].startswith("https://"), "Invalid link grant")
    bounds = r["duration_seconds"]
    require(isinstance(bounds, dict) and bounds.keys() == {"min", "max"}
            and all(type(n) in (int, float) and isfinite(n) for n in bounds.values())
            and 0 < bounds["min"] <= bounds["max"], "Invalid duration")
    require(r["format"] == FORMAT, "Unsupported clip format")
    captions = r["caption_text"]
    require(isinstance(captions, dict) and set(captions) == {"post_copy", "on_screen"}
            and captions["on_screen"] in ("required", "optional", "forbidden")
            and isinstance(captions["post_copy"], str), "Specify post and on-screen caption rules")
    disclosure = r["disclosure"]
    require(isinstance(disclosure, dict) and set(disclosure) == {"wording", "placement"}
            and isinstance(disclosure["wording"], str)
            and disclosure["placement"] in ("post", "on_screen", None)
            and bool(disclosure["wording"]) == bool(disclosure["placement"]), "Invalid disclosure")
    require(r["watermark"] in ("forbidden", "required", "optional"), "Invalid watermark rule")
    if r["deadline"] is not None:
        instant(r["deadline"])
    return r


def confirm(folder, supplied_hash):
    """Record a supplied operator decision, never auto-confirm during planning."""
    path = folder/"rules.json"
    rules = validate(read_json(path))
    require(digest(path) == supplied_hash, "Operator confirmation does not match rules.json bytes")
    record = dict(rules_sha256=supplied_hash, campaign_id=rules["campaign_id"],
                  version=rules["version"], confirmed_at=datetime.now(timezone.utc).isoformat())
    with (folder/"confirmation.json").open("x", encoding="utf8") as stream:
        import json
        json.dump(record, stream, indent=2)
    return record


def confirmed(folder):
    path = folder/"rules.json"
    require((folder/"confirmation.json").is_file(), "Missing rules confirmation")
    record = read_json(folder/"confirmation.json")
    sha = digest(path)
    r = validate(read_json(path))
    require(record.get("rules_sha256") == sha == digest(path)
            and record.get("version") == r["version"]
            and record.get("campaign_id") == r["campaign_id"]
            and record.get("confirmed_at"), "Changed rules or confirmation")
    return r, sha


def eligible(rules, use):
    require(use in rules["allowed_uses"], "Use outside confirmed permissions")
    require(not rules["deadline"] or instant(rules["deadline"]) >= datetime.now(timezone.utc),
            "Campaign deadline has passed")


def source_grant(rules, value):
    source = source_file(value)
    grants = [s for s in rules["sources"] if "path" in s and Path(s["path"]) == source]
    require(grants, "Source path outside confirmed campaign")
    sha = digest(source)
    require(any(s["sha256"] == sha for s in grants), "Source bytes outside confirmed campaign")
    return source, sha
