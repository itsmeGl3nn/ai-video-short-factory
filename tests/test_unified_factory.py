from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from workflows.core.files import save,read_json,digest
from workflows.factory import pipeline as flow, release
from workflows.factory.model import assemble,create,lookup

def fake_render(job,b,scenes,out,draft):
    out.mkdir()
    film=out/'video.mp4'
    film.write_bytes(str((scenes,draft,b['target'])).encode())
    save(out/'qa.json',dict(sha256=digest(film),draft=draft))

class Factory(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=root=Path(tmp.name).resolve()
        self.job=job=root/'jobs/lesson'
        create(root,'lesson',dict(topic='Fruit',objective='Explain fruit',format='long_educational',
              angles=['Fruit','Apple'],research='local',publishing=True,cast={'Sam':dict(pitch=1)}))
        flow.choose(job,'Apple','fixture')
        scene=dict(id=1,duration_s=3,beat='hook',action='talk',line='Apple tree',speaker='Sam',characters=['Sam'],
                   background='field',props=[],camera='wide',on_screen_text='Fruit',visual='Sam speaks')
        save(job/'scenes.json',dict(scenes=[scene],cuts=dict(youtube_long=dict(title='Fruit',description='A lesson'))))
        fake=patch.object(flow,'render',fake_render)
        self.addCleanup(fake.stop)
        fake.start()
    def approve(self):
        state=flow.preview(self.root,self.job)
        a=dict(state,reviewer='fixture',approved=True,script=True,voices=True,timing=True,assets=True,
               characters=True,platform_cuts=True,use_local_voices=True)
        flow.approved(self.root,self.job,a)
        return state
    def test_directions_and_gates(self):
        with self.assertRaises(OSError):flow.produce(self.root,self.job)
        state=self.approve()
        flow.produce(self.root,self.job)
        self.assertEqual(flow.status(self.root,self.job)['stage'],'approval_3')
        f=self.job/'scenes.json'
        d=read_json(f)
        d['scenes'][0]['line']='Pear'
        save(f,d)
        self.assertEqual(flow.status(self.root,self.job)['stage'],'rebuild_preview')
        with self.assertRaises(OSError):flow.produce(self.root,self.job)
        self.assertNotEqual(state['revision'],flow.preview(self.root,self.job)['revision'])
    def test_tamper_preview(self):
        s=self.approve()
        (self.job/'previews'/s['revision']/'master/video.mp4').write_bytes(b'different')
        with self.assertRaises(ValueError):flow.produce(self.root,self.job)
    def test_child_jobs_start_fresh(self):
        children=flow.derive(self.root,self.job,[dict(topic='Fruit',id='fruit-'+x,hook=x,payoff='end') for x in 'abc'])
        self.assertEqual(len(children),3)
        for child in children:
            self.assertEqual(flow.status(self.root,self.job.parent/child)['stage'],'research_and_angles')
    def test_mismatched_cast_stops(self):
        f=self.job/'scenes.json'
        d=read_json(f)
        d['scenes'][0]['speaker']='Bob'
        save(f,d)
        with self.assertRaises(ValueError):assemble(self.root,self.job)
    def test_path(self):
        with self.assertRaises(ValueError):create(self.root,'../escape',{})
    def test_assets(self):
        for v in (1,10,2):(self.root/f'art-red_v{v}.png').touch()
        self.assertEqual(lookup([self.root],'art-red')[0],10)
    def test_disabled(self):
        b=read_json(self.job/'brief.json')
        save(self.job/'brief.json',dict(b,publishing=False))
        flow.choose(self.job,'Apple','fixture')
        self.approve()
        with self.assertRaises(ValueError):release.plan(self.root,self.job,'youtube_long',{})
    def test_publish_guard(self):
        self.approve()
        flow.produce(self.root,self.job)
        info=dict(when='2099-05-03T18:00:00+00:00',destination='UC'+'a'*22,synthetic=False,made_for_kids=False)
        plan=release.plan(self.root,self.job,'youtube_long',info)
        path=Path(plan['plan'])
        with patch.object(release,'upload',return_value=dict(stage='submitted',id='mock')) as upload:
            def publish():return release.publish(self.root,self.job,'youtube_long',plan['plan_sha256'])
            with self.assertRaises(OSError):publish()
            a=dict(info,plan_sha256=plan['plan_sha256'],video_sha256=read_json(path)['video'],approved=True,reviewer='test',
                   rights=True,qa=True,disclosures=True,target='youtube_long')
            save(path.parent/'approval.json',dict(a,destination='xxx'))
            with self.assertRaises(ValueError):publish()
            upload.assert_not_called()
            save(path.parent/'approval.json',a)
            self.assertEqual(publish()['stage'],'submitted')
            with self.assertRaises(FileExistsError):publish()
            self.assertEqual(upload.call_count,1)
    def test_meta_transport(self):
        path=self.root/'fake.mp4'
        path.write_bytes(b'fake')
        plan=dict(post=dict(title='Demo',description='Demo'),destination='2222',target='facebook_reels')
        with patch.dict('os.environ',FACTORY_META_VERSION='v1.0',FACTORY_PAGE_TOKEN='fixture'),patch.object(release,'send',
             side_effect=[({},dict(id='2222')),({},dict(video_id='fake',upload_url='https://rupload.facebook.com/test')),
                          ({},dict(success=True)),({},dict(success=True))]) as send:
            self.assertEqual(release.upload(plan,path,self.root/'record.json')['id'],'fake')
            self.assertEqual(send.call_count,4)

