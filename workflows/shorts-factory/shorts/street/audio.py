from ..duel import mix as original
import numpy as np
from workflows.core.files import digest
import wave
def synthesize(job,config,beats,*args,**kwargs):
    data=original.synthesize(job,config,beats,*args,**kwargs)
    if beats[0]['action']=='street01':
        return data
    rate=original.R
    folder=job/'assets/audio'
    def pcm(name):
        with wave.open(str(folder/name)) as f:return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
    track=pcm('voice.wav')
    music=pcm('music.wav')
    aux=np.zeros_like(track)
    def add(t,v,gain):
        dest=aux[round(t*rate):round(t*rate)+len(v)]
        dest+=v[:len(dest)]*gain
    def cue(t,name,gain):
        add(t,pcm('own-goal-of-honor_sfx_'+name+'_v1.wav'),gain)
    for b in beats:
        if b['start_s']:cue(b['start_s']-.236,'whoosh',.062)
        cue(b['start_s'],'thud',.135)
    for t in [.46,3.5,11,12.42,16.65,17.84]:cue(t,'vroom',.089)
    for t in [16.21,16.95,17.69,18.43]:
        x=np.arange(int(rate*.17))/rate
        add(t,np.sin(2*np.pi*770*x)*np.sin(x*np.pi/.17)**2,.055)
    for t in [20.26,26.93]:
        cue(t,'clang',.194);cue(t,'thud',.3)
    cue(23.06,'thud',.39)
    for t in [23.09,23.23,23.38,32.09,32.29]:cue(t,'ding',.138)
    for t in [23.11,32.05]:
        x=np.arange(rate*2)/rate
        for n,hz in enumerate([293.66,369.99,440,587.33]):
            add(t+n*.12,(np.sin(2*np.pi*hz*x)+.38*np.sin(4*np.pi*hz*x))*np.exp(-3.5*x),.062)
    active=np.max(np.abs(track.reshape(-1,480)),axis=1)>.009
    duck=1-.72*np.convolve(active.astype(float),np.ones(21)/21,'same')
    mix=np.tanh(1.37*track+music*np.repeat(duck,480)+aux)
    original.write(folder/'effects.wav',aux)
    original.write(folder/'mix.wav',mix)
    data.update(effects='Original reverse alert, two spoiler accents, engine and podium chime',mix=digest(folder/'mix.wav'))
    return data
