"""shorts-orchestrator. Stop at human review, never dispatch delivery implicitly."""
from datetime import datetime
from workflows.core.projects import project, deliver
from workflows.core.catalog import validate_styles
from workflows.core.files import read_json, digest, save
from . import production as p
from .delivery import PHT
from .agents import roles
from . import football_speed


def main(action, slug, confirmation=None, expected=None, *, talking=False, stickman=False):
    contracts = roles()
    template = "stickman.json" if stickman else "talking-explainer.json" if talking else "shorts-hoop.json"
    home = project("shorts", slug, action, p.CONFIG.parent/"briefs"/template)
    if not home:
        return
    spec = read_json(home/"brief.json")
    settings = {"free-checking":p.CHECKING,"lifestyle":p.LIFESTYLE,"stickman":p.STICKMAN,
                "football-speed":football_speed.CONFIG,
                "prime-debate":p.CONFIG.with_name("prime-debate.json")}.get(spec.get("niche"),p.CONFIG)
    config = read_json(settings)
    checks = validate_styles(spec, config["acceptedStyleIds"])
    p.validate(spec, config)
    print("Validated short",slug,checks,flush=True)
    if action == "validate":
        return
    pointer = home/"run.json"
    identity = dict(brief=digest(home/"brief.json"),config=digest(settings))
    if pointer.exists():
        previous = read_json(pointer)
        name = previous["run"]
        if name[9:] != slug or previous != dict(run=name,**identity):
            raise ValueError("Changed brief or settings. Use a new slug.")
    else:
        name = datetime.now(PHT).strftime("%Y%m%d-")+slug
        if expected: raise ValueError("Missing quoted run.")
        research = read_json(home/"research.json") if (home/"research.json").is_file() else None
        p.create(p.HOME,name,spec,config,research)
        save(p.job_path(p.HOME,name)/"agent-contracts.json",contracts)
        save(pointer,dict(run=name,**identity))
    if expected and name != expected: raise ValueError("Quoted run changed.")
    job = p.job_path(p.HOME,name)
    if read_json(job/"02_script.json") != spec or read_json(job/"config.json") != config:
        raise ValueError("Run differs from the validated brief.")
    state = p.preview(job,confirmation=confirmation)
    if state["status"] != "needs_human":
        raise ValueError(f"Inspect run {name} at {state['status']}")
    p.verify_outputs(job)
    for role in contracts.values():
        if role["order"] in range(2,8) and not (job/role["output"]).is_file():
            raise ValueError(f"Missing evidence for {role['id']}.")
    qa = read_json(job/"06_qa_report.json")
    if qa["technical"] != "pass" or qa["sha256"] != digest(job/"out/final.mp4"):
        raise ValueError("Technical checks failed.")
    files = ["final.mp4","captions.srt","thumbnail.jpg"]
    # A completed older run must retain its original delivery manifest.
    outputs = read_json(job/"outputs.json")
    files.extend(f for f in ("publishing.md","post.json") if "out/"+f in outputs)
    if settings == football_speed.CONFIG:
        files.append("script.md")
    if settings == p.CHECKING:
        from .checking.pipeline import EXTRAS
        files.extend(EXTRAS)
    deliver("shorts",slug,job/"out",files,checks,
            dict(run=name,status="needs_human",qa=qa["tests"],**identity))
