"""Original pizzicato, mallet, bass and percussion cues for The Walk Back."""
import numpy as np

def score(b,s,voice,rate):
    action=s['action']
    reel=b['target']=='facebook_reels'
    n=len(voice)
    time=np.arange(n)/rate
    absolute=time+s['_time']
    rng=np.random.default_rng(840+s['id'])
    fx=np.zeros(n)
    music=np.zeros(n)
    tau=2*np.pi
    def tone(at,hz,amp,duration=.22,end=None,decay=4,part=0,track=fx):
        i=max(0,round(at*rate))
        j=min(n,round((at+duration)*rate))
        if j<=i:return
        u=np.maximum(0,time[i:j]-at)
        phase=tau*(hz*u+(.5*((end or hz)-hz)/duration)*u*u)
        wave=np.sin(phase)+part*np.sin(2.01*phase)
        env=np.exp(-decay*u/duration)*np.minimum(1,u/.004)*np.clip((duration-u)/.016,0,1)
        track[i:j]+=amp*wave*env
    def noise(at,duration,amp,smooth=5):
        i=max(0,round(at*rate))
        j=min(n,round((at+duration)*rate))
        if j<=i:return
        u=time[i:j]-at
        raw=rng.normal(size=j-i+smooth-1)
        band=np.convolve(raw,np.ones(smooth)/np.sqrt(smooth),'valid')
        fx[i:j]+=amp*band*np.sin(np.pi*np.clip(u/duration,0,1))**2
    def chime(at):
        # Spring striker, two impacts and a decaying brass shell.
        for shift,k in ((0,1),(.128,.66)):
            noise(at+shift,.026,.038,3)
            for freq,gain,life in ((1174.66,.092,1.08),(1757,.043,.83),(2760,.023,.54),(3526,.017,.33)):
                tone(at+shift,freq,gain*k,life,decay=5)
    def foot(at,k=1):
        tone(at,164,.095*k,.15,63,5,.35)
        noise(at,.063,.022*k,9)
        noise(at+.048,.086,.012*k,25)
    def sparkle(at):
        for j,hz in enumerate([659.25,987.77,1318.51,1567.98]):
            tone(at+j*.067,hz,.048,.43,decay=5,part=.19)
    # A continuous four-bar figure keeps the beat across camera cuts. Leave
    # space for the two deadpan questions and the confession.
    level=0 if action in ('question','oops','bell','switch') else .5 if action in ('time','wheel','uncover','ring','invite') else 1
    roots=[48,45,41,43]
    pattern=[12,19,21,16,12,19,22,19,14,17,21,24,19,16,14,7]
    def pitch(note):return 440*2**((note-69)/12)
    for tick in range(int(absolute[0]*4)-4,int(absolute[-1]*4)+1):
        at=tick*.25-absolute[0]
        root=roots[(tick//8)%4]
        if tick%4 in (0,3):
            tone(at,pitch(root-12+(7 if tick%4==3 else 0)),.047,.52,decay=4,part=.47,track=music)
        if tick%8 in (0,2,3,5,6):
            offset=pattern[tick%16]
            if (tick//8)%4==1:offset={16:15,21:20}.get(offset,offset)
            hz=pitch(root+offset)
            tone(at,hz,.024,.34,decay=5.2,part=.3,track=music)
            tone(at,hz*3,.006,.19,decay=7,track=music)
        if tick%4==2:
            tone(at,395,.023,.087,290,4,.44,music)
            tone(at+.008,817,.011,.046,560,5,0,music)
    if action=='ring':chime(1.92 if reel else .16)
    if action=='shoes':
        tone(.51,610,.058,.16,1110,2,.22)
        tone(.66,1110,.043,.095,660,3,.2)
    if action=='coach':
        foot(1.48,1.1)
        sparkle(3.14)
    if action=='boast':
        tone(.52,161,.081,.19,550,3,.5)
        noise(3.29,.39,.032,58)
    if action=='march':
        for j in range(10):foot(j*.5+.025,.7)
        sparkle(3.76)
    if action=='blocks':
        for at,hz in ((.48,415),(.82,622)):tone(at,hz,.095,.19,decay=5,part=.42)
    if action=='storm':
        for j in range(10):foot(j*.5+.025,.54)
        noise(.6,3.94,.018,84)
        noise(2.86,1.48,.013,16)
        tone(3.58,1270,.053,.68,340,2,.19)
    if action=='time':chime(2.07)
    if action=='wheel':
        for i in range(9):tone(.9+i*.097,190,.045,.059,132,4,.45)
        tone(2.58,490,.042,.37,980,2.8,.24)
    if action=='uncover':
        noise(.64,1.44,.0075,16)
        for i in range(13):tone(.67+i*.089,172,.035,.05,139,4,.23)
        for f in (130.81,196,261.63,329.63):tone(1.92,f,.043,.73,decay=3.1,part=.3)
        sparkle(2.06)
    if action=='machine':sparkle(2.47)
    if action=='bell':chime(1.18)
    if action=='ride':
        for at in (.32,1.32):
            foot(at,.93)
            noise(at+.08,.33,.019,12)
        for i in range(38):tone(.15+i*.118,175,.018,.043,140,5,.22)
        noise(.03,4.74,.006,28)
        chime(4.08)
    if action=='oops':tone(1.38,292,.062,.53,95,2,.54)
    if action=='pickup':
        tone(.04,780,.065,.29,decay=4)
        tone(.17,990,.052,.42,decay=5)
    if action=='invite':
        for at,f in [(0,261.63),(1.76,329.63),(3.66,392),(4.1,523.25)]:
            tone(at,f,.028,1.09,decay=3,part=.22)
    if action=='deal':tone(1,622,.036,.42,decay=4,part=.2)
    if action=='promise':
        foot(.88,1.32)
        sparkle(.93)
        for i in range(2):foot(1.73+i*.5)
    if action=='wrong':
        for at in (.04,.54,3.46,3.96,4.46,4.96):foot(at,.87)
        tone(.84,1070,.06,.32,346,2,.34)
        noise(.76,.5,.028,9)
        sparkle(s['outro']['start']+.13)
        for f in (130.81,196,261.63,329.63,523.25):tone(4.49,f,.042,.83,decay=3.8,part=.23)
    edge=np.minimum(1,np.minimum(time/.012,(n/rate-time)/.029))
    if action=='wrong':edge*=np.clip((5.4-time)/.32,0,1)
    envelope=np.convolve(np.abs(voice)[::48],np.ones(80)/80,mode='same')
    duck=1-.5*np.minimum(1,np.interp(time*rate/48,np.arange(len(envelope)),envelope)/.07)
    return np.clip(voice+edge*(fx+music*level*duck),-.968,.968)

