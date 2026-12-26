import importlib
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

from workflows.core.catalog import validate_styles
from workflows.core.files import ROOT, read_json
from workflows.core.projects import local

LINES = ROOT / "workflows"
sys.path.insert(0, str(LINES/"shorts-factory"))
from shorts import agents, production, delivery


class Boundaries(unittest.TestCase):
    def test_no_reverse_dependencies(self):
        rules = {
            "core": r"video-factory|shorts-factory|assets/projects/(?:video|shorts)|from (?:shorts|explainer)|import (?:shorts|explainer)",
            "shorts-factory": r"video-factory|assets/projects/video|Final Output/video|g[-_ ]?edge|from explainer|import explainer",
            "video-factory": r"shorts-factory|assets/projects/shorts|Final Output/shorts|from shorts|import shorts|publish-youtube|facebook\.",
        }
        for folder, pattern in rules.items():
            for path in (LINES/folder).rglob("*"):
                if path.suffix in {".py",".jsx",".js",".mjs",".ps1",".json",".md"}:
                    self.assertIsNone(re.search(pattern,path.read_text(encoding="utf8"),re.I),str(path))

    def test_agents_resolve(self):
        for role in agents.roles().values():
            module, method = role["handler"].split(".")
            self.assertTrue(callable(getattr(importlib.import_module("shorts."+module),method)))
        self.assertEqual(len(agents.roles()),9)

    def test_catalog(self):
        catalog = read_json(LINES/"core/animation-styles.json")
        self.assertEqual([s["id"] for s in catalog],list(range(1,40)))
        table = (LINES/"core/animation-styles.md").read_text(encoding="utf8")
        for s in catalog:
            self.assertIn(f'| {s["id"]} | {s["name"]} |',table)
            self.assertIn(s["check"],table)
        for ids in ([],[1],[4,4],[3.0],[True],["4"],[40]):
            with self.assertRaises(ValueError):
                validate_styles({"styleIds":ids})

    def test_invalid_briefs_do_not_start_visual_work(self):
        with TemporaryDirectory() as tmp:
            for field,value in [("styleIds",[30]),("styleIds",[38]),("styleIds",[39]),("asset","../private.mp4")]:
                spec = read_json(production.CONFIG.parent/"briefs/shorts-hoop.json")
                spec[field] = value
                with self.assertRaises(ValueError):
                    production.create(Path(tmp),"20261213-sample",spec,read_json(production.CONFIG))
                self.assertFalse((Path(tmp)/"runs").exists())

    def test_delivery_refuses_non_run(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)/"video"/"20261213-sample"
            folder.mkdir(parents=True)
            with self.assertRaises(ValueError):
                delivery.checked(folder)

    def test_invalid_slug_or_run(self):
        for slug in ("../escape","a/b","x:y","CON","NUL",""):
            with self.assertRaises(ValueError):
                local(ROOT,slug)
        for name in ("20260230-bad","preview","20261213-../x"):
            with self.assertRaises(ValueError):
                production.job_path(ROOT,name)

