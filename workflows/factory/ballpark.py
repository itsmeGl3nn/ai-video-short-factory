"""Opt-in, private sports explainer for the 1941 Brooklyn brief."""
from pathlib import Path
from contextlib import contextmanager
import json, os, subprocess, re, wave
import numpy as np
from workflows.core.files import read_json, save, digest
from . import model, pipeline, media
from .model import require

PROFILE = 'brooklyn-1941-v1'
DURATIONS = [3, 7, 8, 8, 7, 10, 7, 5]
BEATS = ['question','rule','brooklyn','pitch','escape','rally','final','loop']
HERE = Path(__file__).resolve().parent


def check(job):
    b, token = model.direction(job)
    require(b.get('choreography') == PROFILE and b['renderer'] == 'stage' and
            b['platforms'] == ['youtube_shorts'] and not b.get('series') and
            list(b['cast']) == ['Narrator'], 'Use the private Brooklyn explainer setup')
    require(b['seconds'] == DURATIONS and b['total_duration_s'] == sum(DURATIONS)
            and b['resolution']==[1080,1920] and b['fps']==30, 'Check the 55-second portrait timing')
    require(len(b['script']) == 8 and all(s.strip() for s in b['script']) and
            b['script'][3].startswith('Full count.') and b['script'][4].startswith('Except '),
            'Expected the supplied eight-scene script')
    require(b['budget_usd']==0 and not b['publishing'], 'This is a private, free-tier project')
    return dict(template=PROFILE, seconds=55, brief=token, characters=len(' '.join(b['script'])))


STAGE = HERE/'ballpark.cjs'
GROUPS = [[3,4,5],[3,3,2,4,3,4,5],[3,4,3,4,2,2],[2,3,2,2],
          [3,3,3,2,1],[3,3,1,1,1,2],[3,3,3,1],[4,3,5,3]]


def timing(s):
    path = Path(s['_recording'])
    words = list(re.finditer(r'\S+',s['line']))
    stamps = read_json(path.with_suffix('.json'))['starts']
    sizes = GROUPS[s['id']-1]
    require([m.start() for m in words]==[m['pos'] for m in stamps] and
            sum(sizes)==len(words), 'Check caption groups in scene '+str(s['id']))
    marks = [(m.group(),p['t']) for m,p in zip(words,stamps)]
    ends = [p[1] for p in marks]+[s['duration_s']]
    require(ends[0]>=0 and all(a<b for a,b in zip(ends,ends[1:])), 'Invalid word timing')
    cues, i = [], 0
    for size in sizes:
        group = marks[i:i+size]
        stop = min(ends[i+size],group[-1][1]+(.98 if size==1 else 1.05))
        cues.append([ends[i],stop,group])
        i += size
    if s['id']==4:
        cues[-1][1]=8
    return marks,cues


def describe(root,job,result):
    b,doc,assets,variants,rev = result
    check(job)
    plate = model.inside(root,'assets','projects',job.name,'art-plate_v1.png')
    sources = {p.relative_to(root).as_posix():digest(p) for p in (STAGE,Path(__file__),plate)}
    for scenes in variants.values():
        require([s['beat'] for s in scenes]==BEATS and [s['duration_s'] for s in scenes]==DURATIONS
                and [s['line'] for s in scenes]==b['script'], 'Keep all eight original lines and times')
        for s in scenes:
            require('_recording' in s,'Expected an attached English take')
            timing(s)
            s['_plate']=str(plate)
    for a in assets:
        if a['type']=='voice':
            a.update(source='ElevenLabs free tier, private review only',voice='Liam')
        elif a['type']!='recording':
            name = Path(__file__) if a['type']=='music' else STAGE
            rel = name.relative_to(root).as_posix()
            a.update(file=rel,sha256=sources[rel])
    rel=plate.relative_to(root).as_posix()
    assets.append(dict(id='art-plate',type='art',file=rel,version=1,sha256=sources[rel],
                       used_in_scenes=list(range(1,9)),source='Brooklyn job illustration',status='provided'))
    return b,doc,assets,variants,media.key([rev,sources])


