"""Offline checks of the sports profile, independent of any approved production jobs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from workflows.core.files import read_json, save
from workflows.factory import media, model, pipeline, sports_mystery as sports


class SportsChecks(TestCase):
    def test_starter_and_timing(self):
        self.assertEqual(list(sports.starter({})['cast']), ['Milo'])
        for overrides in [dict(platforms=['facebook_reels']),dict(sport='unknown'),
                          dict(angles=['same','same']),dict(total_duration_s=45)]:
            with self.assertRaises(ValueError):
                sports.starter(overrides)

    def test_review_gates_and_variants(self):
        with TemporaryDirectory() as folder, sports.profile():
            root = Path(folder).resolve()
            spec = sports.starter({})
            model.create(root, 'test-shot', spec)
            job = root/'jobs/test-shot'
            self.assertEqual(sports.check(job)['seconds'], 32)
            with self.assertRaises(FileNotFoundError):
                sports.outline(job)
            pipeline.choose(job,spec['angles'][0],'offline test')
            sports.outline(job)
            with self.assertRaisesRegex(ValueError,'Keep existing'):
                sports.outline(job)
            with self.assertRaisesRegex(ValueError,'Incomplete scene'):
                pipeline.assemble(root,job)
            doc = read_json(job/'scenes.json')
            for s in doc['scenes']:
                s.update(line='A test.',on_screen_text='TEST')
            post = doc['cuts']['youtube_shorts']
            post.update(title='Test',description='Test')
            save(job/'scenes.json',doc)
            b,_,assets,variants,rev=pipeline.assemble(root,job)
            self.assertEqual(set(variants),{'master','youtube_shorts'})
            self.assertTrue(any(a.get('file','').endswith('gym-cast.cjs') for a in assets))
            self.assertFalse(b['publishing'])
            self.assertFalse((job/'previews').exists())
            post['changes']={'1':{'pose':'jump'}}
            save(job/'scenes.json',doc)
            with self.assertRaisesRegex(ValueError,'blocking'):
                pipeline.assemble(root,job)
            save(job/'brief.json',dict(read_json(job/'brief.json'), topic='Changed'))
            with self.assertRaisesRegex(ValueError,'changed direction'):
                pipeline.assemble(root,job)

    def test_scope_and_subtitles(self):
        old=(media.frame, media.soundtrack, pipeline.render, pipeline.direction, pipeline.assemble)
        with sports.profile():
            self.assertNotEqual(media.frame,old[0])
            self.assertEqual(sports.cues({'phrases':['Look!', 'The ball.']},
                [('Look!',.2),('The',.7),('ball.',1)],1.8),
                [(.2,.7,'Look!'),(.7,1.8,'The ball.')])
        self.assertEqual(old,(media.frame,media.soundtrack,pipeline.render,pipeline.direction,pipeline.assemble))

