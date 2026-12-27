"""Three visual treatments for the same captioned, timed cut. No edit decisions here."""
from functools import lru_cache
from math import sin, pi
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .runtime_paths import font_path

STYLES = ("captions-cut","words-behind-person","live-edit-five-cursors")
PALETTE = ("#ffcc60","#59e2c8","#ff8585","#87c5ff","#d6a7ff")
PAPER = "#fff9ef"
INK = "#171417"


def definitions(cut_hash, track_hash, captions):
    # A cue reference, never a copy of a timing range or an editable caption.
    for style in STYLES:
        spec = dict(style=style, version=1, timeline_sha256=cut_hash, track_sha256=track_hash)
        if style==STYLES[1]:
            spec["emphasis"]={str(c["id"]):max(range(len(c["text"].split())),
                key=lambda i:len(c["text"].split()[i].strip(".,?!"))) for c in captions}
        if style==STYLES[2]:
            spec["cursors"]=[dict(id=i+1, color=color) for i,color in enumerate(PALETTE)]
        yield spec


@lru_cache(96)
def _font(size):
    return ImageFont.truetype(str(font_path()),size)


@lru_cache(32)
def _shade(height, top, bottom):
    # Fade only the margin of the source image into an ink-colored caption area.
    values = []
    for y in range(height):
        t = min(1., max(0., min((y-top)/(.12*height), (bottom-y)/(.16*height))))
        values.append(round(255*t*t*(3-2*t)))
    m=Image.new("L",(1,height))
    m.putdata(values)
    return m


def picture(image, spec, pos, size):
    w,h = size
    cw,ch = spec["canvas"]
    left,top,right,bottom = pos["crop"]
    dx,dy=pos["offset"]
    a=spec["anchors"][pos["anchor"]]
    zoom=w/(right-left)
    height=round((bottom-top)*zoom)
    y=round(max(0,min(.12*h-(a["box"][1]-top)*zoom,h*.85-height)))
    box=(left*image.width/cw,top*image.height/ch,right*image.width/cw,bottom*image.height/ch)
    resized=image.resize((w,height),Image.Resampling.BICUBIC,box=box)
    canvas=Image.new("RGB",size,INK)
    canvas.paste(resized,(0,y))
    mask=Image.new("L",size)
    outline=[(round((u+dx-left)*zoom),round(y+(v+dy-top)*zoom)) for u,v in a["outline"]]
    ImageDraw.Draw(mask).polygon(outline,fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(max(.5,w/900)))
    shade=_shade(h,y,y+height).resize(size)
    base=Image.composite(canvas,Image.new("RGB",size,INK),shade)
    return base,mask


@lru_cache(512)
def _layout(text,w):
    words=text.split()
    for size in range(round(w*.074),max(6,round(w*.035)),-1):
        font=_font(size)
        if font.getlength(text)<=w*.87:
            return size,(text,)
        options=[(" ".join(words[:i])," ".join(words[i:])) for i in range(1,len(words))]
        options=[p for p in options if max(map(font.getlength,p))<=w*.87]
        if options:
            return size,min(options,key=lambda p:abs(font.getlength(p[0])-font.getlength(p[1])))
    raise ValueError("Caption needs a shorter correction")


def caption(draw,row,w,h,highlight):
    size,lines=_layout(row["text"],w)
    font=_font(size)
    for j,line in enumerate(lines):
        y=round(.852*h + (j-(len(lines)-1)/2)*size*1.22)
        draw.text((w//2,y),line,anchor="mm",font=font,fill=highlight if j==len(lines)-1 else PAPER,
                  stroke_width=max(1,w//500),stroke_fill=INK)


def behind(base,mask,word):
    w,h=base.size
    text=re.sub(r"[^\w'-]","",word).upper()
    if not text:
        return
    font=_font(round(w*.22))
    a,b,c,d=font.getbbox(text)
    ink=Image.new("L",(max(c-a,1),max(d-b,1)))
    ImageDraw.Draw(ink).text((-a,-b),text,fill=255,font=font)
    height=round(h*.105)
    width=min(round(w*.91),round(ink.width*height/ink.height))
    ink=ink.resize((width,height),Image.Resampling.LANCZOS)
    offset=((w-width)//2,round(h*.045))
    field=Image.new("L",(w,h))
    field.paste(ink,offset)
    # The tracked silhouette occludes type. The source pixels under it remain unchanged.
    field.paste(0,(0,0,w,h),mask)
    base.paste(PALETTE[0],(0,0,w,h),field)


def cursors(draw,frame,w,h,heads):
    # Independent easing and click cycles. Leave the eye line and subtitle area clear.
    targets=((.08,.26),(.80,.19),(.10,.63),(.81,.59),(.44,.71))
    for i,(head,(cx,cy)) in enumerate(zip(heads,targets,strict=True)):
        t=((frame+i*11)%81)/81
        ease=.5-.5*sin(2*pi*t+pi/2)
        x=round((cx+.095*ease)*w)
        y=round((cy+.053*sin(2*pi*t))*h)
        k=w/540
        color=head["color"]
        radius=round((12+26*(t-.43)/.18)*k)
        if .43<t<.61:
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=color,width=max(1,round(2*k)))
        points=[(x+round(u*k),y+round(v*k)) for u,v in [(0,0),(8,28),(14,19),(26,16)]]
        draw.polygon(points,color,outline=INK,width=max(1,round(2*k)))
        x=min(x+round(14*k),round(w-72*k))
        y+=round(25*k)
        draw.rounded_rectangle((x,y,x+round(60*k),y+round(25*k)),radius=round(7*k),fill=color)
        draw.text((x+round(30*k),y+round(12*k)),f"AI {head['id']}",anchor="mm",
                  fill=INK,font=_font(round(15*k)))


def composite(base,mask,look,row,frame,total):
    result=base.copy()
    w,h=base.size
    style=look["style"]
    draw=ImageDraw.Draw(result)
    if style==STYLES[1] and row:
        words=row["text"].split()
        behind(result,mask,words[look["emphasis"][str(row["id"])]])
    elif style==STYLES[2]:
        cursors(draw,frame,w,h,look["cursors"])
    elif style not in STYLES:
        raise ValueError("Unknown look")
    if row:
        accent=PALETTE[0] if style!=STYLES[2] else PALETTE[(row["id"]-1)%5]
        caption(draw,row,w,h,accent)
    y=round(h*.941)
    draw.line((.09*w,y,.91*w,y),fill="#564d48",width=max(1,w//180))
    draw.line((.09*w,y,(.09+.82*(frame+1)/total)*w,y),fill=PALETTE[0],width=max(1,w//180))
    return result
