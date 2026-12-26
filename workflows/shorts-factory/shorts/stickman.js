const {drawStickman, stickMotion} = require('../../core/stickman.js');

export function stickman({beats,words,poster}) {
    const canvas = document.createElement('canvas');
    canvas.width=1080; canvas.height=1920;
    const c=canvas.getContext('2d');
    const ink='#251d34', cream='#fff8df', gold='#ffe478';
    c.lineJoin='round'; c.textAlign='center'; c.textBaseline='middle';
    function oval(x,y,w,h,color) {
        c.beginPath(); c.ellipse(x,y,w,h,0,0,Math.PI*2); c.fillStyle=color; c.fill();
    }
    function rect(x,y,w,h,color,r=0) {
        c.beginPath(); c.roundRect(x,y,w,h,r); c.fillStyle=color; c.fill();
    }
    function hill(y,amplitude,color,shift) {
        c.beginPath(); c.moveTo(0,1300);
        for(let x=0;x<=1100;x+=10) {
            const a=(x+shift)/118;
            c.lineTo(x,y+amplitude*(Math.sin(a)+.44*Math.sin(2.7*a)));
        }
        c.lineTo(1100,1300); c.fillStyle=color; c.fill();
    }
    function tree(x,y,scale) {
        c.save(); c.translate(x,y); c.scale(scale,scale);
        rect(-15,-306,30,320,'#502e42',10);
        for(const [dx,dy,r] of [[-70,-211,96],[70,-226,100],[0,-316,115]]) {
            oval(dx,dy,r,r,'#ad4241');
            oval(dx-7,dy-22,r*.94,r*.87,'#ef6430');
            oval(dx-15,dy-42,r*.84,r*.65,'#ff9939');
            for(let k=0;k<8;k++) oval(dx+74*Math.sin(k*4),dy-65+37*Math.cos(k*7),10,6,'#ffcf5c');
        }
        c.restore();
    }
    function park(d,time) {
        const g=c.createLinearGradient(0,0,0,1010);
        for(const [p,color] of [[0,'#6057ad'],[.32,'#f29199'],[.64,'#ffbb72'],[1,'#fff8ac']]) g.addColorStop(p,color);
        rect(0,0,1080,1920,g);
        oval(765,703,232,232,'#fffaaf44'); oval(765,703,178,178,'#fff9c9');
        for(let i=0;i<10;i++) oval((i*439+time*10)%1550-175,407+i*37,113+i*8,7+i, '#fff5c965');
        hill(838,96,'#c36783',d*.07);
        hill(931,74,'#734773',d*.13);
        rect(0,951,1080,300,'#efa382');
        for(let i=0;i<40;i++) rect((i*321+time*19)%1200-120,959+i*6,20+i*3,4,'#ffe59b');
        hill(1150,52,'#72506a',d*.3);
        rect(0,1185,1080,735,'#4e3347');
        for(let i=0;i<4;i++) tree(i*885-815-(d*.55)%885,1190,1.56);
        for(let y of [1060,1150]) rect(0,y,1080,17,'#542f3a');
        for(let x=-(d*.8)%234;x<1080;x+=234) rect(x,1038,24,184,'#643647',6);
        rect(0,1220,1080,700,'#d78658');
        for(let i=0;i<12;i++) {
            rect(0,1226+i*62,1080,58,i%2?'#efaf72':'#ffbd78');
            for(let x=-(d+i*157)%440;x<1080;x+=440) rect(x,1226+i*62,5,58,'#d78658');
        }
        for(let i=0;i<28;i++) {
            const x=((i*557+time*87)%1300)-110;
            const y=(i*413+time*127)%1870;
            c.save(); c.translate(x,y); c.rotate(i+time*2);
            oval(0,0,14,6,i%2?'#ffca4d':'#e45a2f'); c.restore();
        }
    }
    function label(str,y,size,color,max) {
        c.font=size+'px Impact, sans-serif';
        c.strokeStyle=ink; c.lineWidth=size*.137;
        c.strokeText(str,512,y+7,max); c.strokeText(str,512,y,max);
        c.fillStyle=color; c.fillText(str,512,y,max);
    }
    const starts=[];
    let travel=0;
    for(const b of beats) {
        starts.push(travel);
        travel+=stickMotion(b.action,b.seconds).distance;
    }
    return (i,n)=>{
        const b=beats[i], t=n/30, time=b.start_s+t;
        const scale=b.action==='jump'?1.60:1.79;
        const zoom=1+.075*t/b.seconds;
        c.save(); c.translate(510,936); c.scale(zoom,zoom); c.translate(-510,-936);
        park(1.79*(starts[i]+stickMotion(b.action,t).distance),time);
        c.save(); c.translate(509,1292); c.scale(scale,scale);
        drawStickman(c,b.action,t,b.seconds);
        c.restore();
        c.restore();
        label(b.label.toUpperCase(),298,146+13*Math.sin(t*16)*Math.exp(-t*6),gold,831);
        if(!poster) {
            const cue=words.filter(w=>w.id===b.id);
            const k=Math.max(0,cue.findLastIndex(w=>w.start_s<=time));
            const start=k-k%3;
            const group=cue.slice(start,start+3);
            c.font='84px Impact, sans-serif';
            const widths=group.map(w=>c.measureText(w.word.toUpperCase()).width+36);
            const total=widths.reduce((sum,x)=>sum+x,0);
            const shrink=Math.min(1,824/total);
            c.save(); c.translate(510,1480); c.scale(shrink,shrink);
            let x=-total/2;
            rect(x-12,-68,total+24,136,ink,26);
            group.forEach((w,j)=>{
                if(start+j===k) rect(x,-54,widths[j],108,gold,15);
                c.fillStyle=start+j===k?ink:cream;
                c.fillText(w.word.toUpperCase(),x+widths[j]/2,4);
                x+=widths[j];
            });
            c.restore();
        }
        return canvas;
    };
}
