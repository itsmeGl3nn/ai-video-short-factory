"""Create an offline, seekable G-Edge picture track. The factory muxes audio separately."""
from html import escape
import json
import re
from pathlib import Path
from string import Template
from workflows.core.talking_explainer import captions
from workflows.core import stickman


def validate_illustrations(spec):
    scenes = [s for s in spec["scenes"] if "stickman" in s]
    if bool(scenes) != (39 in spec.get("styleIds", [])):
        raise ValueError("Use style 39 together with at least one stickman scene.")
    for scene in scenes:
        if scene["stickman"] not in stickman.ACTIONS:
            raise ValueError("Choose a stickman action from " + ", ".join(stickman.ACTIONS))
        if any(key in scene for key in ("image", "points", "takeaway")):
            raise ValueError("Give the stickman a separate scene from images, points or takeaways.")


def compose(folder: Path, scenes: list, fps: int, tall: bool) -> None:
    """Write index.html alongside GSAP, Geist and the fitted presenter images."""
    width, height = (1080, 1920) if tall else (1920, 1080)
    lesson = []
    marked = set()
    previous = None
    for scene in scenes:
        points = scene.get("points") or []
        if points != previous:
            marked.clear()
        title = scene["title"].strip()
        focus = scene.get("focus")
        if not focus:
            if re.search(r"\bpeaks?\b", title, re.I):
                focus = "peak"
            elif re.search(r"\bdips?\b", title, re.I):
                focus = "dip"
        sprite = scene["sprite"]
        if len(points) == 1:
            raise ValueError("A price path needs at least two points")
        if not scene.get("words") or not sprite["frames"]:
            raise ValueError("Missing word or presenter timings")
        lesson.append(dict(
            title=title, text=scene["text"], points=points, start=scene["start"],
            stickman=scene.get("stickman"),
            end=scene["end"], words=scene["words"], sprite=sprite, focus=focus,
            groups=captions(scene["words"], 31 if tall else 50),
            marked=sorted(marked), same=points == previous,
            takeaway=scene.get("takeaway") or scene["text"],
            chartTitle=scene.get("chartTitle") or "Illustrative chart", image=scene.get("image"),
        ))
        if focus in ("peak", "dip"):
            marked.add(focus)
        previous = points
    data = json.dumps(lesson, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    content = _PAGE.substitute(
        width=width, height=height, fps=fps, duration=lesson[-1]["end"],
        layout="tall" if tall else "wide", data=data,
        rig=stickman.RIG.read_text(encoding="utf8") if any(s["stickman"] for s in lesson) else "",
        name=escape(lesson[0]["title"]),
    )
    (Path(folder) / "index.html").write_text(content, encoding="utf-8")


_PAGE = Template(r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G-Edge · $name</title>
<script src="gsap.min.js"></script>
<style>
@font-face{font-family:Geist;src:url("geist-var.woff2") format("woff2");font-weight:100 900;font-display:block}
*{box-sizing:border-box}
html,body{margin:0;background:#0a151b}
#main,#lesson{position:relative;width:${width}px;height:${height}px;overflow:hidden}
#lesson{
  --mint:#71efbd;--gold:#ffcc75;--paper:#f2f7ee;--quiet:#aec3c5;
  background:radial-gradient(ellipse at 74% 54%,#163338 0%,transparent 60%),
             linear-gradient(145deg,#10262d 0%,#0c1a21 42%,#09131a 100%);
  font:550 30px Geist,sans-serif;color:var(--paper);font-variant-numeric:tabular-nums;
}
#lesson.tall{background:radial-gradient(ellipse at 54% 44%,#163338,transparent 59%),linear-gradient(#10262d,#09131a)}
header,#title,#chart,#teacher,#captions,#progress{position:absolute}
header{inset:56px 100px auto;height:68px;display:flex;align-items:center}
.wordmark{display:flex;align-items:center;gap:15px;font-size:43px;font-weight:815;letter-spacing:-1.6px}
.category{padding-left:30px;margin-left:30px;border-left:2px solid #3c5658;line-height:30px;
          font-size:28px;font-weight:580;letter-spacing:2.6px;color:var(--quiet);text-transform:uppercase}
#ordinal{margin-left:auto;font-size:29px;font-weight:560;letter-spacing:1.4px;color:var(--quiet)}
#ordinal b{color:var(--mint);font-weight:780}
.tall header{inset:150px 110px auto}
#title{left:101px;top:137px;width:580px;height:326px;display:flex;align-items:center;margin:0;
       line-height:.99;font-weight:740;letter-spacing:-.065em;text-wrap:balance;overflow-wrap:anywhere}
.tall #title{top:253px;left:95px;width:890px;height:190px;justify-content:center;text-align:center}
#title>div{letter-spacing:-.055em;min-width:0}
.accent{color:var(--mint);position:relative}
.accent svg{position:absolute;left:1%;bottom:-.09em;width:101%;height:.16em;overflow:visible}
#chart{left:692px;top:170px;width:1136px;height:652px;transform-origin:center}
.tall #chart{left:51px;top:490px;width:946px;height:562px}
#chart>div,#chart>svg{position:absolute;inset:0;width:100%;height:100%}
#chart img{width:100%;height:100%;object-fit:contain}
#chart text{font-family:Geist,sans-serif}
.take{display:flex;align-items:center;padding:0 8%;line-height:1.1;letter-spacing:-.045em;
      overflow-wrap:anywhere;text-wrap:balance;font-weight:630;color:var(--mint)}
#teacher{left:100px;top:476px;width:510px;height:382px}
.tall #teacher{left:255px;top:1050px;width:500px;height:382px}
#halo{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:330px;height:330px;
      border-radius:50%;background:radial-gradient(circle,#285452 0%,#1b403f 74%);border:2px solid #35605b}
#halo:after{content:"";position:absolute;inset:0;border-radius:50%;
           background:radial-gradient(circle,#68877d 1.45px,transparent 1.8px) center/16px 16px;opacity:.48}
#teacher:after{position:absolute;content:"";bottom:-6px;left:21%;width:58%;height:18px;border-radius:50%;background:#071316}
#figure,#figure div,#figure img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;object-position:center bottom}
#figure{transform-origin:50% 100%;z-index:1}
#captions{inset:898px 120px auto;height:99px;display:flex;align-items:center;justify-content:center;text-align:center}
.tall #captions{inset:1465px 150px auto 88px;height:156px}
#caption{font-weight:625;line-height:1.18;letter-spacing:-.025em;text-wrap:balance;overflow-wrap:anywhere}
#caption span{border-radius:.18em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
#caption .spoken{color:var(--mint);background:#1c4140;box-shadow:.07em 0 #1c4140,-.07em 0 #1c4140}
#progress{inset:auto 100px 42px;height:5px;background:#2a4249}
#progress i{display:block;height:100%;width:100%;background:var(--mint);transform-origin:left}
.tall #progress{inset:1677px 126px auto 92px}
</style>
</head>
<body>
<main id="main" data-composition-id="main" data-start="0" data-duration="$duration"
      data-width="$width" data-height="$height" data-fps="$fps">
  <div id="lesson" class="clip $layout" data-start="0" data-duration="$duration" data-track-index="0">
    <header>
      <div class="wordmark">
        <svg width="51" height="50" viewBox="0 0 51 50" aria-hidden="true" fill="#71efbd">
          <path d="M8 19v27M25 4v40M42 0v27" stroke="#71efbd" stroke-width="3"/>
          <rect x="3" y="24" width="10" height="16" rx="2"/><rect x="20" y="11" width="10" height="26" rx="2"/>
          <rect x="37" y="5" width="10" height="16" rx="2"/>
        </svg>G-EDGE
      </div>
      <div class="category">Chart lessons</div>
      <div id="ordinal"></div>
    </header>
    <h1 id="title"></h1>
    <div id="chart"></div>
    <div id="teacher" role="img" aria-label="G-Edge trading teacher">
      <div id="halo"></div><div id="figure" data-layout-allow-overlap></div>
    </div>
    <div id="captions"><div id="caption"></div></div>
    <div id="progress" aria-hidden="true"><i></i></div>
  </div>
</main>
<script>
(() => {
  "use strict";
  $rig
  const scenes=$data;
  const fps=$fps, total=$duration, tall=$height > $width;
  const byId=id=>document.getElementById(id);
  const title=byId("title"), chart=byId("chart"), figure=byId("figure"), caption=byId("caption");
  const green="#71efbd", gold="#ffcc75", muted="#aec3c5";
  const clamp=v=>Math.min(1,Math.max(0,v));
  const ease=v=>1-(1-clamp(v))**3;
  const num=i=>String(i).padStart(2,"0");
  function fit(node,box,max,spare=0){
    let size=max;
    node.style.fontSize=size+"px";
    while(size>18 && (node.offsetHeight>box.clientHeight-spare || node.scrollWidth>box.clientWidth)){
      size-=2;node.style.fontSize=size+"px";
    }
    if(node.offsetHeight>box.clientHeight || node.scrollWidth>box.clientWidth)throw Error("Text overflow: "+box.id);
  }
  function layer(host,path){
    const img=document.createElement("img");
    img.src=path;img.alt="";img.style.visibility="hidden";
    host.append(img);return img;
  }
  const poses=new Map();
  for(const scene of scenes){
    const s=scene.sprite;
    if(scene.image){
      const image=document.createElement("img");
      image.src=scene.image;image.alt=scene.title;scene.picture=image;
    }
    if(!poses.has(s.base)){
      const host=document.createElement("div");
      figure.append(host);
      const heads=[layer(host,s.base),layer(host,s.blink)];
      const mouths=Object.fromEntries(Object.entries(s.mouths).map(([key,path])=>[key,layer(host,path)]));
      poses.set(s.base,{heads,mouths});
    }
  }
  function drawTeacher(scene,localFrame,t){
    const s=scene.sprite, pose=poses.get(s.base);
    const mouth=s.frames[localFrame] || "closed";
    const blink=s.blinks && s.blinks[localFrame] ? 1:0;
    for(const p of poses.values()){
      p.heads.forEach((img,i)=>img.style.visibility=p===pose && i===blink?"visible":"hidden");
      for(const [key,img] of Object.entries(p.mouths))
        img.style.visibility=p===pose && key===mouth?"visible":"hidden";
    }
    const enter=1-ease((t-scene.start)/.34);
    figure.style.transform="translateY("+(enter*11+3*Math.sin(2.7*t)-5*(s.accent[localFrame]||0))+"px) scale("+(1+.007*Math.sin(t*2.7)-.027*enter)+")";
  }
  function heading(scene){
    const words=scene.title.split(/\s+/);
    const line=document.createElement("div");
    const accent=document.createElement("span");
    accent.className="accent";
    accent.textContent=words.pop();
    const color=scene.focus==="dip"?gold:green;
    accent.style.color=color;
    if(scene.title.length<28){
      accent.insertAdjacentHTML("beforeend",'<svg viewBox="0 0 300 21" preserveAspectRatio="none" aria-hidden="true">'+
        '<path d="M3 17 Q126 0 297 10" fill="none" stroke="'+color+'" stroke-linecap="round" stroke-width="6" pathLength="1" stroke-dasharray="1"/></svg>');
    }
    if(words.length){
      line.append(words.join(" "));
      line.append(!tall && scene.title.length<=20?document.createElement("br"):" ");
    }
    line.append(accent);
    title.replaceChildren(line);
    fit(line,title,tall?104:122,tall?27:69);
    return line;
  }
  function makeChart(scene){
    if(scene.stickman){
      const canvas=document.createElement("canvas");
      canvas.width=1100;canvas.height=640;
      canvas.style.cssText="width:100%;height:100%;object-fit:contain";
      canvas.setAttribute("aria-label",scene.title);
      chart.replaceChildren(canvas);
      const c=canvas.getContext("2d"), duration=scene.end-scene.start;
      return local=>{
        c.clearRect(0,0,1100,640);
        c.save();
        c.beginPath();c.roundRect(10,10,1080,620,48);c.clip();
        c.fillStyle="#f9e7c1";c.fillRect(0,0,1100,640);
        c.fillStyle="#89cdb1";c.fillRect(0,554,1100,86);
        const scale=1.02+.06*local/duration;
        const travel=stickMotion(scene.stickman,local).distance;
        c.fillStyle="#448e7b";
        for(let x=-(travel*scale)%140;x<1100;x+=140)c.fillRect(x,591,62,4);
        c.translate(550,590);c.scale(scale,scale);
        drawStickman(c,scene.stickman,local,duration);
        c.restore();
      };
    }
    if(scene.picture){
      chart.replaceChildren(scene.picture);
      return local=>scene.picture.style.transform="scale("+(.97+.03*ease(local/(scene.end-scene.start)))+")";
    }
    const vals=scene.points;
    if(!vals.length){
      const wrap=document.createElement("div"), line=document.createElement("span");
      wrap.className="take";line.textContent=scene.takeaway;
      wrap.append(line);chart.replaceChildren(wrap);fit(line,wrap,79);
      return local=>line.style.transform="translateY("+((1-ease(local/.45))*22)+"px)";
    }
    const W=1100,H=640,L=76,R=1035,T=116,B=495;
    const high=Math.max(...vals), low=Math.min(...vals);
    const pts=vals.map((v,i)=>[L+(R-L)*i/(vals.length-1),high===low?(T+B)/2:B-(v-low)/(high-low)*(B-T)]);
    const points=pts.map(p=>p.join(",")).join(" ");
    const ns="http://www.w3.org/2000/svg";
    function el(parent,name,attrs,text){
      const n=document.createElementNS(ns,name);
      for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
      if(text)n.textContent=text;
      parent.append(n);return n;
    }
    const svg=el(chart,"svg",{viewBox:"0 0 "+W+" "+H,role:"img","aria-label":scene.chartTitle});
    chart.replaceChildren(svg);
    const defs=el(svg,"defs",{});
    const shade=el(defs,"linearGradient",{id:"wash",x1:"0",x2:"0",y1:"0",y2:"1"});
    el(shade,"stop",{offset:"0%","stop-color":green,"stop-opacity":.19});
    el(shade,"stop",{offset:"100%","stop-color":green,"stop-opacity":.005});
    const rule=(x1,y1,x2,y2,stroke,width=2,dash="")=>el(svg,"line",{x1,y1,x2,y2,stroke,"stroke-width":width,"stroke-dasharray":dash||"none"});
    const label=(host,x,y,text,fill,sz=29,anchor="middle",weight=620)=>el(host,"text",{x,y,fill,"font-size":sz,"text-anchor":anchor,"font-weight":weight},text);
    for(let i=0;i<9;i++)rule(64+i*124,72,64+i*124,553,"#2d4a4e",1.75,"4 8");
    for(let i=0;i<5;i++)rule(55,104+i*90,1060,104+i*90,"#305056",1.75,"4 8");
    const name=label(svg,54,38,scene.chartTitle,muted,34,"start",580);
    if(name.getComputedTextLength()>995)name.setAttribute("font-size",34*995/name.getComputedTextLength());
    label(svg,1051,611,"Time",muted,34,"end",545);
    rule(56,553,1058,553,"#577579",2.5);
    el(svg,"path",{d:"M1044 543 L1061 553 L1044 563",fill:"none",stroke:"#577579","stroke-width":3.5});
    el(svg,"polygon",{points:points+" "+R+",553 "+L+",553",fill:"url(#wash)"});
    const stroke={points,fill:"none","stroke-linejoin":"round","stroke-linecap":"round"};
    el(svg,"polyline",{...stroke,stroke:"#608e8d","stroke-width":8});
    const trace=el(svg,"polyline",{...stroke,stroke:"#d7f5ea","stroke-width":9,pathLength:1,"stroke-dasharray":"1 1"});
    const read=el(svg,"g",{});
    el(read,"circle",{r:28,fill:green,opacity:.20});
    el(read,"circle",{r:13,fill:green,stroke:"#092028","stroke-width":4});
    const pins=[];
    const focus=scene.focus;
    for(let i=1;i<vals.length-1;i++){
      const v=vals[i], a=vals[i-1], b=vals[i+1];
      const type=v>a && v>b?"peak":v<a && v<b?"dip":null;
      if(!type || (type!==focus && !scene.marked.includes(type)))continue;
      const active=type===focus && !scene.marked.includes(type);
      const [x,y]=pts[i],color=type==="peak"?green:gold;
      const sign=type==="peak"?-1:1;
      const anchor=el(svg,"g",{transform:"translate("+x+" "+y+")"});
      const pin=el(anchor,"g",{});
      const halo=el(pin,"circle",{fill:color,r:27,opacity:.2});
      el(pin,"circle",{fill:color,r:15,stroke:"#10242a","stroke-width":5});
      if(vals.length<=13){
        el(pin,"line",{x1:0,y1:sign*20,x2:0,y2:sign*35,stroke:color,"stroke-width":3});
        label(pin,0,sign*60+10,type==="peak"?"Peak":"Dip",color,35,"middle",740);
      }
      pins.push({pin,halo,active});
    }
    const duration=scene.end-scene.start;
    const cue=scene.words.find(w=>/^dot\b/i.test(w.w.trim()));
    const start=Math.min(duration*.7,cue?cue.s-scene.start:duration*.22);
    const spread=Math.min(1.45,Math.max(0,duration-start-.76));
    const count=pins.filter(p=>p.active).length;
    const distance=trace.getTotalLength();
    return local=>{
      const draw=scene.same?1:clamp(local/Math.min(1.55,duration*.61));
      trace.setAttribute("stroke-dashoffset",1-draw);
      const scan=scene.same?clamp(local/Math.max(.1,start-.1)):draw;
      const show=!scene.same || (cue && /left to right/i.test(scene.text));
      read.setAttribute("opacity",show?clamp((1-scan)*7):0);
      const {x,y}=trace.getPointAtLength(distance*scan);
      read.setAttribute("transform","translate("+x+" "+y+")");
      let j=0;
      for(const p of pins){
        const q=p.active?clamp((local-start-spread*j++/Math.max(1,count-1))/.32):1;
        p.pin.setAttribute("transform","scale("+ease(q)+")");
        p.pin.setAttribute("opacity",p.active || !focus?1:.7);
        p.halo.setAttribute("r",26+14*Math.sin(q*Math.PI));
      }
    };
  }
  let current=-1,group=null,line,chartAt;
  function paint(seconds){
    const frame=Math.max(0,Math.min(Math.round(total*fps)-1,Math.floor(seconds*fps+.0005)));
    const t=frame/fps, index=Math.max(0,scenes.findLastIndex(s=>s.start<=t+.00001));
    const scene=scenes[index], local=t-scene.start;
    if(index!==current){
      current=index;
      byId("ordinal").innerHTML="<b>"+num(index+1)+"</b> &nbsp;/&nbsp; "+num(scenes.length);
      line=heading(scene);
      chartAt=makeChart(scene);
    }
    const entry=ease(local/.38);
    line.style.transform="translateY("+((1-entry)*15)+"px)";
    const under=line.querySelector("path");
    if(under)under.setAttribute("stroke-dashoffset",1-ease((local-.08)/.53));
    chartAt(local);
    drawTeacher(scene,Math.max(0,frame-Math.round(scene.start*fps)),t);
    const next=scene.groups.findLast(g=>g[0].s<=t+.01);
    if(next!==group){
      group=next;caption.replaceChildren();
      if(group){
        for(const w of group){
          const token=document.createElement("span");token.textContent=w.w.trim();
          if(caption.childNodes.length)caption.append(" ");
          caption.append(token);
        }
        fit(caption,byId("captions"),tall?59:55);
      }
    }
    if(group){
      caption.style.opacity=index===scenes.length-1?1:clamp((group.at(-1).e+.27-t)/.11);
      group.forEach((w,i)=>caption.children[i].classList.toggle("spoken",t>=w.s && t<w.e));
    }
    byId("progress").firstElementChild.style.transform="scaleX("+((frame+1)/(fps*total))+")";
  }
  let position=0;
  const clock={get seconds(){return position},set seconds(t){position=Number(t);paint(position)}};
  const timeline=gsap.timeline({paused:true});
  timeline.to(clock,{seconds:total,duration:total,ease:"none"},0);
  window.seekLesson=seconds=>{timeline.time(seconds,false)};
  paint(0);
  window.lessonAssetsReady=Promise.all([
    document.fonts.ready,...Array.from(figure.querySelectorAll("img"),img=>img.decode()),
    ...scenes.filter(s=>s.picture).map(s=>s.picture.decode())
  ]).then(()=>{current=-1;group=null;paint(position)});
  window.__timelines=window.__timelines||{};
  window.__timelines["main"]=timeline;
})();
</script>
</body>
</html>
""")
