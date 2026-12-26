// A neutral coach demonstrates concepts. The drill paths are illustrative.
const {drawStickman}=require('../../core/stickman.js');
const {makePitch}=require('./football-play.js');
import {tunnelMatch} from './football-tunnel';
export function footballSpeed({beats,words,poster}) {
    const canvas=document.createElement('canvas');
    canvas.width=1080; canvas.height=1920;
    const c=canvas.getContext('2d');
    const ink='#101834', white='#fffbee', gold='#ffdb45', mint='#64ffca', coral='#ff655a';
    const {PI,sin,cos}=Math, tau=2*PI;
    const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>.5-.5*cos(PI*clamp(x));
    c.lineCap=c.lineJoin='round'; c.textBaseline='middle'; c.textAlign='center';
    function box(x,y,w,h,r,color) {
        c.beginPath(); c.roundRect(x,y,w,h,r); c.fillStyle=color; c.fill();
    }
    function dot(x,y,r,color,border=0,stroke=ink) {
        c.beginPath(); c.arc(x,y,r,0,tau); c.fillStyle=color; c.fill();
        if(border){c.strokeStyle=stroke;c.lineWidth=border;c.stroke()}
    }
    function line(points,color,width,dash=[]) {
        c.beginPath(); c.moveTo(...points[0]);
        for (const p of points.slice(1)) c.lineTo(...p);
        c.strokeStyle=color;c.lineWidth=width;c.setLineDash(dash);c.stroke();c.setLineDash([]);
    }
    function arrow(a,b,color,w=16) {
        line([a,b],color,w);
        const rad=Math.atan2(b[1]-a[1],b[0]-a[0]);
        for(const side of [-1,1]){
            const r=rad+side*.68;
            line([b,[b[0]-cos(r)*w*2.25,b[1]-sin(r)*w*2.25]],color,w);
        }
    }
    function text(str,x,y,size,color=white,width=820,edge=0) {
        c.font=size+'px Impact, sans-serif';
        if(edge){c.lineWidth=edge;c.strokeStyle=ink;c.strokeText(str,x,y+7,width);c.strokeText(str,x,y,width)}
        c.fillStyle=color; c.fillText(str,x,y,width);
    }
    function ball(x,y,r,angle) {
        dot(x,y+r*.14,r+4,'#04192755');
        c.save();c.translate(x,y);c.rotate(angle);c.scale(r,r);
        dot(0,0,1,'#cad8ec',.095);
        dot(-.06,-.09,.90,white);
        c.beginPath();c.arc(0,0,.98,0,tau);c.clip();
        for(let i=0;i<5;i++){
            const a=tau*i/5;
            const p=[cos(a)*.39,sin(a)*.39];
            line([p,[cos(a),sin(a)]],ink,.045);
            c.save();c.translate(cos(a)*1.02,sin(a)*1.02);c.rotate(a);
            c.fillStyle=ink;c.fill(new Path2D('M-.33 0 L-.1 -.38 L.31 -.4 L.31 .4 L-.1 .38Z'));c.restore();
        }
        c.beginPath();for(let i=0;i<5;i++)c.lineTo(cos(tau*i/5)*.41,sin(tau*i/5)*.41);
        c.fillStyle=ink;c.fill();c.restore();
    }
    function marker(x,y,r,turn=0) {
        c.save(); c.translate(x,y); c.rotate(turn);
        dot(0,7,r+5,'#071a3455'); dot(0,0,r,coral,7,white);
        line([[-.32*r,.11*r],[0,-.19*r],[.32*r,.11*r]],ink,10);
        c.restore();
    }
    function coach(x,y,s,pose,t,d) {
        c.save();c.translate(x,y);c.scale(s,s);drawStickman(c,pose,t,d);c.restore();
    }
    const bg=document.createElement('canvas');bg.width=1080; bg.height=1920;
    const g=bg.getContext('2d');
    const sky=g.createLinearGradient(0,0,0,1920);
    for(const [p,col] of [[0,'#101530'],[.25,'#253273'],[.46,'#7465dc'],[.73,'#21295c'],[1,'#0b122e']])sky.addColorStop(p,col);
    g.fillStyle=sky;g.fillRect(0,0,1080,1920);
    for(let i=0;i<320;i++){
        g.fillStyle=i%3?'#bfbffd58':'#fff4ab80';
        g.fillRect(i*337%1080,510+i*73%880,7,7);
    }
    for(const side of [-1,1]){
        g.save();g.translate(540+side*478,505);g.rotate(-side*.29);
        g.shadowBlur=23;g.shadowColor='#b3dfff';g.fillStyle=white;
        for(let i=0;i<24;i++)g.fillRect(-128+i%8*33,-48+Math.floor(i/8)*35,25,23);
        g.restore();
    }
    function field(){
        box(56,531,914,816,55,'#071430aa');box(56,515,914,816,55,'#edfaff');
        c.save();c.beginPath();c.roundRect(66,525,894,796,48);c.clip();
        for(let i=0;i<9;i++)box(66,525+i*90,894,90,0,i%2?'#127961':'#108a70');
        const mark='#d4ffe375';
        line([[100,560],[926,560],[926,1286],[100,1286],[100,560]],mark,5);
        line([[100,923],[926,923]],mark,5);
        dot(513,923,131,'transparent',5,mark);dot(513,923,8,mark);
        line([[286,562],[286,700],[740,700],[740,562]],mark,5);
        line([[286,1286],[286,1148],[740,1148],[740,1286]],mark,5);
        c.restore();
    }
    function trace(points,u,col=gold,r=52) {
        line(points,'#13274277',22);
        line(points,white,7,[12,21]);
        const segment=clamp(u)*(points.length-1), k=Math.min(points.length-2,Math.floor(segment));
        const [x,y]=points[k].map((v,i)=>v+(segment-k)*(points[k+1][i]-v));
        line([...points.slice(0,k+1),[x,y]],col,16);
        ball(x,y,r,u*10);return [x,y];
    }
    function gauge(t,peak) {
        const value=peak?1:ease(t/1.55);
        dot(510,884,371,'#0b142e',10,mint);
        dot(510,884,336,'#1d2c56',4,'#415278');
        for(let j=0;j<=44;j++){
            const a=PI*(.83+1.34*j/44), point=r=>[510+r*cos(a),884+r*sin(a)];
            line([point(j%4?280:257),point(316)],j/44<=value?(j>33?gold:mint):'#4b5d85',12);
        }
        const theta=PI*(.83+1.34*value);
        arrow([510+cos(theta)*175,884+sin(theta)*175],[510+cos(theta)*244,884+sin(theta)*244],gold,12);
        text('34',510,839,227,white,330,7);text('km/h',510,994,72,gold,350);
        text(peak?'FIFA':'FIFA WORLD CUP',510,1098,48,mint,482);
        if(peak){
            const x=162+695*ease(t/2.15);
            line([[157,1280],[861,1280]],'#ffffff66',11);
            arrow([155,1280],[x,1280],gold,14);
        }
    }
    function captions(b,time){
        const cue=words.filter(w=>w.id===b.id);
        const k=Math.max(0,cue.findLastIndex(w=>w.start_s<=time)), start=k-k%3;
        const group=cue.slice(start,start+3);
        c.font='81px Impact, sans-serif';
        const widths=group.map(w=>c.measureText(w.word.toUpperCase()).width+38);
        const total=widths.reduce((a,b)=>a+b,0),s=Math.min(1,810/total);
        c.save();c.translate(512,1485);c.scale(s,s);
        box(-total/2-16,-69,total+32,138,29,ink);
        let x=-total/2;
        group.forEach((w,j)=>{
            const active=j+start===k;
            if(active)box(x,-54,widths[j],108,17,gold);
            text(w.word.toUpperCase(),x+widths[j]/2,4,81,active?ink:white,1600);
            x+=widths[j];
        });
        c.restore();
    }

    const play=beats[0].action==='kickoff' ? makePitch(c,ball) : null;
    const match=['tunnel','ronaldo'].includes(beats[0].action) ? tunnelMatch(c,ball,captions) : null;
    return (i,n)=>{
        const b=beats[i],a=b.action,t=n/30,time=b.start_s+t,u=t/b.seconds;
        if(match){
            match(b,t,time,poster);
            return canvas;
        }
        if(play){
            play(a,t,b.seconds,time,poster);
            const label=b.label.toUpperCase();
            const rows=a==='kickoff'?['WHY MESSI FEELS','FASTER THAN RONALDO']:
                a==='vote'?['MESSI OR','RONALDO?']:a==='radar'?['34 km/h','FIFA WORLD CUP']:
                a==='header'||a==='peak'?label.split(' • '):[label];
            if(a==='cut') c.globalAlpha=clamp((.9-t)*5);
            if(rows.length===2){
                text(rows[0],510,249,130,white,820,15);
                text(rows[1],510,386,130,gold,843,16);
            } else text(label,510,304,119,gold,833,17);
            c.globalAlpha=1;
            if(!poster) captions(b,time);
            return canvas;
        }
        c.drawImage(bg,0,0);
        const hook=a==='hook', vote=a==='vote';
        const zoom=1+.038*u;
        c.save();c.translate(510,922);c.scale(zoom,zoom);c.translate(-510,-922);
        if(hook||vote){
            field();
            const q=.16+.84*ease((t+.15)/2.65);
            arrow([226,1208],[226,650],gold,17);
            ball(226,1208-q*520,66,-q*7);
            const zig=[[821,1200],[702,1032],[845,881],[763,671]];
            trace(zig,q,mint,60);
            coach(503,1267,1.49,vote?'shrug':'think',t,3);
        }else if(a==='radar'||a==='peak'){
            gauge(t,a==='peak');
        }else if(a==='switch'||a==='burst'||a==='gap'){
            field();
            const replay=a==='gap', block=a==='switch';
            const lean=block?0:ease(replay?(t-.2)/.87:(t-1.65)/.88);
            const release=block?0:ease(replay?(t-1.1)/1.6:(t-3.04)/1.12);
            const recover=replay?ease((t-2)/1.39):0;
            const dx=510-126*lean+164*recover;
            if(block){
                arrow([510,1206],[510,655],mint,15);
                ball(510,1202-190*ease(t/1.7),58,-t*2);
            }else{
                const path=[[510,1020-(replay?1:ease(t/1.14))*99],[711,829],[743,657]];
                if(lean>.05)arrow([510,810],[510-186*lean,810],coral,16);
                trace(path,release);
                if(recover>.05) arrow([420,873],[420+200*recover,889],coral,13);
            }
            marker(dx,block?390+403*ease((t-.32)/.63):784,54,-.7*lean+1.82*recover);
        }else if(a==='balance'){
            field();
            const dip=ease((t-.32)/.98), sway=sin((t-1.45)*3.2)*ease(t-1.4);
            c.save();c.translate(509,1251);c.rotate(sway*.075);
            c.scale(1.41,1.41-.19*dip);
            drawStickman(c,'shrug',t,4);c.restore();
            const cy=1048+32*dip,cx=510+15*sway;
            line([[257,cy],[774,cy]],gold,7,[13,15]);
            dot(cx,cy,22,gold,6);
            arrow([761,693],[761,cy-27],gold,17);
        }else if(a==='cut'){
            field();
            const wave=2.8*t, x=623+74*sin(wave),y=955+42*cos(wave);
            for(let j=0;j<3;j++)dot(x-30-j*24,y,123,'#ffffff17');
            c.save();c.translate(x-127-32*(1-sin(wave)),y+32);c.rotate(.13*cos(wave));
            c.fillStyle=ink;c.fill(new Path2D('M-256 -270 L-112 -270 L-110 -97 Q-94 -47 -27 -35 Q20 -20 0 28 Q-8 65 -228 57 Q-270 54 -256 -26Z'));
            box(-246,-255,124,159,9,white);box(-245,-220,122,21,2,coral);
            box(-243,-83,222,123,44,gold);box(-135,-42,131,83,34,gold);
            for(let k=0;k<3;k++)line([[-156+k*28,-64+k*10],[-173+k*28,-20+k*10]],ink,10);
            c.restore();
            ball(x,y,123,.8*sin(wave));
            if(sin(wave)>.5)for(let j=-1;j<=1;j++)line([[x+155,y+52*j],[x+201,y+88*j]],gold,12);
        }else if(a==='touch'){
            field();line([[511,561],[511,1286]],white,5,[13,18]);
            const q=.5*ease((t-.14)/.63)+.5*ease((t-1.07)/.69);
            trace([[383,1178],[189,941],[386,662]],q,gold,51);
            marker(366,915,40);
            trace([[724,1178],[724,667]],ease((t-1.89)/.77),coral,51);
            if(t>2.57)line([[651,884],[801,1034]],coral,24);
            if(t>2.57)line([[801,884],[651,1034]],coral,24);
        }else if(a==='race'){
            field();
            const speed=clamp((t-.25)/3.2)**1.5;
            for(let x of [340,684])line([[x,1204],[x,644]],white,7,[24,25]);
            arrow([511,1200],[511,650],mint,18);
            const y=1200-535*speed;
            for(let j=1;j<=7;j++)dot(511,y+j*22*speed,(8-j)*8,'#ffdb452c');
            dot(511,y,57,gold,9);
            line([[483,y+8],[511,y-18],[539,y+8]],ink,12);
        }else if(a==='tight'){
            field();
            for(const [x,y] of [[353,1118],[660,1033],[437,873],[733,745],[251,768]]){
                marker(x+22*sin(t*3+y),y,43,.4*sin(t*3));
            }
            trace([[525,1207],[495,1014],[589,879],[564,753],[462,631]],ease((t-.16)/3.31),gold,44);
        }else if(a==='test'){
            field();
            for(let j=0;j<3;j++){
                const y=671+j*251;
                const q=ease((t-[1.6,2.31,3.17][j])/.98);
                const path=j===2?[[213,y],[417,y-55],[605,y+42],[806,y]]:[[213,y],[806,y]];
                trace(path,j===1?q**.5:q,[gold,mint,white][j],46);
                if(j!==2)arrow([162,y+77],[830,y+77],j?mint:gold,9);
            }
        }
        c.restore();
        if(hook||vote){
            text(hook?'WHY MESSI FEELS':'MESSI OR',510,246,132,white,812,16);
            text(hook?'FASTER THAN RONALDO':'RONALDO?',510,393,146,gold,850,18);
        }else if(a==='radar'||a==='peak'){
            text(a==='radar'?'RONALDO':'JOINT FASTEST',510,327,142,gold,838,17);
        }else{
            const parts=b.label.toUpperCase().split(' • ');
            if(parts.length===2){
                text(parts[0],510,244,115,white,807,15);
                text(parts[1],510,386,137,gold,831,16);
            }else text(b.label.toUpperCase(),510,327,132,gold,838,17);
        }
        if(!poster){
            captions(b,time);
            box(128,1620,765,8,4,'#ffffff30');box(128,1620,765*time/beats.at(-1).end_s,8,4,mint);
        }
        return canvas;
    };
}
