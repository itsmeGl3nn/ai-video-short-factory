from pathlib import Path
import os, re, subprocess, wave, sys
import numpy as np
from workflows.core.files import save,read_json,digest,ROOT
from workflows.core.media import binary,run,stamp
here=Path(__file__).parent
R=48000
def write(p,z):
    with wave.open(str(p),'wb') as out:
        out.setparams((1,2,R,0,'NONE',''))
        out.writeframes((np.clip(z,-.99,.99)*32767).astype('<i2').tobytes())
def whisper(job,marks):
    env=dict(os.environ,PYTHONPATH=os.pathsep.join(str(ROOT/'.factory'/a) for a in ['av-compat','python']))
    run_env=subprocess.run([sys.executable,'-B',str(here/'align.py'),str(job)],env=env,capture_output=True,text=True)
    if run_env.returncode:raise ValueError(run_env.stderr[-800:])
    w=read_json(job/'assets/audio/whisper.json')
    def clean(s):return re.sub('[^a-z]','',s.lower())
    for m in marks:
        hits=[a for a in w if clean(a['word'])==clean(m['word']) and abs(a['start']-m['start_s'])<.115]
        if hits:
            m['start_s']=round(.5*(m['start_s']+hits[0]['start']),4)
            m['timing']='Whisper + local'
    for l,h in zip(marks,marks[1:]):
        l['end_s']=min(l['end_s'],h['start_s'])
    assert all(m['start_s']<m['end_s'] for m in marks)
def synthesize(job,config,beats,*args,**kwargs):
    folder=job/'assets/audio'
    pwsh=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
    run([pwsh,'-NoProfile','-File',here/'speech.ps1',job])
    cast=read_json(job/'cast.json')
    dialogue=np.zeros(R*35)
    fx=np.zeros_like(dialogue)
    score=np.zeros_like(dialogue)
    duck=np.ones_like(dialogue)
    words=[];srt=[];voices=[]
    for i,b in enumerate(beats):
        name=b['id']
        a=read_json(folder/(name+'.json'))
        voices.append(a['voice'])
        x=np.frombuffer(subprocess.check_output([binary('ffmpeg'),'-v','error','-i',str(folder/(name+'.wav')),'-ar',str(R),'-f','f32le','-']),dtype='<f4')
        z=np.flatnonzero(abs(x)>.008*max(abs(x)))[-1]+480
        x=x[:z].astype(float)
        x=np.tanh(x*(.16/np.sqrt(np.mean(x*x))))*.93
        offset=[.12,.12,1.03,.34,.3,.19,.38,.57,.2,.47,.38,.18,.1,.89][i]
        at=b['start_s']+offset
        start=round(R*at)
        end=start+len(x)
        if end>b['end_s']*R:raise ValueError('Voice overrun '+name)
        dialogue[start:end]=x
        duck[start-4800:end]=.36
        for sec,gain in [(.064,.08),(.11,.04)]:
            delay=round(sec*R)
            dialogue[start+delay:end+delay]+=gain*x[:len(dialogue[start+delay:end+delay])]
        tokens=list(re.finditer(r'\S+',b['line']))
        starts=[min(t['t'] for t in a['starts'] if token.start()<=t['pos']<token.end()) for token in tokens]+[len(x)/R]
        for j,token in enumerate(tokens):
            words.append(dict(word=token.group(),start_s=round(at+starts[j],4),end_s=round(at+starts[j+1],4),id=name,speaker=['Chip','Vex','Gus'][cast[i]],timing='local'))
        srt.append(f"{i+1}\n{stamp(at+starts[0])} --> {stamp(end/R)}\n{b['line']}\n")
    write(folder/'voice.wav',dialogue)
    run([binary('ffmpeg'),'-y','-v','error','-i',folder/'voice.wav','-b:a','192k',folder/'voice.mp3'])
    whisper(job,words)
    save(folder/'words.json',words)
    (job/'out/captions.srt').write_text('\n'.join(srt),encoding='utf8')
    rng=np.random.default_rng(32)
    def time(s):return np.arange(int(R*s))/R
    def sine(phase):return np.sin(2*np.pi*phase)
    def add(layer,start,x,gain=1):
        s=round(start*R); dest=layer[s:s+len(x)]
        dest+=x[:len(dest)]*gain
    t=time(.86)
    hit=(sine(64*t+2.6*(1-np.exp(-45*t)))+.48*sine(99*t)+.3*sine(141*t)+.11*rng.normal(size=len(t))*np.exp(-25*t))*np.exp(-6*t)
    t=time(.38)
    air=np.convolve(rng.normal(size=len(t)),np.ones(29)/7,'same')*np.sin(np.pi*t/.38)**3
    t=time(1.1)
    bell=(sine(1050*t)+.5*sine(2106*t)+.14*sine(3415*t))*np.exp(-6*t)
    t=time(1.6)
    engine=(sine(76*t+89*t*t)+.4*sine(110*t+176*t*t)+.4*sine(85*t+88*t*t))*np.sin(np.pi*t/1.6)**2
    t=time(.8)
    clang=sum(sine(t*f) for f in (391,619,850,1110,1474,1822))*np.exp(-10*t)
    for name,arr in [('thud',hit),('whoosh',air),('ding',bell),('vroom',engine),('clang',clang)]:
        write(folder/('own-goal-of-honor_sfx_'+name+'_v1.wav'),arr*.8/max(abs(arr)))
    for b in beats:
        s=b['start_s']
        if s:add(fx,s-.24,air,.045)
        add(fx,s,hit,.15 if s in [0,14,24,26,32] else .05)
    for s in [9,11,12.45]:add(fx,s,engine,.048)
    for s in [6.66,30.75,32.26]:add(fx,s,bell,.12)
    add(fx,24.12,air,.14);add(fx,25.91,clang,.078)
    for s in [19.18,19.96,20.74,21.52]:add(fx,s,hit,.085)
    # D minor, tremolo octave strings against a syncopated two-drum pulse.
    for i in range(140):
        s=i/4
        if 24<=s<28 or 30<=s<32:continue
        if i%8 in [0,3,4,6] or 21<s<24:add(score,s,hit,.11 if i%8==0 else .052)
        if i%2 and not 19<s<24:continue
        f=[146.83,146.83,110,130.81,146.83,174.61,164.81,110][int(s/2)%8]
        if 16<=s<19:f*=2
        length=.37 if s<19 or s>=24 else .19
        t=time(length)
        phrase=0
        for mult in [1,1.498,2.005,2.99]:
            phase=t*f*mult+.035*sine(t*5.1)
            phrase+=sum(sine(k*phase)/k**1.23 for k in range(1,10))
        note=phrase*(1-np.exp(-70*t))*np.exp(-4*t)*np.minimum(1,(length-t)*20)
        add(score,s,note,.022);add(score,s+.165,note,.006)
    duck=np.interp(np.arange(len(duck)),np.arange(0,len(duck),480),np.convolve(duck[::480],np.ones(17)/17,'same'))
    score[-9600:]*=np.linspace(1,0,9600)
    write(folder/'music.wav',score)
    write(folder/'effects.wav',fx)
    write(folder/'mix.wav',np.tanh(dialogue*1.3+score*duck+fx*.87))
    return dict(engine='Windows System.Speech',voices=voices,words=len(words),matched=sum('Whisper' in w['timing'] for w in words),provenance='Installed local voices for private review. Original synthesized effects and score.',mix=digest(folder/'mix.wav'))

