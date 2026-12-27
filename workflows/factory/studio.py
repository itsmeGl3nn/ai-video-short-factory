"""Local vector stage. Coordinates are in a 540 x 960 portrait safe frame."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from workflows.core.runtime_paths import font_path

INK='#142339'
CREAM='#FFF6DA'
GOLD='#FFCC3E'
RED='#E84630'
MINT='#6AE0BE'
BLUE='#2963E6'
WHITE='#FFFDF6'

@lru_cache(160)
def font(size,heavy=True):
    return ImageFont.truetype(str(font_path(heavy)),size)

class Stage:
    def __init__(self,scale=1):
        self.s=scale
        self.im=Image.new('RGB',(540*scale,960*scale),CREAM)
        self.d=ImageDraw.Draw(self.im)
    def pts(self,a):
        return tuple(round(x*self.s) for x in a)
    def line(self,a,c=INK,w=4):
        self.d.line(self.pts(a),fill=c,width=round(w*self.s),joint='curve')
    def box(self,a,c,b=None,w=3,r=0):
        self.d.rounded_rectangle(self.pts(a),r*self.s,fill=c,outline=b,width=w*self.s)
    def dot(self,x,y,r,c,b=None,w=3,ry=None):
        h=ry or r
        self.d.ellipse(self.pts((x-r,y-h,x+r,y+h)),fill=c,outline=b,width=w*self.s)
    def text(self,x,y,t,n,c=INK,limit=490):
        n=int(n*self.s)
        while n>8 and font(n).getlength(t)>limit*self.s: n-=1
        self.d.text(self.pts((x,y)),t,font=font(n),fill=c,anchor='mm')
    def arc(self,x,y,r,a,b,c=INK,w=3):
        self.d.arc(self.pts((x-r,y-r,x+r,y+r)),a,b,c,width=w*self.s)

def gym(p,room,b):
    p.box((0,0,540,960),'#F8EAC6')
    # Window light, tile and the sloping edge of the running track
    for i in range(0,540,90):
        p.line((i,0,i,606),'#E9D6AC',2)
    p.box((-12,230,550,450),'#B4E8DC',INK,5)
    for i in range(0,600,115):
        p.line((i,240,i-95,440),'#DDF6E6',22)
        p.line((i+30,240,i-65,440),'#DDF6E6',6)
        p.line((i,230,i,450),INK,5)
    p.box((0,450,540,578),'#518F8A')
    p.box((0,455,540,466),MINT)
    p.box((0,568,540,960),'#39506A')
    for i in range(-8,10):
        p.line((270+i*90,576,270+i*185,960),'#263C53',2)
    for y in [596,640,704,790,902]:
        p.line((0,y,540,y),'#263C53',2)
    if room=='floor':
        for x in (38,504):
            p.box((x-12,412,x+12,575),INK)
            for y in range(435,556,45):
                p.line((x-26,y,x+26,y),CREAM,6)
                for i in (-22,22):p.box((x+i-10,y-15,x+i+10,y+15),'#354866',INK,3,4)
    if room=='desk':
        p.box((290,460,565,601),'#C9774D',INK,5,5)
        for i in range(300,550,22):p.line((i,470,i,594),'#984C32',4)
        p.box((270,445,550,471),GOLD,INK,4,5)
        
    p.box((0,0,540,18),GOLD)
    p.box((24,42,220,79),INK,r=6)
    p.text(122,61,'GYM BROS STICK',19,WHITE)
    p.text(454,61,f"S{b.get('season',1):02} / E{b.get('episode',1):02}",18)
    p.line((28,99,512,99),INK,2)

def runner(p,t,f,action):
    p.box((176,620,510,666),INK,r=18)
    p.box((181,627,504,650),'#7D9DA0',r=10)
    for i in range(6):
        x=190+(i*50+t*270)%300
        p.line((x,629,x+9,648),INK,5)
    p.line((221,628,186,445,252,425),INK,18)
    p.box((130,401,237,448),INK,r=9)
    p.text(183,425,'MAX' if f else 'OFF',24,RED if f else MINT)
    if action in ['alarm','button','fast'] or action=='break' and t<1:
        p.dot(230,454,12,RED,INK)
    if action=='break' and t>=1:
        q=min(1,(t-1)/1.3)
        p.dot(230+200*q,454-68*sin(pi*q),17,RED,INK)
    if f:
        for i in range(4):
            x=416+40*sin(16*t+i)
            p.line((x,478+i*27,x+74,478+i*27),WHITE,3)

def actor(p,name,x,y,k,t,action,active,open_mouth,pose=None,profile=None):
    rex=name=='Rex'
    girl=name=='Bella'
    color=(profile or {}).get('color',RED if rex else '#00846A' if girl else BLUE)
    run=rex and action in ['alarm','fast','break','help','pull']
    if action=='pull' and t>3.8:run=False
    flex=rex and action=='flex'
    lift=name=='Milo' and action=='lift'
    panic=run or lift or pose=='panic'
    step=sin(t*16) if run else 0
    bob=abs(step)*14 if run else sin(t*4)*3 if active else sin(t*3)
    p.dot(x,y+1,62*k,'#203246',ry=9*k)
    base=y-k*(98+bob-(16 if lift else 0))
    def at(a,b):return x+a*k,base+b*k
    def rod(a,b,w=9,c=INK):
        u,v=at(*a),at(*b)
        p.line((*u,*v),c,w*k)
        for j in (u,v):p.dot(*j,w*k/2,c)
    def disc(a,b,r,c,border=INK,w=3):p.dot(*at(a,b),r*k,c,border,w)
    for side in (-1,1):
        swing=side*step
        knee=(side*(29 if lift else 16)-42*swing,45-33*max(0,swing))
        foot=(side*32-41*swing,(y-base)/k-9-42*max(0,-swing))
        rod((side*10,0),knee,11)
        rod(knee,foot,10)
        fx,fy=at(*foot)
        p.box((fx-20*k,fy-8*k,fx+15*k,fy+7*k),WHITE,INK,3,6)
    if girl:disc(43,-154,28,color)
    # Vest silhouette, shirt stripe and coach whistle
    w=38 if rex else 27
    p.box((*at(-w,-87),*at(w,4)),color,INK,4,12)
    rod((-w+6,-12),(w-6,-12),5,WHITE)
    if girl:
        rod((-15,-78),(0,-42),3,WHITE);rod((15,-78),(0,-42),3,WHITE)
        disc(0,-41,7,GOLD)
    else:p.text(*at(0,-47),'R' if rex else 'M' if name=='Milo' else name[:1],int(k*29),WHITE)
    for side in (-1,1):
        elbow=(side*(w+19),-39)
        hand=(side*(w+19),-7+sin(t*5)*5)
        if run:
            elbow=(side*(w+17),-40-side*step*21)
            hand=(side*(w+39),-63-side*step*35)
        elif flex or lift or pose=='flex':
            elbow=(side*(w+22),-62)
            hand=(side*(w+36),-108+sin(t*14)*(4 if lift else 1))
        elif (side==1 and name=='Milo' and action in ['pull','pass','tag','stamp']) or (side==-1 and (girl or action=='button' and rex)):
            hand=(side*91,-79+sin(t*6)*5)
            elbow=(side*56,-56)
        elif active and side==1:
            hand=(side*(w+36),-63+sin(t*6)*8)
        rod((side*w*.83,-73),elbow,18 if rex else 9)
        rod(elbow,hand,15 if rex else 9)
        disc(*hand,10,WHITE)
        if action=='admit' and rex and side==1:disc(*hand,10,RED)
    if lift or (girl and action=='warn'):
        h=-108+sin(t*14)*4 if lift else -79
        rod((-98,h),(98,h),8)
        rod((-95,h-1),(95,h-1),3,'#C8DDE7')
        for i in range(3):disc(-59+i*19,h+6,7,None,2)
    if action in ['pass','stamp'] and name=='Milo':
        a,b=at(80,-85)
        p.box((a-44,b-23,a+44,b+24),MINT if action=='stamp' else GOLD,INK,3,4)
        p.text(a,b,'PASS' if action=='stamp' else 'TRIAL',18)
    if action=='pull' and name=='Milo':
        rod((91,-79),(58,-33),3,RED);disc(91,-79,8,RED)
    # Eyebrows, eye line and syllable-driven mouth
    disc(0,-136,53,WHITE,INK,5)
    if rex:
        rod((-48,-161),(48,-161),15,color)
        rod((41,-160),(69,-174),9,color)
    elif girl:
        p.arc(*at(0,-136),47*k,192,346,color,max(4,int(19*k)))
    else:
        p.arc(*at(0,-137),50*k,198,345,color,max(4,int(23*k)))
        rod((-52,-155),(70,-155),11,color)
        disc(0,-191,6,color)
    for s in (-1,1):
        a=17*s
        if (int(30*t)+len(name)*7)%104<3:
            rod((a-6,-133),(a+6,-133),3)
        else:
            if panic:disc(a,-131,11,WHITE,INK,2)
            disc(a,-132,4,INK,None)
        rod((a-8,-146+(4*s if panic else 0)),(a+7,-146-(4*s if panic else 0)),3)
    if open_mouth:p.dot(*at(0,-110),11*k,INK,ry=9*k)
    elif panic or girl: rod((-10,-111),(10,-111),4)
    else:p.arc(*at(0,-119),15*k,16,165,INK,max(2,int(4*k)))

def frame(b,s,t,words,speaking,scale=1,wide=False):
    p=Stage(scale)
    a=s['action']
    if b['renderer']=='gym':
        gym(p,s['background'],b)
        p.text(270,164,s['on_screen_text'].upper(),42,INK,486)
        if a in ['alarm','button','fast','break','help','pull']:
            runner(p,t,a!='pull' or t<3.8,a)
        names=s['characters']
        spots={1:[338],2:[143,401],3:[93,274,451]}[len(names)]
        for name,x in zip(names,spots):
            treadmill=s['background']=='cardio' and name=='Rex'
            if treadmill:x=352+14*sin(t*4)
            elif s['background']=='cardio':x=79
            k=(1.25 if s['camera']=='close' else 1.14 if s['camera']=='medium' else 1)
            k*=1.25 if name=='Rex' else 1.07 if name=='Bella' else 1
            if treadmill:k=min(k,1.29)
            elif s['background']=='cardio':k=.94
            if len(names)==3:k*=.78
            active=name==s['speaker']
            actor(p,name,x,621 if treadmill else 655,k,t,a,active,active and speaking,profile=b['cast'][name])
        if a=='pull':
            p.line((162,492,192-28*min(1,t/3.8),454),RED,4)
            p.dot(164,492,9,GOLD,INK,2)
        if a=='rule':
            p.box((131,234,410,294),GOLD,INK,4,8)
            p.text(270,265,'1. BREAK IT = BANNED',22)
        if b.get('episode')==1 and a=='tag' and t>s['duration_s']-.85:
            p.box((0,0,540,960),INK)
            p.text(270,438,'NEXT  /  EP 02',32,MINT)
            p.text(270,504,'LEG DAY',67,GOLD)
            return p.im
    else:
        p.box((0,0,540,960),INK)
        p.text(270,125,s['on_screen_text'],40,GOLD)
        if s.get('_image'):
            plate=ImageOps.contain(loaded(s['_image']),p.pts((506,435)))
            p.im.paste(plate,p.pts((270-plate.width/(2*scale),430-plate.height/(2*scale))),plate)
        else:
            for i,name in enumerate(s['characters']):
                x=540*(i+1)/(len(s['characters'])+1)
                actor(p,name,x,590,1.45 if len(s['characters'])<3 else 1,t,a,name==s['speaker'],speaking and name==s['speaker'],profile=b['cast'][name])
    if words:
        fb=b.get('target')=='facebook_reels'
        p.box((22,715,518,793),INK,WHITE if fb else None,2,14)
        p.text(270,755,words.upper(),38 if fb else 32,WHITE if fb else GOLD,463)
    if b['renderer']=='gym':
        p.line((35,849,505,849),'#70839B',4)
        p.line((35,849,35+470*t/s['duration_s'],849),GOLD,4)
        p.text(270,886,'GYM BROS STICK   /   '+b['topic'].upper(),15,WHITE)
    if wide:
        canvas=Image.new('RGB',(960*scale,540*scale),INK)
        if s.get('_image'):
            art=ImageOps.contain(loaded(s['_image']),p.pts((550,464)))
            canvas.paste(art,p.pts((30,40)),art)
        else:
            canvas.paste(p.im.crop(p.pts((0,180,540,700))),p.pts((20,0)))
        d=ImageDraw.Draw(canvas)
        for j,text in enumerate([s['on_screen_text'],words]):
            n=32*scale
            while n>8 and font(n).getlength(text)>350*scale:n-=1
            d.text(p.pts((755,215+95*j)),text,font=font(n),fill=GOLD if j==0 else WHITE,anchor='mm')
        return canvas
    return p.im

@lru_cache(12)
def loaded(path):
    return Image.open(path).convert('RGBA')

