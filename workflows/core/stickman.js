// Canvas coordinates relative to the floor. One complete stride per cycle.
// Both the camera and the planted foot use the same distance, in drawing units.
function stickMotion(action, t) {
    const run = action === 'run', walk = action === 'walk';
    const cycle = t * (run ? 1.65 : walk ? 1 : 0);
    return {cycle, distance: cycle * (run ? 336 : 200)};
}

function drawStickman(c, action, t, duration, athlete=null) {
    const {sin, cos, PI, sqrt, hypot} = Math;
    const ink = '#231e2b', skin = '#ffdeb3', blue = '#225679', sun = '#ffac36';
    const {cycle} = athlete || stickMotion(action, t);
    const moving = action === 'walk' || action === 'run', run = action === 'run';
    const confused = action === 'think' || action === 'shrug';
    const happy = action === 'celebrate' || action === 'wave';
    const phase = 2 * PI * cycle, pulse = sin(t * 4);
    const rise = x => .5 - .5 * cos(PI * Math.max(0, Math.min(1, x)));
    const pose = rise(t / .32);
    const u = t / duration;
    const flight = action === 'jump' ? Math.max(0, 1 - ((u - .46) / .23)**2) : 0;
    const bend = action === 'jump' ? 38 * (sin(PI * rise((u-.04)/.19)) + .65*sin(PI * rise((u-.69)/.15))) : 0;
    const bounce = moving ? (run ? 15 : 5) * sin(phase * 2) : 2 * pulse;
    const lift = flight * 95;
    const hip = [0, athlete ? -athlete.height : -110 + bend - lift - bounce];
    const lean = athlete ? athlete.lean : run ? 21 : moving ? 9 : action === 'think' ? -7 : 0;
    const sy = hip[1] - 129;
    c.save();
    c.lineCap = c.lineJoin = 'round';
    function finish(fill, w) {
        if (fill) { c.fillStyle = fill; c.fill(); }
        if (w) { c.lineWidth = w; c.strokeStyle = ink; c.stroke(); }
    }
    function oval(x,y,a,b,fill,w=0) {
        c.beginPath(); c.ellipse(x,y,a,b,0,0,PI*2); finish(fill,w);
    }
    function box(x,y,w,h,r,color,border=0) {
        c.beginPath(); c.roundRect(x,y,w,h,r); finish(color,border);
    }
    function path(d,fill,w=0) {
        const p = new Path2D(d);
        if (fill) { c.fillStyle=fill; c.fill(p); }
        if (w) { c.strokeStyle=ink; c.lineWidth=w; c.stroke(p); }
    }
    function line(points,width,color=ink) {
        c.beginPath(); c.moveTo(...points[0]);
        for (const point of points.slice(1)) c.lineTo(...point);
        c.strokeStyle=color; c.lineWidth=width; c.stroke();
    }
    // Solve equal-length links around a fixed ankle. The back foot lifts on recovery.
    if (!athlete) oval(0,3,111-lift*.34,13,'#39203044');
    for (const side of [-1,1]) {
        if (athlete) { athlete.leg(side,hip); continue; }
        const q = (cycle + (side === 1 ? .5 : 0)) % 1;
        const contact = run ? .36 : .5;
        const swing = Math.max(0,(q-contact)/(1-contact));
        const stride = (run ? 336 : 200)*contact;
        const x = moving ? stride*(q<contact ? .5-q/contact : rise(swing)-.5) : side*(43+flight*21);
        const y = -8-lift-(moving ? (run?55:29)*sin(PI*swing) : flight*(side<0?35:12));
        const dy = y-hip[1], d = hypot(x,dy);
        const length = moving ? 66 : 57;
        const k = (moving?1:side)*sqrt(Math.max(0,length**2-d*d/4))/d;
        line([hip,[x/2+dy*k,hip[1]+dy/2-x*k],[x,y]],8);
        box(x-10,y-6,32,14,7,ink);
        line([[x-5,y+3],[x+16,y+3]],3,'#fff3cf');
    }
    c.save(); c.translate(0,hip[1]); c.rotate(Math.atan2(lean,129));
    if (athlete) {
        path('M-53 -37 L53 -37 L59 12 L6 12 L0 2 L-6 12 L-59 12Z',ink,5);
        path('M-41 -132 Q-64 -59 -53 -20 Q0 -6 53 -20 Q64 -59 41 -132Z',athlete.trim,6);
        path('M-38 -122 Q-57 -61 -48 -25 Q-3 -11 36 -23 L24 -119Z',athlete.kit);
        path('M-47 -96 L0 -67 L47 -96 L51 -80 L0 -51 L-51 -80Z','#fff7d3');
        line([[-47,-2],[-12,-2]],5,athlete.kit);
        line([[47,-2],[12,-2]],5,athlete.kit);
    } else {
        path('M-42 -136 C-64 -49 -90 24 0 24 C90 24 64 -49 42 -136Z','#d85c25',6);
        path('M-38 -126 C-54 -53 -82 11 -8 14 Q49 15 28 -124Z','#ff9441');
        path('M-32 -3 L-20 -30 L20 -30 L32 -3 M-12 -98 L-14 -61 M12 -98 L14 -68',null,4);
        path('M-46 -117 Q-73 -154 -36 -150 L36 -150 Q73 -154 46 -117 L0 -98Z',sun,5);
    }
    c.restore();
    function arm(side) {
        let a=.34+.05*pulse, b=.12;
        if (athlete && !happy) {
            a=.58-.87*cos(phase)*athlete.pump+.28*(1-athlete.pump);
            b=a+.91*athlete.pump*side+.26;
        } else if (moving) {
            a=.30-.90*cos(phase);
            b=a+(run?1.18:.47)*side;
        } else if (action==='celebrate' || flight>0) {
            a+=1.65*(flight||pose); b+=2.42*(flight||pose)+.27*sin(12*t);
        } else if (action==='shrug') {
            a+=.68*pose; b+=2.22*pose+.14*pulse;
        } else if (side===1) {
            if (action==='wave') { a+=1.27*pose; b+=pose*(2.57+.43*sin(11*t)); }
            if (action==='point') { a+=1.16*pose; b+=1.67*pose; }
            if (action==='think') { a-=.51*pose; b+=3.68*pose; }
        }
        const shoulder=[lean+side*40,sy+15];
        const end=([x,y],angle,len)=>[x+side*len*sin(angle),y+len*cos(angle)];
        const elbow=end(shoulder,a,68), hand=end(elbow,b,71);
        line([shoulder,elbow,hand],8);
        line([shoulder,end(shoulder,a,25)],25);
        line([shoulder,end(shoulder,a,25)],15,athlete?.kit || '#ff9241');
        if (side===1 && !athlete) {
            const [x,y]=end(elbow,b,50);
            box(x-10,y-10,20,20,6,blue,4);
            oval(x,y,5,5,'#90fff2');
        }
        oval(...hand,10,10,skin,4);
        if (action==='point' && side===1) line([hand,end(hand,b,20)],7);
    }
    arm(-1);
    c.save(); c.translate(lean*(athlete?1.35:1),sy-83);
    if (athlete) c.scale(.92,.92);
    c.rotate((athlete?athlete.tilt:confused?-.13*pose:run?.1:0)+.032*pulse);
    oval(0,0,97,92,'#f5b784',6);
    oval(0,-5,93,89,skin);
    const look = athlete ? athlete.look : moving ? 15 : action==='point' ? 9 : 0;
    c.save(); c.translate(look,0);
    for (const s of [-1,1]) {
        const x=s*35;
        oval(x+s*15,36,14,7,'#ffab83');
        if(!athlete?.rival) box(x-29,-9,58,43,15,'#fffae6',5);
        if ((t+.8)%2.7<.10 || action==='celebrate') {
            path('M'+(x-10)+' 16 q10 -14 20 0',null,5);
        } else {
            oval(x+look*.3,12,7,12,ink);
            oval(x-2+look*.3,7,2.6,3,'white');
        }
        const tilt = confused ? s*9 : run ? -7 : 1;
        line([[x-s*11,-20-tilt],[x+s*11,-22+tilt]],5);
    }
    if(!athlete?.rival) line([[-6,8],[6,8]],5);
    if (confused) path('M-15 60 Q0 45 15 59',null,5);
    else if (run || flight) oval(0,55,10,12+2*pulse,ink);
    else if (happy) {
        path('M-26 47 Q0 51 26 47 Q18 72 0 72 Q-18 72 -26 47Z',ink);
        oval(0,64,13,5,'#fc8183');
    } else path('M-16 49 Q0 66 19 47',null,5);
    c.restore();
    if (athlete?.rival) {
        path('M-96 -5 Q-118 -89 -47 -91 Q-12 -122 47 -95 Q102 -94 98 -15 L65 -46 L31 -38 L-15 -58 L-77 -22 L-82 5Z','#48324a',6);
        path('M-97 -54 Q-20 -92 96 -54 L100 -31 Q0 -65 -98 -31Z',athlete.kit,5);
    } else {
        // Ribbed knit cap with a small stitched label.
        path('M-97 -23 C-101 -139 93 -144 97 -27 Q0 -55 -97 -23Z',blue,6);
        path('M-81 -55 Q-60 -100 2 -104 Q-42 -96 -55 -55Z','#3e82a1');
        path('M-101 -47 Q-10 -75 100 -49 L102 -20 Q0 -42 -101 -16Z','#38789b',6);
        for(let i=-8;i<=8;i++) {
            const x=i*11, y=-58+.0014*x*x;
            line([[x,y],[x+1,y+21]],3,'#235373');
        }
        box(44,-55,27,23,4,sun,4);
        line([[51,-41],[57,-48],[64,-41]],3);
    }
    c.restore();
    arm(1);
    c.restore();
}

// Classic script in a self-contained lesson, CommonJS in the Remotion bundle.
if (typeof module !== 'undefined') module.exports = {drawStickman, stickMotion};
