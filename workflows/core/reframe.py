"""CPU face tracking from marked keyframes. Coordinates use a reference canvas."""
from math import ceil
import numpy as np


def _sums(data, w, h):
    table = np.pad(data.cumsum(0).cumsum(1), ((1,0),(1,0)))
    return table[h:,w:] - table[:-h,w:] - table[h:,:-w] + table[:-h,:-w]


def match(frame, template):
    """Normalized cross-correlation, independent of a constant lighting offset."""
    h,w = template.shape
    if h > frame.shape[0] or w > frame.shape[1]:
        raise ValueError("Template outside frame")
    x = frame.astype(np.float64)
    y = template.astype(np.float64) - template.mean()
    variance = _sums(x*x,w,h) - _sums(x,w,h)**2/(h*w)
    # Only valid windows are read, so the circular FFT needs no outer padding.
    dot = np.fft.irfft2(np.fft.rfft2(x)*np.fft.rfft2(y,s=x.shape,axes=(0,1)).conj(),
                        s=x.shape,axes=(0,1))[:len(x)-h+1,:x.shape[1]-w+1]
    score = dot/np.sqrt(np.maximum(variance,1)*max(1,(y*y).sum()))
    row,col = np.unravel_index(score.argmax(),score.shape)
    return int(col),int(row),min(1.,float(score[row,col]))


def validate(spec, frames):
    width,height = spec["canvas"]
    if not (type(width) is int and type(height) is int and 32<=width<=8192 and 32<=height<=8192):
        raise ValueError("Invalid reference canvas")
    anchors=spec["anchors"]
    last=-1
    if not anchors or anchors[0]["from"]!=0:
        raise ValueError("Mark the first primary face")
    for a in anchors:
        x,y,right,bottom=a["box"]
        top,base=a.get("limits",[0,height])
        if not (type(a["from"]) is int and last < a["from"] < frames and
                0<=x<right<=width and 0<=top<=y<bottom<=base<=height and
                min(right-x,bottom-y)>=12):
            raise ValueError("Check ordered face anchors and usable picture limits")
        if len(a.get("outline",[]))<3 or not all(0<=u<=width and 0<=v<=height for u,v in a["outline"]):
            raise ValueError("Supply a foreground contour in canvas coordinates")
        last=a["from"]


def track(images, spec, count):
    """A new anchor changes the primary subject. Hold the last crop on a weak match."""
    validate(spec,count)
    width,height=spec["canvas"]
    anchors=iter(enumerate(spec["anchors"]))
    upcoming=next(anchors)
    path=[]
    for i,image in enumerate(images):
        if i>=count:
            raise ValueError("Too many source frames")
        h,w=image.shape
        sx,sy=width/w,height/h
        if upcoming and upcoming[1]["from"]==i:
            index,a=upcoming
            x,y,right,bottom=a["box"]
            px,py=round(x/sx),round(y/sy)
            ref=image[py:round(bottom/sy),px:round(right/sx)].copy()
            if min(ref.shape)<4 or ref.std()<4:
                raise ValueError("Use a clear, textured face reference")
            previous=(px,py)
            upcoming=next(anchors,None)
        u,v=previous
        radius=max(8,round(ref.shape[1]*.4))
        left,top=max(0,u-radius),max(0,v-radius)
        region=image[top:v+len(ref)+radius,left:u+ref.shape[1]+radius]
        dx,dy,score=match(region,ref)
        u,v=dx+left,dy+top
        if score<.62:
            u,v,score=match(image,ref)
        if score<.50:
            u,v=previous
        previous=(u,v)
        tx,ty=round((u-px)*sx),round((v-py)*sy)
        ax,ay,bx,by=a["box"]
        top,bottom=a.get("limits",[0,height])
        # Fit the whole head and leave room for the caption band. Reset on a shot cut.
        span=min(width,ceil(max((bx-ax)*1.33,(bottom-top)*.76)))
        start=min(width-span,max(0,round((ax+bx-span)/2+tx)))
        path.append(dict(anchor=index, offset=[tx,ty], score=round(score,4),
                         crop=[start,top,start+span,bottom]))
    if len(path)!=count:
        raise ValueError("Incomplete tracking pass")
    # Average sub-pixel camera motion without easing across a change of speaker.
    lefts=[f["crop"][0] for f in path]
    for i,f in enumerate(path):
        span=f["crop"][2]-f["crop"][0]
        near=[lefts[j] for j in range(max(0,i-4),min(count,i+5))
              if path[j]["anchor"]==f["anchor"] and abs(lefts[j]-lefts[i])<span*.1]
        start=round(sum(near)/len(near),3)
        f["crop"][0],f["crop"][2]=start,start+span
    return path


def coverage(path, labels):
    """Score against separate annotated spans. Never drop missed detections."""
    visible=inside=cursor=0
    for label in labels:
        a,b=label["from"],label["end"]
        if a!=cursor or not a<b<=len(path):
            raise ValueError("Label every frame, including explicit non-visible intervals")
        cursor=b
        if label["box"] is None:
            continue
        x,y,r,s=label["box"]
        if not (0<=x<r and 0<=y<s):
            raise ValueError("Bad evaluation box")
        for f in path[a:b]:
            l,t,right,bottom=f["crop"]
            visible+=1
            inside+=int(l<=x and t<=y and r<=right and s<=bottom)
    if cursor!=len(path) or not visible:
        raise ValueError("Incomplete labels or no visible primary face")
    return dict(inside=inside, visible=visible, ratio=inside/visible,
                weak_matches=sum(f["score"]<.50 for f in path))
