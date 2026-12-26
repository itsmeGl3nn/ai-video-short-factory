"""Local-first factory. Every approval refers to one immutable revision."""
import shutil
from pathlib import Path
from workflows.core.files import save,read_json,digest
from .model import direction,require,assemble,inside,inventory,create,slug
from .media import key,render

def choose(job,angle,reviewer):
    b,sig=direction(job)
    require(angle in b['angles'] and reviewer.strip(),'Record the actual approved choice')
    row=dict(brief=sig,angle=angle,reviewer=reviewer)
    folder=job/'history'
    folder.mkdir(exist_ok=True)
    save(folder/(key(row)+'.json'),row)
    save(job/'direction.json',row)
    save(job/'state.json',dict(stage='storyboard',direction=angle))
    return row

def files(folder):
    return {p.name:digest(p) for p in folder.iterdir() if p.is_file() and p.name!='manifest.json'}

def verify(folder,revision):
    m=read_json(folder/'manifest.json')
    require(m['revision']==revision and files(folder)==m['files'],'Changed review package')
    require(m['files']['video.mp4']==read_json(folder/'qa.json')['sha256'],'Changed video')
    return digest(folder/'manifest.json')

def build(job,b,doc,variant,target,folder,rev,draft):
    if folder.exists():return verify(folder,rev)
    import tempfile
    folder.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        stage=Path(tmp)/'package'
        render(job,dict(b,target=target),variant,stage,draft)
        save(stage/'post.json',doc['cuts'].get(target,dict(title=b['topic'])))
        save(stage/'manifest.json',dict(revision=rev,draft=draft,target=target,files=files(stage)))
        stage.rename(folder)
    return verify(folder,rev)

def review(job,rev,variants):
    folder=job/'previews'/rev
    return key({t:verify(folder/t,rev) for t in variants})

def preview(root,job):
    b,doc,assets,variants,rev=assemble(root,job)
    inventory(job,assets)
    folder=job/'previews'/rev
    for t,scenes in variants.items():
        build(job,b,doc,scenes,t,folder/t,rev,True)
    for f in ('brief.json','direction.json','scenes.json','assets.json'):
        if not (folder/f).exists():shutil.copyfile(job/f,folder/f)
    state=dict(stage='approval_2',revision=rev,review=review(job,rev,variants),cost_usd=0,targets=list(variants))
    save(job/'state.json',state)
    return state

def approved(root,job,signoff=None):
    b,doc,assets,variants,rev=assemble(root,job)
    receipt=review(job,rev,variants)
    path=job/'previews'/rev/'production-approval.json'
    a=signoff if signoff is not None else read_json(path)
    require(a['revision']==rev and a['review']==receipt and a['approved'] is True and a['reviewer'].strip() and
            all(a[k] is True for k in ['script','timing','characters','assets','voices','platform_cuts']),'Production approval mismatch')
    if any('_recording' not in s for scenes in variants.values() for s in scenes):
        require(a.get('use_local_voices') is True,'Provide timed takes or explicitly approve local voices')
    require(b['quality']=='standard','Select Standard or provide a supported final-quality renderer')
    if signoff is not None:
        require(not path.exists() or read_json(path)==a,'Keep the original approval record')
        save(path,a)
        save(job/'state.json',dict(stage='production',revision=rev))
    return b,doc,variants,rev

def deliverable(root,job,rev,target):
    return inside(root,'Final Output','factory',job.name,rev,target)

def produce(root,job,target=None):
    b,doc,variants,rev=approved(root,job)
    require(target is None or target in variants,'No such cut')
    result={}
    for t,scenes in variants.items():
        if target and t!=target:continue
        out=deliverable(root,job,rev,t)
        result[t]=build(job,b,doc,scenes,t,out,rev,False)
    save(job/'state.json',dict(stage='approval_3',revision=rev,rendered=[t for t in variants if (deliverable(root,job,rev,t)/'manifest.json').exists()]))
    return result

def status(root,job):
    state=read_json(job/'state.json')
    if state['stage'] not in ('research_and_angles','storyboard'):
        try:
            b,doc,assets,variants,rev=assemble(root,job)
            if rev!=state['revision']:return dict(stage='rebuild_preview',previous=state)
            review(job,rev,variants)
            if state['stage'] in ('production','approval_3'):approved(root,job)
            for t in state.get('rendered',[]):verify(deliverable(root,job,rev,t),rev)
        except (KeyError,OSError,ValueError) as exc:
            return dict(stage='needs_review',reason=str(exc))
    return state

def derive(root,job,proposals):
    b=read_json(job/'brief.json')
    require(b['content_type']=='educational' and 3<=len(proposals)<=5,'Expected 3–5 ideas from an educational job')
    require(len({slug(x['id']) for x in proposals})==len(proposals),'Duplicate child ID')
    for x in proposals:
        require(x['hook'] and x['payoff'] and x['topic'] and not (root/'jobs'/x['id']).exists(),'Each child needs a fresh ID, topic, hook and payoff')
    return [create(root,x['id'],dict(topic=x['topic'],objective=b['objective'],parent=job.name,
          references=b.get('references',[]),hook=x['hook'],payoff=x['payoff'],platforms=['youtube_shorts','facebook_reels'])) for x in proposals]

def remember(root,job):
    b,doc,variants,rev=approved(root,job)
    verify(deliverable(root,job,rev,'master'),rev)
    folder=inside(root,'series',slug(b['series']),'episodes')
    folder.mkdir(exist_ok=True)
    path=folder/(job.name+'-'+rev+'.json')
    row=dict(episode=b['episode'],job=job.name,revision=rev,continuity=doc['continuity'])
    if not path.exists():save(path,row)
    return row
