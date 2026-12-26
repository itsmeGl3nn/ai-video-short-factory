"""Shared intake, validation and reusable asset resolution."""
from pathlib import Path
import re
from .media import ROOT, key
from workflows.core.files import digest, save, read_json

PROFILES={'youtube_shorts':('9:16',20,45),'facebook_reels':('9:16',20,60),'youtube_long':('16:9',0,None)}
ACTIONS={'alarm','pass','rule','flex','lift','warn','button','fast','break','help','pull','admit','stamp','tag'}
def require(ok,why):
    if not ok:raise ValueError(why)

def slug(s):
    require(isinstance(s,str) and re.fullmatch('[a-z0-9][a-z0-9-]{0,69}',s) and not Path(s).is_reserved(),'Unsafe name')
    return s

def inside(root,*parts):
    p=root.joinpath(*parts)
    require(p.resolve()==p and p.is_relative_to(root),'Path outside project or redirected')
    return p

def create(root,name,spec):
    job=inside(root,'jobs',slug(name))
    require(not job.exists(),'Use another job name')
    b={k.lower():v for k,v in spec.items()}
    b['id']=name
    require(b.get('topic') and b.get('objective'),'Topic and objective required')
    fmt=b.pop('format','auto')
    require(fmt in (*PROFILES,'auto','stickman_series','long_educational'),'Unknown format')
    if fmt=='stickman_series':
        b.setdefault('content_type','animated_series')
        b.setdefault('style','stickman')
    if fmt=='long_educational':b.setdefault('content_type','educational')
    b.setdefault('content_type','short_story')
    b.setdefault('style',b.pop('animation_style','expressive stickman'))
    b.setdefault('renderer','stage')
    b.setdefault('budget_usd',0)
    b.setdefault('publishing',False)
    b.setdefault('quality','standard')
    b.setdefault('references',[])
    if b.get('platforms') in (None,'auto',[]):
        long=b['content_type']=='educational' or fmt=='long_educational'
        b['platforms']=[fmt if fmt in PROFILES else 'youtube_long' if long else 'youtube_shorts']
        b['selection']='Provisional destination. Confirm with the angle.'
    require(isinstance(b['platforms'],list) and all(t in PROFILES for t in b['platforms']),'Unknown platform')
    job.mkdir(parents=True)
    save(job/'brief.json',b)
    save(job/'state.json',dict(stage='research_and_angles',cost_usd=0))
    return name

def direction(job):
    b=read_json(job/'brief.json')
    require('ink_v2' not in b,'Choose the renderer in the Series Bible')
    require(b['id']==job.name and b['topic'] and b['objective'],'Brief does not match job')
    require(len(b['angles']) in (2,3) and b.get('research'),'Research and two or three angles required')
    require(b['platforms'] and all(t in PROFILES for t in b['platforms']),'Unknown platform')
    require(b['quality'] in ('draft','standard','cinematic'),'Unknown quality')
    require(type(b['publishing']) is bool and b['budget_usd']>=0,'Check publishing flag and budget')
    return b,key(b)

def scenes_for(doc,target):
    changes=doc.get('cuts',{}).get(target,{}).get('changes',{})
    require(set(changes)<=set(str(i['id']) for i in doc['scenes']),'Unknown scene override')
    return [s|changes.get(str(s['id']),{}) for s in doc['scenes']]

def validate(b,scenes):
    require(scenes and [s['id'] for s in scenes]==list(range(1,len(scenes)+1)),'Use consecutive scene IDs')
    require(1<=len(b['cast'])<=3,'One to three speaking roles supported')
    require(b['renderer'] in ('gym','stage'),'Choose gym or stage, or add a tested renderer')
    if b['renderer']=='gym':require(b.get('series')=='gym-bros-stick' and set(b['cast'])=={'Rex','Milo','Bella'},'Use the matching gym cast')
    for s in scenes:
        require(all(s.get(k) for k in ('beat','camera','line','action','speaker','visual','background','on_screen_text','characters')),'Incomplete scene')
        require(s['line'].strip() and isinstance(s['props'],list),'Provide dialogue and a prop list')
        require(s['speaker'] in s['characters'] and set(s['characters'])<=b['cast'].keys(),'Unknown speaker or cast')
        require(.5<=s['duration_s']<=120 and s['duration_s']*10==round(s['duration_s']*10),'Use tenths of seconds')
        require(not any(k.startswith('_') for k in s),'Reserved scene field')
        if b['renderer']=='gym':
            require(s['action'] in ACTIONS and s['background'] in ('cardio','desk','floor'),'Missing gym animation')
            require(set(s['props'])<=set('pass weight bar treadmill rules clip button'.split()) and not s.get('image'),'Unimplemented gym prop or plate')
        elif s['action']=='illustration':require(s.get('image'),'Illustration requires an image ID')
        else: require(s['action'] in ('talk','flex','pose','illustration'),'Supply an illustration or add choreography')
    length=sum(s['duration_s'] for s in scenes)
    require(abs(length-b.get('total_duration_s',length))<.01,'Timing map mismatch')

