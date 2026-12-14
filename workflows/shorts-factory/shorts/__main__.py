"""Private production for sports and US lifestyle Shorts."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from workflows.core.files import read_json
from . import delivery, insights, production as p
from .sound import quote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd",required=True)
    eligibility = commands.add_parser("eligibility",help="Check Studio Earn progress toward YPP ads and Premium.")
    eligibility.add_argument("--record",nargs=4,metavar=("DATE","SUBS","HOURS_365D","SHORTS_90D"),
                             help="Save a dated Studio Earn snapshot with qualified counts only.")
    rpm = commands.add_parser("niche-rpm",help="Show the saved Shorts RPM research.")
    rpm.add_argument("--faceless",action="store_true",help="Compare faceless formats without music rights income.")
    for name in ("doctor","ideas","draft","validate-brief","status","voice-quote","voice-confirm",
                 "plan","publish","analytics","learn"):
        cmd = commands.add_parser(name)
        if name not in ("doctor","ideas","learn"):
            cmd.add_argument("id")
        if name in ("ideas","draft","learn"):
            cmd.add_argument("--niche",choices=("sports","lifestyle"),default="sports")
        if name=="ideas":
            cmd.add_argument("--config",type=Path)
        if name=="draft":
            cmd.add_argument("--talking-explainer",action="store_true")
            choice = cmd.add_mutually_exclusive_group(required=True)
            choice.add_argument("--rank",type=int,choices=range(1,6))
            choice.add_argument("--pitch",help="Send a custom premise to the signed-in Codex CLI. May use account quota.")
            cmd.add_argument("--topic",help="Lifestyle topic for a custom --pitch.")
            cmd.add_argument("--sport",choices=sorted(p.ACTIONS))
            cmd.add_argument("--format",choices=["skit","what-if"])
        if name=="ideas":
            cmd.add_argument("--region",default="US")
            cmd.add_argument("--online",action="store_true")
            cmd.add_argument("--trends",type=Path)
            cmd.add_argument("--format")
        if name=="voice-confirm":
            cmd.add_argument("script")
            cmd.add_argument("settings")
            cmd.add_argument("usd",type=float)
        if name=="plan":
            cmd.add_argument("channel")
            cmd.add_argument("when")
        if name=="analytics":
            cmd.add_argument("--monetary",action="store_true")
    a = parser.parse_args()
    if a.cmd=="eligibility":
        from .eligibility import tracker
        return tracker(p.HOME,a.record)
    if a.cmd=="niche-rpm":
        report = read_json(p.CONFIG.parent/"niche-rpm.json")
        faceless = report.pop("faceless")
        if a.faceless:
            return {**faceless, "snapshot_date":report["snapshot_date"], "sources":report["sources"]}
        return report
    if a.cmd=="doctor":
        p.environment()
        paths = dict(node=shutil.which("node"),ffmpeg=shutil.which(os.environ["FFMPEG"]),
                     ffprobe=shutil.which(os.environ["FFPROBE"]),browser=os.environ["HYPERFRAMES_BROWSER_PATH"],
                     remotion=p.ROOT/"node_modules/remotion/package.json",
                     renderer=p.ROOT/"node_modules/@remotion/renderer/package.json",
                     three=p.ROOT/"node_modules/three/package.json")
        missing = [k for k,v in paths.items() if not v or not Path(v).exists()]
        if missing:
            raise ValueError("Missing local requirements: "+", ".join(missing))
        return dict(local_tools="found",config=str(p.CONFIG),home=str(p.HOME),voice=read_json(p.CONFIG)["voice"],
                    channel_configured=bool(os.getenv("SHORTS_YOUTUBE_CHANNEL_ID")),network="not tested")
    if a.cmd=="ideas":
        config = read_json(a.config or (p.LIFESTYLE if a.niche=="lifestyle" else p.CONFIG))
        if (config["niche"]=="lifestyle") != (a.niche=="lifestyle"):
            raise ValueError("Choose a config matching --niche.")
        return insights.ideas(p.HOME,config,a.region,a.online,a.trends,a.format)
    if a.cmd=="learn":
        return insights.learn(p.HOME,a.niche)
    if a.cmd=="validate-brief":
        from .orchestrator import main as orchestrate
        orchestrate("validate", a.id)
        return {"validated":a.id}
    if a.cmd=="draft":
        from .writer import draft
        from workflows.core.projects import local
        from workflows.core.files import save
        folder = local(p.ROOT/"assets/projects/shorts",a.id)
        if folder.exists():
            raise ValueError("Choose a new project slug.")
        if a.niche=="lifestyle":
            if a.sport or a.talking_explainer or a.format=="what-if":
                raise ValueError("Lifestyle supports faceless skits only.")
            config = read_json(p.LIFESTYLE)
            if a.rank:
                if a.topic:
                    raise ValueError("Ranked ideas already specify a topic.")
                pitches = p.HOME/"analytics/lifestyle/ideas.json"
                ideas = read_json(pitches) if pitches.exists() else insights.ideas(p.HOME,config)
                idea = ideas[a.rank-1]
            else:
                if a.topic not in config["topics"] or not a.pitch.strip():
                    raise ValueError("Use a premise and --topic from "+", ".join(config["topics"]))
                idea = dict(niche="lifestyle",topic=a.topic,pitch=a.pitch,region="US",format="skit")
        else:
            if a.topic:
                raise ValueError("--topic requires --niche lifestyle.")
            config = read_json(p.CONFIG)
            idea = read_json(p.HOME/"analytics/ideas.json")[a.rank-1] if a.rank else dict(
                pitch=a.pitch,sport=a.sport or "basketball",format=a.format or "what-if")
        script = draft(p.HOME,config,idea,talking=a.talking_explainer,custom=a.pitch is not None)
        folder.mkdir(parents=True)
        save(folder/"brief.json",script)
        save(folder/"research.json",idea)
        return script
    job = p.job_path(p.HOME,a.id)
    if a.cmd=="status":
        return read_json(job/"state.json")
    if a.cmd=="voice-quote":
        return quote(job)
    if a.cmd=="voice-confirm":
        from .orchestrator import main as orchestrate
        orchestrate("render",a.id[9:],confirmation=(a.script,a.settings,a.usd),expected=a.id)
        return read_json(job/"state.json")
    if a.cmd=="plan":
        return delivery.plan(job,a.channel,a.when)
    channel = os.getenv("SHORTS_YOUTUBE_CHANNEL_ID")
    if a.cmd=="publish":
        return delivery.publish(job,channel,delivery.SportsYouTube())
    if a.cmd=="analytics":
        return insights.collect(job,delivery.SportsYouTube(),channel,a.monetary)


if __name__=="__main__":
    try:
        result = main()
        if isinstance(result,dict) and "attempts" in result:
            result.pop("artifacts",None)
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,KeyError,RuntimeError,TypeError,subprocess.SubprocessError) as exc:
        print(f"Shorts stopped. {exc}",file=sys.stderr)
        sys.exit(1)
