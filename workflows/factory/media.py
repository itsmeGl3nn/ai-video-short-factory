"""Offline speech, soundtrack, scene cache and encoded-file checks."""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, wave
import numpy as np
from .studio import frame
from workflows.core.files import digest, save, read_json

ROOT=Path(__file__).resolve().parents[2]
TOOLS=Path(os.environ.get('FACTORY_TOOLS',ROOT))
RATE=24000

def key(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()

def run(*cmd):
    return subprocess.run(cmd,stdout=subprocess.PIPE,check=True).stdout

def tool(name):
    f=TOOLS/'.factory/bin'/f'{name}.exe'
    return str(f if f.is_file() else shutil.which(name) or name)

def audio(job,b,scenes):
    """Synthesize all missing lines in one process, retaining the word boundaries."""
    folder=job/'cache/speech'
    out=folder/'assets/audio'
    out.mkdir(parents=True,exist_ok=True)
    missing={}
    for s in scenes:
        voice=b['cast'][s['speaker']]
        take=key([s['line'],voice])
        s['_take']=str(out/take)
        if s.get('_recording'):
            s['_take']=s['_recording']
        elif not all((out/(take+suffix)).is_file() for suffix in ['.wav','.json']):
            missing[take]=dict(id=take,line=s['line'])
    if missing:
        save(folder/'02_script.json',dict(beats=list(missing.values())))
        path=TOOLS/'workflows/shorts-factory/shorts/local-voice.ps1'
        run('pwsh','-NoProfile','-File',str(path),'-Directory',str(folder))

def soundtrack(b,s):
    base=s['_take']
    marks=read_json(Path(base+'.json'))['starts']
    line=s['line']
    raw=run(tool('ffmpeg'),'-v','error','-i',base+'.wav','-ac','1','-ar',str(RATE),'-f','f32le','-')
    samples=np.frombuffer(raw,dtype='<f4')
    n=round(s['duration_s']*RATE)
    custom='_recording' in s
    pitch=1 if custom else float(b['cast'][s['speaker']].get('pitch',1))
    pitch=max(pitch,len(samples)/(n-.28*RATE))
    if pitch>1.32 or custom and pitch>1: raise ValueError(f"Too much dialogue in scene {s['id']}")
    delay=.12
    voice=np.zeros(n)
    pcm=np.interp(np.arange(0,len(samples),pitch),np.arange(len(samples)),samples)
    start=round(RATE*delay)
    voice[start:start+len(pcm)]=pcm*.72/max(.03,np.abs(pcm).max())
    ticks=[(w['pos'],w['t']/pitch+delay) for w in marks]
    if not ticks:raise ValueError('No word timings')
    words=[]
    for match in re.finditer(r'\S+',line):
        candidate=min(ticks,key=lambda x:abs(x[0]-match.start()))
        words.append((match.group(),candidate[1]))
    t=np.arange(n)/RATE
    # Original comic plucks, a quiet bed with ducking under speech, and timed cues.
    note=np.array([196,246.94,293.66,392,329.63,293.66,246.94,220])[np.floor(t*2).astype(int)%8]
    bed=np.sin(2*np.pi*note*t)*np.exp(-8*(t%.5))
    cue=s.get('sfx','')
    offset={'snap':1,'whistle':3.75 if s['action']=='pull' else .05,'ding':2.5}.get(cue,.16)
    u=np.maximum(t-offset,0)
    hz={'alarm':500,'pop':330,'beep':700,'whistle':1180,'ding':980,'snap':130,'rattle':195}.get(cue,0)
    fx=.12*np.sin(2*np.pi*hz*u*(1-.08*u))*np.exp(-5*u)
    if cue in ('rattle','snap'):
        fx+=np.random.default_rng(8).normal(size=n)*.045*np.exp(-12*u)*(u>0)
    end=delay+len(pcm)/RATE
    mix=np.clip(voice+fx+bed*np.where(t<end,.024,.052),-.97,.97)
    return mix,voice,words,end

def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def inspect(path,width,height,frames,fps):
    data=json.loads(run(tool('ffprobe'),'-v','error','-show_streams','-of','json',str(path)))
    video,track=([a for a in data['streams'] if a['codec_type']==k][0] for k in ('video','audio'))
    if (video['width'],video['height'],int(video['nb_frames']))!=(width,height,frames) or abs(float(track['duration'])-frames/fps)>.12:
        raise ValueError('Size, frame count or audio duration mismatch')
    run(tool('ffmpeg'),'-v','error','-xerror','-i',str(path),'-f','null','-')
    signal=np.frombuffer(run(tool('ffmpeg'),'-v','error','-i',str(path),'-ac','1','-ar','16000','-f','f32le','-'),dtype='<f4')
    peak=float(np.abs(signal).max())
    if not .02<peak<1: raise ValueError('Output silent or clipping')
    return dict(width=width,height=height,frames=frames,seconds=frames/fps,audio_peak=peak,decoded=True,sha256=digest(path))

def render(job,b,scenes,output,draft):
    output.mkdir(parents=True,exist_ok=True)
    cache=job/'cache/shots'
    cache.mkdir(parents=True,exist_ok=True)
    fps,scale=(10,1) if draft else (30,2)
    wide=b['target']=='youtube_long'
    w,h=(960,540) if wide else (540,960)
    w*=scale
    h*=scale
    ink=b.get('ink_v2',False)
    if ink:
        from . import gym_ink
        if draft:
            fps,w,h=20,720,1280
    audio(job,b,scenes)
    subs,parts,sound,report=[],[],[],[]
    count=0
    engine=[digest(Path(__file__)),digest(Path(__file__).with_name('studio.py'))]
    for s in scenes:
        mix,vo,words,end=soundtrack(b,s)
        sound.append(mix)
        n=round(s['duration_s']*fps)
        size=3 if b['target']=='facebook_reels' else 4
        for j in range(0,len(words),size):
            sub=' '.join(z[0] for z in words[j:j+size])
            t0=count/fps+words[j][1]
            t1=count/fps+(words[j+size][1] if j+size<len(words) else end)
            if t1>t0:subs.append(f'{len(subs)+1}\n{stamp(t0)} --> {stamp(t1)}\n{sub}\n\n')
        source={k:v for k,v in s.items() if not k.startswith('_')}
        stamp_id=key([source,engine,b['target'],b['renderer'],[b['cast'][c] for c in s['characters']],fps,
                      digest(Path(s['_take']+'.wav')),words,s.get('_assets')])
        shot=cache/(stamp_id+'.mp4')
        meta=shot.with_suffix('.json')
        cached=meta.exists() and shot.exists() and read_json(meta)['sha256']==digest(shot)
        if ink and not cached:
            tmp=shot.with_suffix('.partial.mp4')
            gym_ink.encode(tool('ffmpeg'),tmp,w,h,fps,n,b,s,words,size,end,vo,RATE)
            tmp.replace(shot)
            save(meta,dict(sha256=digest(shot)))
        if ink:
            if not count:
                run(tool('ffmpeg'),'-v','error','-y','-i',str(shot),'-frames:v','1',
                    '-q:v','2',str(output/'cover.jpg'))
        elif not cached:
            tmp=shot.with_suffix('.partial.mp4')
            proc=subprocess.Popen([tool('ffmpeg'),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
            try:
                for i in range(n):
                    t=i/fps
                    ix=max([k for k,pair in enumerate(words) if pair[1]<=t],default=0)
                    text=' '.join(z[0] for z in words[ix//size*size:ix//size*size+size]) if t<end+.08 else ''
                    window=vo[int(t*RATE):int(t*RATE)+1200]
                    mouth=bool(np.sqrt(np.mean(window**2))>.048)
                    pic=frame(b,s,t,text,mouth,scale,wide)
                    if i==0 and not count:pic.save(output/'cover.jpg',quality=94)
                    proc.stdin.write(pic.tobytes())
            finally:
                proc.stdin.close()
                rc=proc.wait()
            if rc:raise RuntimeError('Scene encoder failed')
            tmp.replace(shot)
            save(meta,dict(sha256=digest(shot)))
        elif not count:
            frame(b,s,0,' '.join(z[0] for z in words[:size]),False,scale,wide).save(output/'cover.jpg',quality=94)
        report.append(dict(scene=s['id'],cache_key=stamp_id,cached=cached,word_times=words))
        parts.append("file '"+shot.name+"'")
        count+=n
    playlist=cache/'list.txt'
    playlist.write_text('\n'.join(parts)+'\n',encoding='ascii')
    (output/'captions.srt').write_text(''.join(subs),encoding='utf8')
    wav=output/'mix.wav'
    with wave.open(str(wav),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'))
        f.writeframes((np.concatenate(sound)*32767).astype('<i2').tobytes())
    path=output/'video.mp4'
    run(tool('ffmpeg'),'-v','error','-y','-f','concat','-safe','1','-i',str(playlist),'-i',str(wav),'-c:v','copy','-af','loudnorm=I=-14:TP=-2:LRA=8','-ar','48000','-c:a','aac','-b:a','128k','-movflags','+faststart',str(path))
    qa=inspect(path,w,h,count,fps)
    save(output/'qa.json',dict(**qa,shots=report,draft=draft))
    return qa
