"""Single on-demand entry point. No publishing or paid fallback."""
from pathlib import Path
from workflows.core.projects import project, deliver
from workflows.core.catalog import validate_styles
from workflows.core.files import digest, read_json, save
from . import compose, personal

def main(action, slug):
    home = project("video", slug, action, Path(__file__).parents[1]/"briefs/turns-15.json")
    if not home:
        return
    spec = read_json(home/"brief.json")
    checks = validate_styles(spec, [2,4,5,30,39])
    if spec.get("renderer") != "hyperframes":
        raise ValueError("The active explainer uses HyperFrames.")
    if not spec.get("topic") or not spec.get("cta") or not spec.get("scenes"):
        raise ValueError("Missing topic, CTA or scenes.")
    compose.validate_illustrations(spec)
    ids = set()
    for scene in spec["scenes"]:
        if not scene["text"].strip() or not scene["title"].strip() or not scene["id"] or scene["id"] in ids:
            raise ValueError("Check scene IDs, headings and lines.")
        ids.add(scene["id"])
        if not 0 <= scene.get("pause",0) <= 5:
            raise ValueError("Pause outside 0–5 seconds.")
        for key in ("audio","image"):
            if scene.get(key):
                source = (home/scene[key]).resolve(strict=True)
                if not source.is_relative_to(home.parent) and not source.is_relative_to(home.parents[2]/"shared"):
                    raise ValueError("Use project or shared assets.")
    print("Validated video",slug,checks,flush=True)
    if action == "validate":
        return
    job = personal.HOME/slug
    source = digest(home/"brief.json")
    if not job.exists():
        personal.create(personal.HOME, slug, spec, home)
        save(job/"project-source.json", {"sha256":source})
    if read_json(job/"project-source.json")["sha256"] != source:
        raise ValueError("Changed project brief. Use a new slug for a new cut.")
    state = personal.preview(job)
    if state["stage"] not in ("awaiting_approval","approved"):
        raise ValueError(f"Supply recordings for {state.get('missing', [])} before rendering.")
    rev = personal.revision(job, state)
    deliver("video",slug,rev,["video.mp4","widescreen.mp4","captions.srt","checks.json","sync-check.json"],
            checks,dict(status="private", revision=state["revision"], brief=source))
