"""Dispatch only. Neither line loads the other."""
import argparse
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
parser = argparse.ArgumentParser()
parser.add_argument("action",choices=["new","validate","render"])
parser.add_argument("line",choices=["video","short","shorts"])
parser.add_argument("slug")
parser.add_argument("--talking-explainer", action="store_true",
                    help="Create a Short with the house presenter. Directed videos already use this engine.")
args = parser.parse_args()
if args.talking_explainer and (args.line == "video" or args.action != "new"):
    parser.error("Use --talking-explainer with new short.")
if args.line == "video":
    sys.path.insert(0,str(root/"workflows/video-factory"))
    from explainer.entry import main
else:
    sys.path.insert(0,str(root/"workflows/shorts-factory"))
    from shorts.orchestrator import main
try:
    if args.talking_explainer:
        main(args.action,args.slug,talking=True)
    else:
        main(args.action,args.slug)
except (ValueError, KeyError, OSError, RuntimeError) as error:
    sys.exit(f"Factory stopped: {error}")
