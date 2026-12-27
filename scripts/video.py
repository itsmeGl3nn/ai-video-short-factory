"""Unified AI Video Factory CLI. Legacy factory commands remain available."""
import argparse,json,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
if __name__ == '__main__' and sys.argv[1:] == ['health']:
    from workflows.core.runtime_paths import health
    report=health()
    print(json.dumps(report,indent=2))
    sys.exit(0 if report['ok'] else 1)
from workflows.factory.media import ROOT,key
from workflows.factory.model import inside,create,slug,require,inventory
from workflows.factory import pipeline as flow,release,sports_mystery,ballpark
from workflows.core.files import save,read_json,lock
from workflows.factory.walk_back import profiles

def job_status(job):
    if (job/'hand-cut.json').is_file():
        return read_json(job/'hand-cut.json')
    return flow.status(ROOT,job)

@profiles()
@sports_mystery.profile()
@ballpark.profile()
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    actions='list new status choose validate-brief outline assets preview approve render resume derive remember plan publish metrics cut-prepare cut-preview'
    actions+=' confirm-rules moments select-moment'
    actions+=' link-intake clip-check clip-log'
    actions+=' look-setup look-check look-preview'
    cli.add_argument('--look',choices=['captions-cut','words-behind-person','live-edit-five-cursors'])
    cli.add_argument('action',choices=actions.split())
    cli.add_argument('--rules-hash')
    cli.add_argument('--source')
    cli.add_argument('--lead-frames', type=int, default=4)
    cli.add_argument('--moment', type=int)
    cli.add_argument('--cut')
    cli.add_argument('--crop',choices=['left','center','right'])
    cli.add_argument('--template',choices=['sports-mystery'],help='Start a YouTube sports curiosity brief')
    cli.add_argument('job',nargs='?')
    cli.add_argument('--input',type=Path)
    cli.add_argument('--target',choices=['youtube_shorts','facebook_reels','master','youtube_long'])
    cli.add_argument('--angle')
    cli.add_argument('--reviewer')
    cli.add_argument('--explicit-release',metavar='APPROVED_PLAN_SHA256')
    a=cli.parse_args()
    require(not a.template or a.action=='new','Use --template with new')
    if a.action=='list':
        return {j.name:job_status(j) for j in (ROOT/'jobs').glob('*')
                if (j/'state.json').is_file() or (j/'hand-cut.json').is_file()}
    name=slug(a.job)
    if a.action in ('look-setup','look-check','look-preview'):
        from workflows.factory import looks
        require(not (a.target or a.explicit_release), 'Named looks are private only')
        if a.action=='look-preview':
            return looks.preview(ROOT,name,a.look)
        require(a.input, 'Supply --input with face anchors or independent evaluation labels')
        data=read_json(a.input)
        if a.action=='look-setup':
            return looks.setup(ROOT,name,data)
        return looks.inspect_looks(ROOT,name,data)
    if a.action in ('link-intake','clip-check','clip-log'):
        from workflows.factory import campaign, clipping
        require(not a.explicit_release, 'Campaign checks are private only')
        if a.action=='link-intake':
            return clipping.intake(campaign.directory(ROOT,name),a.source)
        request=read_json(a.input) if a.input else {}
        return clipping.check(ROOT,name,a.cut,a.target,request,log=a.action=='clip-log')
    if a.action in ('confirm-rules','moments','select-moment'):
        from workflows.factory import campaign, moments
        require(not (a.target or a.explicit_release), 'Local analysis and private review only')
        if a.action=='confirm-rules':
            return campaign.confirm(campaign.directory(ROOT,name),a.rules_hash)
        if a.action=='moments':
            return moments.plan(ROOT,name,a.source,a.lead_frames)
        require(a.cut and a.crop, 'Choose a new cut ID and crop')
        return moments.select(ROOT,name,a.moment,a.cut,a.crop)
    if a.action in ('cut-prepare','cut-preview'):
        from workflows.factory import hand_cut
        require(not (a.target or a.angle or a.reviewer or a.explicit_release),
                'Hand cuts are private previews only')
        if a.action=='cut-prepare':
            require(a.input is not None, 'Provide a local edit JSON with --input')
            return hand_cut.prepare(ROOT,name,read_json(a.input))
        require(a.input is None, 'Edit captions.json before cut-preview')
        return hand_cut.preview(ROOT,name)
    data=read_json(a.input) if a.input else {}
    if a.action=='new':
        if a.template:data=sports_mystery.starter(data)
        return create(ROOT,name,data)
    job=inside(ROOT,'jobs',name)
    require(job.is_dir(),'Job does not exist')
    if a.action=='status':return job_status(job)
    require(not (job/'hand-cut.json').exists(), 'Use cut-preview for a private hand cut')
    with lock(job):
        if a.action=='validate-brief':
            if read_json(job/'brief.json').get('choreography')==ballpark.PROFILE:
                return ballpark.check(job)
            return sports_mystery.check(job)
        if a.action=='outline':return sports_mystery.outline(job)
        if a.action=='choose':return flow.choose(job,a.angle,a.reviewer or '')
        if a.action=='assets':
            assets=flow.assemble(ROOT,job)[2]
            inventory(job,assets)
            return assets
        if a.action=='preview':return flow.preview(ROOT,job)
        if a.action=='approve':
            flow.approved(ROOT,job,data)
            return flow.status(ROOT,job)
        if a.action=='render':return flow.produce(ROOT,job,a.target)
        if a.action=='resume':
            state=flow.status(ROOT,job)
            if state['stage']=='production':return flow.produce(ROOT,job,a.target)
            if state['stage'] in ('storyboard','rebuild_preview') and (job/'scenes.json').is_file():return flow.preview(ROOT,job)
            return state
        if a.action=='derive':return flow.derive(ROOT,job,data)
        if a.action=='remember':return flow.remember(ROOT,job)
        if a.action=='plan':return release.plan(ROOT,job,a.target,data)
        if a.action=='publish':return release.publish(ROOT,job,a.target,a.explicit_release)
        if a.action=='metrics':
            require(data['source'] and data['observed_at'] and data['platform'] in read_json(job/'brief.json')['platforms'],'Provide the analytics source, time and platform')
            path=inside(ROOT,'analytics','factory',name)
            path.mkdir(parents=True,exist_ok=True)
            save(path/(key(data)+'.json'),data)
            return dict(snapshots=len(list(path.glob('*.json'))))
if __name__=='__main__':
    try: print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError,KeyError,ValueError,RuntimeError,TypeError) as exc:sys.exit(f'Factory stopped: {exc}')