def score(scenes):
    rate=media.RATE
    parts=[]
    for s in scenes:
        samples=np.frombuffer(media.run(media.tool('ffmpeg'),'-v','error','-i',s['_recording']+'.wav',
            '-ar',str(rate),'-ac','1','-f','f32le','-'),'<f4')
        require(len(samples)==s['duration_s']*rate,'Expected full-length synchronized take')
        parts.append(samples)
    voice=np.concatenate(parts)
    require(np.max(np.abs(voice[25*rate:26*rate]))<.001,'Check the pause before Except')
    t=np.arange(len(voice))/rate
    rng=np.random.default_rng(1941)
    noise=rng.normal(size=len(t))
    air=np.convolve(noise,np.ones(16)/16,'same')
    fx=np.zeros_like(t)
    def hit(start,length,hz,level,texture=0,fall=5):
        i=round(rate*start)
        clip=fx[i:i+round(rate*length)]
        u=np.arange(len(clip))/rate
        phase=2*np.pi*hz*u
        clip+=level*(np.sin(phase)+.26*np.sin(phase*2)+texture*noise[i:i+len(u)])*np.minimum(1,u*550)*np.exp(-fall*u/length)
    def swell(a,b,vol):
        i,j=int(rate*a),int(rate*b)
        fx[i:j]+=vol*air[i:j]*np.sin(np.linspace(0,np.pi,j-i))**1.3
    for start,end,beat in [(0,18,.5),(18,24.95,.32),(27,33,.38),(33,43,.48),(43,50,.8),(50,55,.5)]:
        for n,a in enumerate(np.arange(start,end,beat)):
            note=[146.83,220,293.66,349.23,164.81,220,329.63,277.18][n%8]
            hit(a,beat,note,.029 if n%2==0 else .018,.028)
            if n%4==0: hit(a,beat*1.9,73.42,.025)
    for a in [1.01,20.39]: swell(a-.18,a+.26,.27)
    for a in [3.94,26.37,38.85,53.85]: hit(a,.23,138,.11,.5)
    for a in [4.52,26.96,27.55,28.05,29.72,30.1,30.48,30.85,31.23,31.61,32]:
        hit(a,.18,96,.087,.29)
    for a in [8.78,8.99,14.96,16.4,17,18,32.05,38.03,38.38,42.06,42.43,43.23]:
        hit(a,.13,281,.08,.65)
    for a in [35.05,36.85,41.06]:
        hit(a,.19,624,.115,1.2,9)
        hit(a,.28,183,.12,.24)
    for a,b,v in [(10,23,.028),(22.4,25.6,.10),(26.3,27.33,.14),(31.5,33.6,.056),
                  (36.8,40,.053),(41.3,45.5,.082),(47,49,.024)]: swell(a,b,v)
    # Layer independent rising and falling pitches under the stands.
    for start,end in [(22.55,25.2),(26.4,27.12),(31.85,33.45),(41.64,44.13)]:
        for _ in range(38):
            i=int(rate*rng.uniform(start,start+.32))
            j=int(rate*rng.uniform((start+end)/2,end))
            u=np.linspace(0,1,j-i)
            hz=rng.uniform(205,510)*(1+.22*np.sin(np.pi*u)+.018*np.sin(29*u))
            phase=np.cumsum(hz)*(2*np.pi/rate)
            fx[i:j]+=.005*np.sin(np.pi*u)*(np.sin(phase)+.42*np.sin(phase*2))
    for a in rng.uniform(22.9,25,60): hit(a,.066,0,.017,1)
    fx*=np.clip((25-t)*16,0,1)+np.clip((t-26.3)*5,0,1)
    fx*=np.clip((55-t)*10,0,1)
    mix=np.tanh(voice*.94/max(.01,np.max(np.abs(voice)))+fx)
    mix[25*rate:26*rate]=0
    return (mix*32767).astype('<i2')


def render(b,scenes,out,draft):
    out.mkdir(parents=True,exist_ok=True)
    fps,scale=(20,1) if draft else (30,2)
    w,h=540*scale,960*scale
    cues,shots,subs=[],[],[]
    offset=0
    for s in scenes:
        words,groups=timing(s)
        shots.append(dict(scene=s['id'],word_times=words))
        cues.append(groups)
        for a,z,group in groups:
            span=media.stamp(offset+a)+' --> '+media.stamp(offset+z)
            subs.append(f'{len(subs)+1}\n{span}\n'+' '.join(w for w,_ in group)+'\n\n')
        offset+=s['duration_s']
    (out/'captions.srt').write_text(''.join(subs),encoding='utf8')
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,media.RATE,0,'NONE','not compressed'))
        f.writeframes(score(scenes).tobytes())
    env=os.environ.copy()
    mods=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
    env['NODE_PATH']=os.pathsep.join(filter(None,[str(mods),env.get('NODE_PATH')]))
    spec=dict(fps=fps,scale=scale,plate=scenes[0]['_plate'],cues=cues,durations=DURATIONS)
    video=out/'video.mp4'
    with subprocess.Popen(['node',str(STAGE),json.dumps(spec)],stdout=subprocess.PIPE,env=env) as p:
        try:
            subprocess.run([media.tool('ffmpeg'),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba',
                '-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(out/'mix.wav'),'-c:v','libx264',
                '-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-af',
                'loudnorm=I=-14:TP=-2:LRA=8,aresample=48000,alimiter=limit=0.805:level=false:latency=true',
                '-ar','48000','-c:a','aac','-b:a','160k',
                '-movflags','+faststart',str(video)],stdin=p.stdout,check=True)
        finally:
            p.stdout.close()
        require(p.wait()==0,'Incomplete ballpark animation')
    media.run(media.tool('ffmpeg'),'-loglevel','error','-ss','0.8','-i',str(video),
              '-frames:v','1','-q:v','2',str(out/'cover.jpg'))
    qa=media.inspect(video,w,h,55*fps,fps)
    save(out/'qa.json',dict(**qa,shots=shots,draft=draft))
    return qa


@contextmanager
def profile():
    assemble0,render0=pipeline.assemble,pipeline.render
    def assemble(root,job):
        result=assemble0(root,job)
        return describe(root,job,result) if result[0].get('choreography')==PROFILE else result
    def build(job,b,scenes,out,draft):
        if b.get('choreography')==PROFILE:
            return render(b,scenes,out,draft)
        return render0(job,b,scenes,out,draft)
    try:
        pipeline.assemble,pipeline.render=assemble,build
        yield
    finally:
        pipeline.assemble,pipeline.render=assemble0,render0
