"""Keep the offline tests independent of the owner's private video setup."""
from unittest.mock import patch


def isolate_explainer(case, factory, root):
    adapter = root / "workflows/video-factory/explainer/narrate.mjs"
    adapter.parent.mkdir(parents=True)
    adapter.write_text('throw new Error("Test adapter must never run");', encoding="utf8")
    pin = root / "render-lock.json"
    pin.write_text('{"version":"fixture"}', encoding="utf8")
    case.enterContext(patch.object(factory, "ROOT", root))
    case.enterContext(patch.object(factory, "PIN", pin))
    case.enterContext(patch.object(factory, "recordings", return_value={}))
