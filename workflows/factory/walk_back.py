"""Leg Day choreography for the jointed gym cast.

The pilot's entire renderer and model files are content-addressed. Register this
opt-in profile for one local CLI invocation so earlier reviews remain reproducible.
All job assembly, take checks, cut validation, gates and packaging stay in the
factory. No job supplies a script path.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess

from workflows.core.files import digest
from . import model, media, gym_ink, pipeline
from .model import require
from .walk_score import score

HERE = Path(__file__).resolve().parent
PROFILE = 'walk-back-v1'
SOURCES = ('walk_back.py', 'walk_score.py', 'walk-stage.cjs', 'walk-sets.cjs', 'walk-render.cjs')
# Each named action has its own set, prop list and sound cue.
BLOCKING = {
    'ring': ('floor','rack scooter','bell'),
    'shoes': ('floor','rack scooter','squeak'),
    'coach': ('cardio','treadmill pass','stamp'),
    'boast': ('cardio','treadmill','pop'),
    'march': ('street','button shop','steps'),
    'blocks': ('map','route','ticks'),
    'storm': ('street','button sock','wind'),
    'question': ('floor','rack scooter','cut'),
    'time': ('floor','rack scooter','bell'),
    'wheel': ('floor','rack scooter','roll'),
    'uncover': ('floor','rack scooter','reveal'),
    'machine': ('floor','scooter','shine'),
    'bell': ('floor','scooter','ping'),
    'ride': ('street','scooter shop','ride'),
    'switch': ('floor','scooter','cut'),
    'oops': ('floor','scooter','drop'),
    'pickup': ('desk','phone','text'),
    'invite': ('floor','scooter','warm'),
    'deal': ('floor','scooter','pluck'),
    'promise': ('floor','scooter','bump'),
    'wrong': ('street','shop','skid')
}
ROLES = ('RB','RB','MR','MR','R','M','R','BR','RB','MR','BR','RB','B','R','MR','R','B','RM','MR','RM','BMR')
NAMES = dict(R='Rex', M='Milo', B='Bella')
VOICES = dict(Rex='Microsoft David', Milo='Microsoft Mark', Bella='Microsoft Zira')

# Break on the actor's breath, and keep reveals out of the preceding cue.
# Values are word counts, not hardcoded frame times.
GROUPS = {
    'ring':(1,3,2), 'shoes':(2,3), 'coach':(2,4,3), 'boast':(2,3,2),
    'march':(4,4,3), 'blocks':(3,), 'storm':(1,3,4), 'question':(4,),
    'time':(4,), 'wheel':(2,3,2), 'uncover':(1,3,2,3), 'machine':(4,2),
    'bell':(3,), 'ride':(3,3), 'switch':(3,2), 'oops':(2,), 'pickup':(2,3,2),
    'invite':(2,3,3), 'deal':(1,2), 'promise':(2,), 'wrong':(1,2,3)
}
REELS = dict(ring=(3,2,4), march=(2,2,3,4), storm=(1,3,2,2), time=(2,2))

def captions(b,s,words,end):
    action=s['action']
    counts=GROUPS[action]
    if b['target']=='facebook_reels':
        counts=REELS.get(action,counts)
    require(sum(counts)==len(words),'Check phrase lengths for '+action)
    result=[]
    first=0
    for count in counts:
        after=first+count
        until=words[after][1] if after<len(words) else end
        if until-words[after-1][1]>.91:
            until=words[after-1][1]+.72
        result.append((first,after,words[first][1],until))
        first=after
    return result

def uses(b):
    return b.get('choreography') == PROFILE

def validate(b, scenes):
    require(b.get('ink_v2') and b['series']=='gym-bros-stick' and b['renderer']=='gym'
            and set(b['cast'])==set(VOICES), 'The Walk Back requires the original v2 gym cast')
    require([s['id'] for s in scenes]==list(range(1,len(BLOCKING)+1)), 'Check Leg Day shot numbers')
    require([s.get('action') for s in scenes]==list(BLOCKING),'Missing Leg Day action')
    for s,roles in zip(scenes,ROLES):
        require(not any(k.startswith('_') for k in s),'Reserved field')
        require(all(s.get(k) for k in ('beat','camera','line','visual','on_screen_text','expression','recording'))
                and s['line'].strip(), 'Supply dialogue and a timed take')
        actors=[NAMES[r] for r in roles]
        if s['id']==1 and s['camera']=='wide':
            actors=['Milo','Rex']
        require(s['characters']==actors and s['speaker'] in actors,'Check shot cast')
        require(.5<=s['duration_s']<=120 and s['duration_s']*10==round(s['duration_s']*10),'Use tenths of seconds')
        bg, props, fx = BLOCKING[s['action']]
        require(s.get('background')==bg and s.get('props')==props.split() and s.get('sfx')==fx
                and not s.get('image'), 'Check Leg Day blocking in shot '+str(s['id']))
    require(abs(sum(s['duration_s'] for s in scenes)-b['total_duration_s'])<1e-6,'Timing map mismatch')
    outro=scenes[-1].get('outro',{})
    require(outro.get('headline') and outro.get('brand') and 0<outro.get('start',0)<=scenes[-1]['duration_s']-2,
            'Supply a readable two-second closing message')

def describe(root,b,variants,assets):
    sources={name:digest(HERE/name) for name in SOURCES}
    assets.append(dict(id='branding-stick-life-stories',type='branding',used_in_scenes=[21],
                       source='procedural',status='generated',version=1,
                       file='workflows/factory/walk-stage.cjs',sha256=sources['walk-stage.cjs']))
    for row in assets:
        kind=row['type']
        if kind=='voice':
            row['source']='local Windows speech'
            row['name']=VOICES[next(n for n in VOICES if n.lower()==row['id'][6:])]
        if kind not in ('prop','bg','sfx','captions','music'):
            continue
        if kind=='bg' and row['id'] in ('bg-street','bg-map'):
            row.pop('plate',None)
            row.pop('plate_sha256',None)
        filename={'captions':'walk-stage.cjs','bg':'walk-sets.cjs','prop':'walk-sets.cjs'}.get(kind,'walk_score.py')
        if kind=='music':
            row['id']='music-walk-back'
        row.update(file='workflows/factory/'+filename,sha256=sources[filename],version=1)
    for scenes in variants.values():
        at=0
        for s in scenes:
            take=model.read_json(Path(s['_recording']+'.json'))
            require(take.get('voice')==VOICES[s['speaker']], 'Unexpected episode voice')
            require(len(take['starts'])==len(s['line'].split()),'Check word timings')
            s['_time']=at
            s['_assets']['choreography']=sources
            s['_assets'].pop('music-plucks',None)
            s['_assets']['music-walk-back']=sources['walk_score.py']
            at=round(at+s['duration_s'],2)

def encode(ffmpeg, path, width, height, fps, frames, info, scene, words, size, end, voice, rate):
    env=os.environ.copy()
    modules=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
    if modules.is_dir():
        env['NODE_PATH']=os.pathsep.join(filter(None,[str(modules),env.get('NODE_PATH')]))
    task=dict(width=width, height=height, fps=fps, target=info['target'],
              scene={k:v for k,v in scene.items() if not k.startswith('_')},
              cast={n:{'color':v['color']} for n,v in info['cast'].items()},
              words=words, groups=scene['_groups'], end=end, background=scene['_plate'],
              motion=gym_ink.speech_curve(voice,frames,fps,rate))
    data=json.dumps(task,ensure_ascii=False).encode('utf8')
    command=[ffmpeg,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{height}',
             '-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','veryfast',
             '-crf','16','-pix_fmt','yuv420p',str(path)]
    with subprocess.Popen(['node',str(HERE/'walk-render.cjs')],env=env,stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as painter:
        with subprocess.Popen(command,stdin=painter.stdout) as encoder:
            painter.stdout.close()
            painter.stdin.write(data)
            painter.stdin.close()
            paint_code, encode_code=painter.wait(),encoder.wait()
            if paint_code or encode_code:
                raise RuntimeError(f'Walk Back render failed on shot {scene["id"]}')

@contextmanager
def profiles():
    """Scope the extension points to the factory's single-job CLI process."""
    old_validate,old_describe=model.validate,gym_ink.describe
    old_encode,old_track=gym_ink.encode,media.soundtrack
    old_render=pipeline.render
    def check(b,scenes):
        return (validate if uses(b) else old_validate)(b,scenes)
    def bind(root,b,variants,assets):
        old_describe(root,b,variants,assets)
        if uses(b):
            describe(root,b,variants,assets)
    def draw(ffmpeg,path,width,height,fps,frames,info,*args):
        fn=encode if uses(info) else old_encode
        return fn(ffmpeg,path,width,height,fps,frames,info,*args)
    def track(b,s):
        mix,voice,words,end=old_track(b,s)
        if uses(b):
            mix=score(b,s,voice,media.RATE)
            s['_groups']=captions(b,s,words,end)
        return mix,voice,words,end
    def render(job,b,scenes,output,draft):
        qa=old_render(job,b,scenes,output,draft)
        if uses(b):
            # Format the sidecar from the very same cues before sealing the package.
            subs=[]
            shots=model.read_json(output/'qa.json')['shots']
            for s,shot in zip(scenes,shots,strict=True):
                for first,after,start,end in s['_groups']:
                    line=' '.join(w for w,_ in shot['word_times'][first:after])
                    begin=media.stamp(s['_time']+start)
                    finish=media.stamp(s['_time']+end)
                    subs.append(f'{len(subs)+1}\n{begin} --> {finish}\n{line}\n\n')
            (output/'captions.srt').write_text(''.join(subs),encoding='utf8')
        return qa
    try:
        model.validate,gym_ink.describe=check,bind
        gym_ink.encode,media.soundtrack=draw,track
        pipeline.render=render
        yield
    finally:
        model.validate,gym_ink.describe=old_validate,old_describe
        gym_ink.encode,media.soundtrack=old_encode,old_track
        pipeline.render=old_render

