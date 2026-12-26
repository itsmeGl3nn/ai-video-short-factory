"""Offline checks for the original 2D pilot rig and its approval boundaries."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workflows.factory import gym_ink
from workflows.factory.model import assemble, create
from workflows.factory.pipeline import choose
from workflows.core.files import read_json, save

class GymInkTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        series = self.root / 'series/gym-bros-stick'
        series.mkdir(parents=True)
        save(series/'bible.json', dict(id=series.name, visual_renderer='gym-ink-v2',
            characters={name: dict(color='#452125') for name in ('Rex','Bella','Milo')}))
        self.job = self.root / 'jobs/art-test'
        create(self.root, self.job.name, dict(series=series.name, renderer='gym',
               topic='An alarm', objective='Test', angles=['Run','Stay'], research='fixture'))
        choose(self.job,'Run','fixture')
        save(self.job/'scenes.json',dict(scenes=[dict(id=1, duration_s=2, action='alarm',
             beat='hook', camera='wide', speaker='Rex', characters=['Rex'], props=['treadmill'],
             background='cardio', line='Help!', visual='Run', on_screen_text='Run')],
             cuts=dict(youtube_shorts=dict(title='Run', description='Help'))))
        self.art = self.root / gym_ink.ART
        self.art.mkdir(parents=True)
        for asset in ('lineup_v2.png','sunlit-gym_v2.png'):
            (self.art / asset).write_bytes(b'fixture')

    def test_art_provenance_and_revisions(self):
        b,_,assets,variants,revision = assemble(self.root, self.job)
        self.assertTrue(b['ink_v2'])
        character = next(a for a in assets if a['type']=='char')
        self.assertEqual((2, 'needs_review'),(character['version'],character['status']))
        self.assertIn('gym-cast.cjs',variants['master'][0]['_assets']['cast_v2']['sources'])
        (self.art/'sunlit-gym_v2.png').write_bytes(b'new plate')
        updated = assemble(self.root,self.job)
        self.assertNotEqual(revision,updated[-1])
        self.assertNotEqual(variants['master'][0]['_assets'],updated[3]['master'][0]['_assets'])

    def test_missing_art_blocks_preview(self):
        with TemporaryDirectory() as td:
            root=Path(td).resolve()
            with self.assertRaisesRegex(ValueError,'Missing local art reference'):
                gym_ink.describe(root,{'ink_v2':True},{},[])

    def test_legacy_rigs_still_select_legacy_draw(self):
        path=self.root/'series/gym-bros-stick/bible.json'
        data=read_json(path)
        data.pop('visual_renderer')
        save(path,data)
        b,_,assets,variants,_=assemble(self.root,self.job)
        self.assertFalse(b.get('ink_v2'))
        self.assertNotIn('cast_v2',variants['master'][0]['_assets'])

    def test_per_frame_dialogue(self):
        block=np.zeros(24000)
        block[11000:16000]=.2
        mouth=gym_ink.speech_curve(block,20,20,24000)
        self.assertEqual(len(mouth),20)
        self.assertEqual(mouth[:8],[0]*8)
        self.assertGreater(mouth[10],.9)
        self.assertEqual(mouth[-1],0)
