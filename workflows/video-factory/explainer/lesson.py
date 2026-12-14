"""Compose topic-specific G-Edge lessons using the original market-structure artwork and motion."""
from functools import lru_cache
import math
import sys
from PIL import Image, ImageDraw, ImageOps
from .reels import ROOT
from .media import paragraph

sys.path.insert(0, str(ROOT / "assets/projects/video/market-structure-75"))
from render import sprite, text, font, GREEN, RED, GOLD, WHITE, BG, MUTED
from chart_panel import candles, render_bars

@lru_cache(maxsize=16)
def picture(path, w, h):
    with Image.open(path) as src:
        return ImageOps.contain(ImageOps.exif_transpose(src).convert("RGBA"),(w,h))

def scene_plate(job, cue, tall):
    im=Image.new("RGB",(1080,1920) if tall else (1920,1080),BG)
    d=ImageDraw.Draw(im)
    x,y=(72,165) if tall else (76,68)
    for j,h in enumerate((12,20,14)):
        cx=x+17*j
        d.line((cx,y-h-7,cx,y+h+7),fill=GREEN,width=3)
        d.rounded_rectangle((cx-5,y-h,cx+5,y+h),radius=2,fill=GREEN)
    text(d,x+62,y-20,"G-EDGE",46 if tall else 38,WHITE,"bold")
    text(d,895 if tall else 1845,y-6,"CHART LESSONS",28,MUTED,"mono","rt")
    d.line((65,232 if tall else 128,1006 if tall else 1848,232 if tall else 128),fill="#314045",width=2)
    x,y=(64,272) if tall else (70,189)
    text(d,x,y,cue.get("chapter","CHART LESSON").upper(),30,GOLD if cue.get("pose")=="think" else GREEN,"mono")
    paragraph(d,cue["title"],(x,y+59,840 if tall else 565,205 if tall else 350),86,44,WHITE,True)
    panel=(42,568,1018,1195) if tall else (685,170,1848,850)
    x,y,r,b=panel
    d.rounded_rectangle(panel,radius=26,fill="#10191e",outline="#354247",width=2)
    text(d,x+33,y+39,cue.get("chartTitle","Read the chart"),33,WHITE,"semi")
    text(d,r-38,y+46,"SUPPLIED ASSET" if "image" in cue else "EXAMPLE",24,MUTED,"mono","rt")
    d.line((x+32,y+91,r-32,y+91),fill="#2e3b41",width=2)
    for j in range(1,9):
        xx=x+j*(r-x)/9
        d.line((xx,y+116,xx,b-34),fill="#1b292f",width=2)
    for j in range(6):
        yy=y+126+j*(b-y-176)/5
        d.line((x+30,yy,r-30,yy),fill="#233137",width=2)
    if "image" in cue:
        pic=picture(job/cue["image"],r-x-84,b-y-141)
        pos=((x+r-pic.width)//2,(y+96+b-pic.height)//2)
        im.paste(pic,pos,pic)
    return im,panel

def chart(d,cue,panel,t,job):
    x,y,r,b=panel
    if "image" in cue:
        if "mark" in cue and t>=cue.get("markAt",0.25):
            pic=picture(job/cue["image"],r-x-84,b-y-141)
            a,c=cue["mark"]
            if not (0<=a<=1 and 0<=c<=1): raise ValueError("Invalid image mark")
            px=(x+r-pic.width)//2+a*pic.width
            py=(y+96+b-pic.height)//2+c*pic.height
            radius=22+int(3*math.sin(5*t))
            d.ellipse((px-radius,py-radius,px+radius,py+radius),outline=GOLD,width=5)
        return
    bars=cue.get("bars")
    if bars is None and "points" in cue:
        pts=cue["points"]
        lo=min(pts)
        span=max(pts)-lo or 1
        norm=tuple(95+30*(p-lo)/span for p in pts)
        bars=[tuple(lo+(p-95)*span/30 for p in bar) for bar in candles(norm)]
    if not bars:
        paragraph(d,cue.get("takeaway",cue["title"]),(x+70,y+160,r-x-155,b-y-225),67,36,GREEN,True)
        return
    low=min(v[2] for v in bars); high=max(v[1] for v in bars)
    def xx(i): return round(x+120+i*(r-x-265)/max(1,len(bars)-1))
    def yy(v): return round(b-111-(v-low)*(b-y-312)/(high-low or 1))
    n=len(bars)
    count=min(n,n*max(0.015,t/1.65)) if cue.get("grow",False) else n
    if "zone" in cue:
        a,c=sorted(yy(v) for v in cue["zone"])
        end=xx(0)+round((r-75-xx(0))*min(1,t/0.65))
        d.rectangle((xx(0),a,end,c),fill="#21463e")
        for v in (a,c): d.line((xx(0),v,end,v),fill=GREEN,width=3)
    render_bars(d,bars,xx,yy,count,max(3,min(44,round((r-x-265)/max(1,n-1)*0.28))))
    pin=cue.get("pin")
    if pin is None and "highlight" in cue and "points" in cue:
        j=cue["highlight"]; pts=cue["points"]
        pin=[j*6,pts[j],str(pts[j]),"above" if pts[j]>pts[j-1 if j else 1] else "below"]
    if pin and count>=pin[0]+1 and t>=cue.get("markAt",0.2):
        idx,val,label,side=pin
        px,py=xx(idx),yy(val)
        w=font(32,"bold").getlength(label)/2+12
        cx=max(x+w+8,min(r-w-15,px))
        cy=py+(-49 if side=="above" else 49)
        d.line((px,py,cx,cy),fill=GOLD,width=3)
        d.ellipse((px-5,py-5,px+5,py+5),fill=GOLD)
        d.rounded_rectangle((cx-w,cy-22,cx+w,cy+22),radius=8,fill="#162329",outline=GOLD,width=2)
        text(d,cx,cy,label,32,GOLD,"bold","mm")

def compose(job,cue,tall,base,panel,t,absolute,level,caption,progress):
    im=base.copy()
    d=ImageDraw.Draw(im)
    chart(d,cue,panel,t,job)
    tick=round(absolute*30)
    pose=cue.get("pose","explain")
    if cue.get("closing"): pose="welcome" if t<1.84 else "review"
    face="blink" if tick%113 in (39,40,41) else ("talk" if level>.015 and tick%7<5 else "neutral")
    teacher=sprite(pose,face,273 if tall else 325)
    cx,feet=(164,1515) if tall else (233,848)
    d.ellipse((cx-teacher.width*.35,feet-7,cx+teacher.width*.35,feet+4),fill="#19292c")
    im.paste(teacher,(cx-teacher.width//2,feet-teacher.height+round(2*math.sin(2.6*absolute))),teacher)
    if caption:
        box=(315,1292,585,245) if tall else (95,915,1730,104)
        paragraph(d,caption,box,49 if tall else 44,32,WHITE,True)
    x,y,w=(65,1575,822) if tall else (72,1033,1776)
    d.rectangle((x,y,x+w,y+5),fill="#2d3a3f")
    d.rectangle((x,y,x+int(w*progress),y+5),fill=GREEN)
    return im
