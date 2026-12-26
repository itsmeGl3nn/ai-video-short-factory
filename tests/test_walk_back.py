"""Offline regression tests for episode-specific animation and timing."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import numpy as np
from workflows.core.files import save
from workflows.factory import walk_back as stage, pipeline, gym_ink, media, model
from workflows.factory.walk_score import score


class WalkBackChecks(TestCase):
    def test_episode_hooks_are_scoped(self):
        baseline = (model.validate, gym_ink.describe, gym_ink.encode, media.soundtrack, pipeline.render)
        with stage.profiles():
            with self.assertRaisesRegex(ValueError, 'consecutive scene'):
                model.validate({}, [])
            with self.assertRaisesRegex(ValueError, 'v2 gym cast'):
                model.validate({'choreography':stage.PROFILE}, [])
        self.assertEqual(baseline,(model.validate, gym_ink.describe, gym_ink.encode, media.soundtrack, pipeline.render))

    def test_order_and_props_checked_before_render(self):
        b = dict(cast=stage.VOICES, series='gym-bros-stick',renderer='gym',ink_v2=True,total_duration_s=84)
        shots=[]
        for i,(action,(bg,props,sfx)) in enumerate(stage.BLOCKING.items()):
            cast=[stage.NAMES[x] for x in stage.ROLES[i]]
            shots.append(dict(id=i+1,action=action,background=bg,props=props.split(),sfx=sfx,characters=cast,
                          camera='two-shot',speaker=cast[0],duration_s=4,line='Hello',recording='test',
                          expression='grin',visual='test',on_screen_text='test',beat='test'))
        shots[-1]['outro']=dict(start=1.7,headline='FOLLOW FOR MORE',brand='test')
        stage.validate(b,shots)
        shots[-1]['outro']['start']=3.3
        with self.assertRaisesRegex(ValueError,'closing message'):
            stage.validate(b,shots)
        shots[-1]['outro']['start']=1.7
        shots[10]['props'].remove('scooter')
        with self.assertRaisesRegex(ValueError,'blocking'):
            stage.validate(b,shots)

    def test_bell_and_reels_have_distinct_phrasing(self):
        for target,count in [('master',6),('youtube_shorts',6),('facebook_reels',9)]:
            words=[('x',i*.3) for i in range(count)]
            groups=stage.captions(dict(target=target),dict(action='ring'),words,count*.3)
            self.assertEqual([k for i,j,_,_ in groups for k in range(i,j)],list(range(count)))
            self.assertTrue(all(a<b for _,_,a,b in groups))
        with self.assertRaisesRegex(ValueError,'phrase lengths'):
            stage.captions(dict(target='master'),dict(action='shoes'),[('x',.1)],.8)

    def test_sidecar_uses_full_render_report(self):
        def render(job,b,scenes,output,draft):
            summary=dict(decoded=True,frames=50)
            save(output/'qa.json',dict(**summary,shots=[dict(word_times=[['Both',.28],['ways.',.57]])]))
            return summary
        with TemporaryDirectory() as d, patch.object(pipeline,'render',render),stage.profiles():
            path=Path(d)
            scene=dict(_time=3.5,_groups=[(0,2,.28,1.18)])
            qa=pipeline.render(path,dict(choreography=stage.PROFILE),[scene],path,True)
            self.assertNotIn('shots',qa)
            self.assertEqual((path/'captions.srt').read_text(),'1\n00:00:03,780 --> 00:00:04,680\nBoth ways.\n\n')

    def test_reels_question_stays_whole(self):
        words=list(zip('And the walk back?'.split(),(.29,.42,.529,.87)))
        groups=stage.captions(dict(target='facebook_reels'),dict(action='question'),words,1.423)
        self.assertEqual(groups,[(0,4,.29,1.423)])

    def test_music_effects_and_outro_remain_reproducible(self):
        for i,a in enumerate(stage.BLOCKING):
            s=dict(id=i+1,action=a,_time=4*i,outro=dict(start=3.16))
            voice=np.zeros(24000*5)
            args=(dict(target='master'),s,voice,24000)
            first=score(*args)
            self.assertEqual(first.shape,voice.shape)
            self.assertTrue(np.array_equal(first,score(*args)))
            self.assertLess(np.max(abs(first)),1)
            if a=='wrong':
                self.assertGreater(np.max(abs(first[24000*4:])),.02)

