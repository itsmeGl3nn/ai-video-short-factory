import * as T from 'three';

// Absolute scene time makes every beat independently seekable.
export function arena({sport,beats,words,tracks,poster}) {
    const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
    renderer.setSize(810,1440);
    const canvas=document.createElement('canvas');
    canvas.width=1080;canvas.height=1920;
    const c=canvas.getContext('2d');
    const bg=document.createElement('canvas');
    bg.width=1080;bg.height=1920;
    const g=bg.getContext('2d');
    const gradient=g.createLinearGradient(0,0,0,1600);
    gradient.addColorStop(0,'#0b0927');gradient.addColorStop(.72,'#5837a3');gradient.addColorStop(1,'#ff9980');
    g.fillStyle=gradient;g.fillRect(0,0,1080,1920);
    for(let k=0;k<8;k++){
        g.strokeStyle='#9c85ff35';g.lineWidth=4;
        g.beginPath();g.ellipse(540,560,680,100+k*38,0,0,Math.PI);g.stroke();
    }
    for(let x=0;x<1080;x+=28)for(let y=770;y<1130;y+=27){
        g.fillStyle=['#ffcbb9','#c3beff','#97fada','#6d5ba6'][(x*7+y*3)%4];
        g.globalAlpha=.28+.35*Math.sin(x*y)**2;
        g.beginPath();g.arc(x,y+52*Math.cos((x-540)/300),5+3*Math.cos(x*y),0,7);g.fill();
    }
    g.globalAlpha=1;
    for(let side of [0,920]){
        g.shadowColor='#dedaff';g.shadowBlur=25;g.fillStyle='#fff';
        for(let k=0;k<12;k++)g.fillRect(side+k%4*42,535+Math.floor(k/4)*34,34,24);
    }
    const scene=new T.Scene(), camera=new T.PerspectiveCamera(40,9/16,.1,80);
    scene.add(new T.HemisphereLight(0xfff5ee,0x9584fc,2));
    for(const [x,y,z,intensity,color] of [[-4,7,5,2,0xffe9c7],[3,5,-3,3,0x8fffea]]){
        let light=new T.DirectionalLight(color,intensity); light.position.set(x,y,z);scene.add(light);
    }
    const group=(parent,x=0,y=0,z=0)=>{
        const o=new T.Group();parent.add(o);o.position.set(x,y,z);return o;
    };
    const shape=(p,geo,color,x,y,z)=>{
        const m=new T.Mesh(geo,new T.MeshStandardMaterial({color,roughness:.55}));
        p.add(m);m.position.set(x,y,z);return m;
    };
    const oval=(p,col,x,y,z,a,b=a,d=a)=>{
        const o=shape(p,new T.SphereGeometry(1,20,14),col,x,y,z);o.scale.set(a,b,d);return o;
    };
    const box=(p,col,x,y,z,a,b,d)=>shape(p,new T.BoxGeometry(a,b,d),col,x,y,z);
    const ring=(p,col,x,y,z,r,w)=>shape(p,new T.TorusGeometry(r,w,8,40),col,x,y,z);
    const dark=0x191232,white=0xfff4db,mint=0x38e3c3,red=0xff6039;
    const hoops=sport==='basketball', cars=sport==='racing';
    const court=hoops?0xb36144:cars?0x414465:sport==='hockey'?0x92c8ef:0x167377;
    box(scene,court,0,-.07,0,36,.12,17);
    for(let k=-12;k<13;k++)box(scene,white,k,-.005,0,.016,.004,17);
    for(let z of [-7,-4,3])box(scene,white,0,0,z,32,.01,.07);
    ring(scene,white,0,.01,0,2.45,.04).rotation.x=Math.PI/2;
    const shadow=()=>oval(scene,0x30274c,0,.016,0,.68,.014,.34);
    function player(col,skin,alt) {
        const p=group(scene),body=group(p,0,.86,0);
        oval(body,col,0,.14,0,.44,.56,.35);
        oval(body,dark,0,-.18,0,.45,.24,.37);
        box(body,white,0,.2,.352,.19,.22,.025);
        box(body,col,0,.2,.368,.08,.12,.02);
        const head=group(body,0,.96,0);
        oval(head,skin,0,0,0,.61,.61,.56);
        oval(head,dark,0,.27,-.075,.64,.49,.56);
        for(let k=-2;k<=2;k++)oval(head,dark,k*.22,.52-.035*k*k,.12,.22,.19+.09*alt,.25);
        shape(head,new T.CylinderGeometry(.646,.644,.14,32),col,0,.25,0);
        const arms=[],legs=[],eyes=[];
        for(let side of [-1,1]){
            oval(head,skin,side*.59,-.05,0,.1,.15,.11);
            const eye=oval(head,white,side*.207,-.018,.50,.135,.167,.086);
            eyes.push(eye);
            oval(eye,dark,.16,0,.78,.56,.67,.45);
            oval(eye,white,.02,.24,1.2,.13,.14,.08);
            box(head,dark,side*.207,.159,.51,.21,.046,.08).rotation.z=side*.2;
            const arm=group(body,side*.38,.36,0);arms.push(arm);
            oval(arm,skin,0,-.30,0,.132,.37,.14);
            oval(arm,skin,0,-.61,.04,.166);
            oval(arm,col,0,-.07,0,.166,.20,.172);
            const leg=group(p,side*.218,.69,0);legs.push(leg);
            oval(leg,skin,0,-.23,0,.15,.32,.14);
            oval(leg,white,0,-.4,0,.158,.15,.15);
            oval(leg,col,0,-.56,.09,.205,.137,.32);
            oval(leg,white,0,-.64,.09,.21,.078,.33);
        }
        const mouth=oval(head,dark,0,-.254,.50,.105,.052,.04);
        if(cars){
            box(p,col,0,.5,.3,1.55,.59,2.1);
            for(let side of [-1,1])for(let z of [-.53,1]){
                oval(p,dark,side*.78,.33,z,.22,.33,.33);
                oval(p,white,side*.5,.58,1.35,.14,.1,.04);
            }
        }
        return {p,body,head,arms,legs,eyes,mouth,shade:shadow()};
    }
    const a=player(mint,0x995237,0),b=player(red,0xe99457,1);
    const basket=group(scene,1.25,0,-.1);
    basket.visible=hoops;
    box(basket,dark,0,1.58,-.42,.13,3.16,.16);
    box(basket,white,0,3.25,-.38,1.7,1.17,.1);
    box(basket,red,0,3.13,-.31,.85,.59,.03);
    box(basket,white,0,3.13,-.28,.72,.48,.04);
    ring(basket,red,0,2.9,.22,.515,.06).rotation.x=Math.PI/2;
    for(let k=0;k<12;k++){
        const angle=k*Math.PI/6;
        const net=group(basket,0,2.61,.22);net.rotation.y=angle;
        box(net,white,.432,0,0,.021,.58,.021).rotation.z=-.24;
    }
    ring(basket,white,0,2.35,.22,.36,.022).rotation.x=Math.PI/2;
    const ball=group(scene),shade=shadow(),bottle=group(scene);
    shape(bottle,new T.CylinderGeometry(.14,.14,.6,16),mint,0,0,0);
    box(bottle,white,0,.34,0,.18,.12,.18);
    if(hoops){
        oval(ball,red,0,0,0,.33);
        for(let y of [0,Math.PI/2])ring(ball,dark,0,0,0,.33,.013).rotation.y=y;
        ring(ball,dark,0,0,0,.33,.013).rotation.x=Math.PI/2;
    } else if(sport==='soccer'){
        oval(ball,white,0,0,0,.33);
        for(let k=0;k<10;k++){
            const v=group(ball);v.rotation.set(k*2.4,k*.87,0);
            shape(v,new T.CircleGeometry(.093,5),dark,0,0,.332);
        }
    } else if(sport==='american-football'){
        oval(ball,0x883a1e,0,0,0,.43,.24,.24);
        for(let i=-2;i<=2;i++)box(ball,white,i*.058,0,.24,.018,.12,.02);
    } else shape(ball,new T.CylinderGeometry(.28,.28,.11,24),dark,0,0,0);
    const clamp=t=>Math.min(1,Math.max(t,0));
    const ease=t=>.5-.5*Math.cos(Math.PI*clamp(t));
    function title(text,y,size,color){
        c.font=size+'px Impact, sans-serif';
        c.textAlign='center';c.lineJoin='round';c.lineWidth=12;c.strokeStyle='#15102f';c.fillStyle=color;
        c.strokeText(text,510,y,850);c.fillText(text,510,y,850);
    }
    const lips={closed:[.102,.013],small:[.080,.044],open:[.106,.091],
        wide:[.132,.058],round:[.066,.089],fv:[.112,.030]};
    return (i,n)=>{
        const track=tracks?.[i];
        const beat=beats[i], action=beat.action, t=n/30, u=t/beat.seconds, time=beat.start_s+t;
        const phase=clamp((u-.12)*1.54), flight=4*phase*(1-phase);
        const shooting=['score','miss','dodge'].includes(action);
        const jumping=action==='jump'||shooting;
        const close=action==='close', fake=action==='fake', passed=action==='pass';
        const running=action==='run'||action==='race';
        const dx=action==='miss'?-.96:action==='dodge'?.96:0;
        basket.position.x=1.02+dx*ease((phase-.46)*5);
        basket.position.y=fake?flight*.93:0;
        b.p.visible=b.shade.visible=!close&&(!hoops||passed||action==='wave'||action==='water');
        basket.visible=hoops&&!b.p.visible;
        for(const [index,h] of [a,b].entries()){
            const stride=Math.sin(t*13),side=index?-1:1;
            const jump=!index&&jumping?Math.max(0,1-((u-.26)/.19)**2)*.49:0;
            h.p.position.set(side*(cars?-.93:-1.19)+(running?(index?1.73:.66)*u:0),jump+(running?.105*Math.abs(stride):0),cars?u*(index?2:1):0);
            h.p.rotation.y=running?1.05:side*.45;
            h.shade.position.set(h.p.position.x,.016,h.p.position.z);
            h.body.position.y=.86+.033*Math.cos(t*7);
            h.head.rotation.set(-.18*flight,close?-.41:.13*side,close?.16*stride:.06*Math.sin(5*t));
            const speaking=track && index===0;
            if(track){
                const [w,height]=lips[speaking?track.frames[n]:'closed'];
                h.mouth.scale.set(w,height,.04);
                if(speaking) h.head.rotation.x+=.09*track.accent[n];
            } else h.mouth.scale.y=.045+.063*Math.abs(Math.sin(14*t));
            const blink=speaking?track.blinks[n]:n%83<3;
            for(let eye of h.eyes)eye.scale.y=blink?.018:.167;
            for(const [j,arm] of h.arms.entries()){
                const lift=action==='wave'&&index?2.48+.36*Math.sin(t*13):!index&&(shooting||fake)?2.29*ease(u*6)*ease((1-u)*3):.32;
                const gesture=speaking && close && j===1 ? .52+.9*track.accent[n] : 0;
                arm.rotation.z=(j?1:-1)*(lift+gesture);
                arm.rotation.x=running?(j?1:-1)*stride:passed?-.82:-.29;
                h.legs[j].rotation.x=running?(j?1:-1)*stride*.86:0;
            }
        }
        ball.visible=shade.visible=!cars&&action!=='water';
        bottle.visible=action==='water';bottle.position.set(.66,1.28,.46);
        const px=shooting?-.76+1.78*clamp(phase/.69):passed?-.78+1.62*phase:running?.76+u:fake?-.65:-.51;
        const py=shooting?Math.max(.33,1.32+10.2*phase-11.5*phase**2):
            passed?.34+flight*.45:fake?1.2+1.25*flight:hoops?.34+Math.abs(Math.sin(t*4))*1.16:.34;
        ball.position.set(px,py,.49-.27*phase);ball.rotation.set(t*3,t*2,0);
        shade.position.set(px,.025,.39);shade.scale.set(.31,.009,.18);
        const zoom=close?6.2-u*.5:13.5-.5*u;
        camera.position.set(close?-1.22:.6*Math.sin(u*2+i),close?2.1:3.12,zoom);
        camera.lookAt(close?-1.16:.2,close?1.62:1.75,0);
        renderer.render(scene,camera);
        c.drawImage(bg,0,0);c.drawImage(renderer.domElement,0,0,1080,1920);
        c.fillStyle='#91ffe1';c.font='bold 33px Arial';c.textAlign='center';
        c.fillText('N I G H T   /   L E A G U E',510,207);
        title(beat.label.toUpperCase(),328,96,'#fff6dc');
        const dodge=action==='reset'?ease((u-.43)*8)*280:0;
        c.save();c.translate(dodge,0);
        c.fillStyle='#15102f';c.beginPath();c.roundRect(377,383,266,93,18);c.fill();
        title(action==='score'&&phase>.72?'01 : 00':'00 : 00',454,67,'#ffca62');
        c.restore();
        if(poster) return canvas;
        const cue=track ? (track.groups.findLast(g=>g[0].s<=time)??[])
            .map(w=>({word:w.w,start_s:w.s,end_s:w.e})) : words.filter(w=>w.id===beat.id);
        const active=cue.findLastIndex(w=>w.start_s<=time);
        if(active>=0 && time<=cue.at(-1).end_s+.24){
            const start=Math.floor(active/3)*3, chunk=cue.slice(start,start+3);
            c.font='76px Impact, sans-serif';
            const widths=chunk.map(w=>c.measureText(w.word.toUpperCase()).width);
            const total=widths.reduce((a,b)=>a+b)+32*chunk.length;
            c.save();c.translate(512,1440);c.scale(Math.min(1,835/total),1);
            let x=-total/2;
            chunk.forEach((w,k)=>{
                c.fillStyle=k+start===active?'#9dff60':'#16112f';
                c.beginPath();c.roundRect(x,-84,widths[k]+32,107,14);c.fill();
                c.fillStyle=k+start===active?'#16112f':'white';
                c.fillText(w.word.toUpperCase(),x+16+widths[k]/2,0);
                x+=widths[k]+32;
            });c.restore();
        }
        return canvas;
    };
}