def lookup(roots,asset):
    for root in roots:
        if not root.exists():continue
        candidates=[]
        for path in root.rglob(asset+'_v*.*'):
            match=re.fullmatch(re.escape(asset)+r'_v([1-9]\d*)\.(png|jpg|wav|json)',path.name)
            if match and path.is_file() and path.resolve()==path:
                candidates.append((int(match[1]),path))
        if candidates:return max(candidates)
    return None,None

def assemble(root,job):
    b,signature=direction(job)
    choice=read_json(job/'direction.json')
    require(choice['brief']==signature and choice['angle'] in b['angles'],'Review the changed direction')
    doc=read_json(job/'scenes.json')
    scopes=[]
    if b.get('series'):
        series=slug(b['series'])
        bible=read_json(inside(root,'series',series,'bible.json'))
        require(bible['id']==series,'Wrong series')
        b['cast']=bible['characters']
        b['series_revision']=key(bible)
        if series=='gym-bros-stick' and bible.get('visual_renderer')=='gym-ink-v2' and b['renderer']=='gym':
            require('youtube_long' not in b['platforms'],'The gym stage requires a portrait profile')
            b['ink_v2']=True
        scopes.append(inside(root,'assets','series',series))
    scopes.extend([inside(root,'assets','projects',job.name),inside(root,'assets','shared')])
    targets=['master',*b['platforms']]
    variants={t:scenes_for(doc,t) for t in targets}
    registry={}
    for t,scenes in variants.items():
        validate(b,scenes)
        if t!='master':
            post=doc['cuts'][t]
            require(post['title'].strip() and post['description'].strip(),'Complete the platform packaging')
            if len(targets)>2:require(post.get('changes'),'Create a distinct platform edit')
        for s in scenes:
            refs=['char-'+c.lower() for c in s['characters']]+['bg-'+s['background']]+['prop-'+x for x in s['props']]
            refs+=['voice-'+s['speaker'].lower(),'captions-'+t.replace('_','-'),'music-plucks']
            if s.get('sfx'):refs.append('sfx-'+s['sfx'])
            if s.get('image'):refs.append('art-'+s['image'])
            s['_assets']={}
            for item in refs:
                slug(item)
                kind=item.split('-')[0]
                if item not in registry:
                    v,path=lookup(scopes,item) if kind=='art' else (None,None)
                    asset=dict(id=item,type=kind,version=v or 1,used_in_scenes=[],source='procedural',status='generated')
                    if path:
                        require(path.suffix in (('.wav',) if kind=='voice' else ('.png','.jpg')),'Invalid asset type')
                        asset.update(source='library',status='provided',file=path.relative_to(root).as_posix(),sha256=digest(path))
                    elif kind=='art' or kind=='prop' and b['renderer']!='gym' and not s.get('image'):
                        asset.update(status='to_generate',source='missing',prompt=f"Draw {item} in {b['style']} for {s['visual']}. Leave caption space.")
                    elif kind=='voice':
                        asset.update(status='needs_review',source='local preview',voice=b['cast'][s['speaker']])
                    else:
                        asset.update(file='workflows/factory/'+('media.py' if kind in ('sfx','music') else 'studio.py'))
                    registry[item]=asset
                a=registry[item]
                s['_assets'][item]=key({k:v for k,v in a.items() if k!='used_in_scenes'})
                if s['id'] not in a['used_in_scenes']:a['used_in_scenes'].append(s['id'])
                if kind=='art' and a.get('file'):s['_image']=str(root/a['file'])
            if s.get('recording'):
                rec=inside(job,'takes',slug(s['recording']))
                hashes=[]
                for ext in ('.wav','.json'):
                    f=inside(job,'takes',rec.name+ext)
                    hashes.append(digest(f))
                marks=read_json(rec.with_suffix('.json'))
                require(marks['line']==s['line'] and marks['speaker']==s['speaker'],'Recording mismatch')
                s['_recording']=str(rec)
                s['_assets']['take']=hashes
                asset_id='take-'+rec.name
                registry[asset_id]=dict(id=asset_id,type='recording',status='provided',version=1,source='attached',file='takes/'+rec.name+'.wav',used_in_scenes=[s['id']],hashes=hashes)
    if {'facebook_reels','youtube_shorts'}<=set(variants):
        require(variants['facebook_reels'][0]!=variants['youtube_shorts'][0] and
                any(variants['facebook_reels'][0][k]!=variants['youtube_shorts'][0][k] for k in ('line','on_screen_text','camera','action')),'Re-cut the opening')
    assets=list(registry.values())
    if b.get('ink_v2'):
        from .gym_ink import describe
        describe(root,b,variants,assets)
    code={p.name:digest(p) for p in Path(__file__).parent.glob('*.py') if p.name in ['model.py','studio.py','media.py','pipeline.py']}
    revision=key([b,choice,doc,assets,code,[[s['_assets'] for s in scenes] for scenes in variants.values()]])
    return b,doc,assets,variants,revision

def inventory(job,assets):
    save(job/'assets.json',dict(project=job.name,assets=assets))
    gaps=[a for a in assets if a['status']=='to_generate']
    (job/'MISSING.md').write_text('# Missing assets\n\n'+'\n'.join('- '+a['prompt'] for a in gaps)+
       '\n\nPreview voices need approval or replacement before final production.\n',encoding='utf8')
    require(not gaps,'Resolve MISSING.md before preview')
