import {K,W,G,O,T,Y,many,path,box,oval,group,txt,dot,hatch,steel,defs,rays,drop,car,direct,ball,crowd,garage,names,colors} from './ink'
import {gsap} from '../../../../.factory/js/node_modules/gsap/dist/gsap'
const ease=gsap.parseEase('power3.out')
const burst=(x,y,s,p=1)=>box(-60,-60,1220,2150,W)+rays(x,y,s,p)+rays(x,y,s*1.3,p,G,83)
const tag=(t,x,y,w,c=W,bg=K,h=61)=>group(box(-w/2-17,-h-14,w+34,h+36,bg,K,4)+txt(t,0,0,h,w,c),x,y)
const brush=(t,x,y,h,w,c=K,r=-9)=>group(txt(t,0,8,h,w,K,true,K,28)+txt(t,0,0,h,w,c,true,W,15),x,y,1,r)
const stamp=(t,x,y,w,r=-7,c=K)=>group(box(-w/2-30,-130,w+60,178,W,c,11)+box(-w/2-14,-115,w+28,145,W,c,4)+txt(t,0,0,117,w-8,c),x,y,1,r)
const ping=()=>box(115,337,850,475,K,W,12)+tag('CHIP   /   PING',540,453,390,K,W,60)+many(4,i=>box(198+i*47,739-i*47,33,20+i*47,O))+txt('11',524,748,280,260,W)+txt('ms',776,746,130,173,W)
const title=()=>group(box(-465,-228,930,502,K,W,10)+box(-442,-208,884,458,'none',W,3)+txt('H O N O R   D U E L',0,-105,88,668,W)+box(-414,-68,828,7,W)+txt('LOSER KEEPS THE TITLE',0,16,56,542,W)+box(-418,49,836,168,W)+txt('CERTIFIED BALL CHASER',0,184,104,785),539,515,1,-4)
const goal=()=>path('M14 718L412 631L427 1183L20 1273Z',K,W,20)+path('M14 718L412 631L427 1183L20 1273Z','url(#net)',K,10)+path('M424 1184L154 1095L147 710','none',W,13)+group(tag('CHIP’S NET',0,0,322,K,W,66),246,627,1,-9)
const panel=()=>path('M-50 100L1120 -14V64L-50 175ZM-50 1837L1120 1717V1780L-50 1900Z',W,K,14)
const grain='<g opacity=".14">'+box(0,0,1920,1920,'url(#paper)')+'</g>'
const bubbles=(t,x,y,w)=>group(path('M-351 0Q-360 -141 0 -134Q342 -139 353 -4Q369 117 95 128L-1 227L11 134Q-367 135 -351 0Z',W,K,10)+txt(t,0,42,108,590),x,y,w/720,-5)
const runLines=(p)=>many(46,i=>box((i*877+2500-p*1800)%1700-590,50+i*40,120+(i*53)%450,i%9+1,i%2?W:K))
const split=path('M-20 688L1100 549V596L-20 735Z',W,K,10)
const sweat=(n)=>many(3,i=>group(drop(0,0,.7),787+60*i,765-55*Math.sin(i+n),1,30+i*13))
const stars=(x,y,n)=>group(many(8,i=>group(path('M-5 -35L0 -95L8 -34Z',W,K,5),0,0,1,i*45+n)),x,y)
const plate=(k,x,y,a=0)=>group(tag(names[k].toUpperCase(),0,0,142,K,colors[k],54),x,y,1,a)
const poses=[['smug','strained','denial'],['serene','wow'],['deadpan','side-eye']]
export function asset(id){
let k=names.indexOf(id)
if(k>=0)return group(tag(names[k].toUpperCase(),540,82,262,K,colors[k])+group(direct(k,'smug',false),0,133,.84,0,.84).replace('translate(0 ','translate(86 ')+group(direct(k,'',true),79,500,.84)+many(poses[k].length,i=>car(k,poses[k][i],540,989+361*i,.82)+tag(poses[k][i].toUpperCase(),182,878+361*i,187,W,K,38)))
return ({garage:garage(),bleachers:box(0,0,1080,1920,K)+many(13,i=>group(crowd(),0,142*i,1.14)+box(0,142*i+112,1080,10,W)),scoreboard:title(),burst:burst(540,950,510),ceiling:group(garage(),1080,1920,1,180),panels:panel()+split,halftone:box(0,0,1080,1920,dot),hatching:box(0,0,1080,1920,hatch),ball:ball(540,960,490),goal:stamp('OWN GOAL',540,960,815),ping:ping(),duel:tag('HONOR DUEL',540,975,905,W,K,175)})[id]||brush(id,540,1070,230,880)
}
function cover(wide=false){
if(wide)return box(0,0,1920,1080,W)+rays(980,534,660)+group(garage(),1575,-121,.8,11)+path('M927 0L1352 0L880 1080H526Z',K)+path('M849 0H951L543 1080H441Z',O)+ball(1638,275,291,-15)+group(car(0,'denial',1345,710,1.33,-13),0,0)+group(tag('HONOR DUELS    /    01',0,0,542,W,K,61)+txt('LAG?',0,406,425,795,K,false,W,22)+box(-379,462,758,250,O,K,10)+txt('11 ms',0,675,220,609),495,192,1,-6)+grain
return burst(538,870,610)+group(tag('HONOR DUELS    /    01',0,0,523,W,K,59)+txt('LAG?',0,380,387,864,K,false,W,24),525,345,1,-6)+ball(778,881,241)+car(0,'denial',485,1060,1.28,-12)+group(box(-332,-137,664,189,O,K,11)+txt('11 ms',0,19,160,505),542,1412,1,-5)+grain
}
function caption(words,t,k){
let text=words.map(w=>w.word.toUpperCase()).join(' '),size=Math.min(90,1600/text.length),active=words.findIndex(w=>w.start_s<=t&&w.end_s>t)
let row=words.map((a,i)=>'<span style="color:'+(i===active?colors[k]:W)+'">'+a.word.toUpperCase()+'</span>').join(' ')
return '<foreignObject x="40" y="1344" width="970" height="191"><div xmlns="http://www.w3.org/1999/xhtml" style="font: '+size+'px/1.23 Big;text-align:center;white-space:nowrap;margin-top:14px;"><span style="background:#101013;border:6px solid white;padding:3px 29px 9px;display:inline-block">'+row+'</span></div></foreignObject>'
}
export function scene({beats,words,cast,mode},frame){
if(mode==='thumbnail')return cover(true)
if(mode==='cover')return cover()
if(mode)return asset(mode)
let t=frame/30,i=beats.findIndex(b=>b.end_s>t),b=beats[i],f=frame-30*b.start_s,n=Math.floor(f/3),u=n/(10*b.seconds),e=ease(Math.min(1,n/5)),k=cast[i],a='',p=0
const hero=(m,x,y,s,r=0)=>car(k,m,x,y,s,r,true,90*n,k===1)
const move=(g)=>group(g,(1-e)*870,0)

switch(i){
case 0:a=garage()+rays(540,950,650,n,W)+oval(550,1245,540,90,K)+hero('smug',492,1021,1.16+.12*u,-7)+title()+plate(0,217,896,-6);break
case 1:a=burst(513,968,470,n)+box(0,890,1080,436,hatch)+move(hero('serene',555,962,1.29+.2*u,6))+tag('VEX   /   UNDEFEATED',532,378,642)+ball(188,1179,158,0)+stars(831,742,n*2)+bubbles('NICE SHOT!',456,587,597);break
case 2:a=garage()+box(0,0,1080,575,W)+box(0,0,1080,574,dot)+car(0,'smug',660,558,1.32,4,false)+brush('?',246,531,205,178,K,-14)+split+hero(n<12?'deadpan':'side-eye',555,1080,1.09,0)+plate(2,853,910)+tag('WIN WITHOUT BLAMING LAG?',530,791,820,W,K,73);break
case 3:a=garage(-5)+runLines(u)+hero('smug',485+u*115,978+6*(n%2),1.36,-5)+brush('VROOM',508,620,227,818,O)+tag('●   REC',241,344,172,W,K,45).replace('●','•');break
case 4:a=group(garage(),1080,1920,1,180)+runLines(u)+car(0,'strained',-279+1610*u,817-129*u,1,-186,false,83*n,true)+path('M-50 1142L1100 892V1600H-50Z',K,W,17)+group(crowd(),0,1104)+hero('deadpan',544,1220,.91,-5)+plate(2,830,1040,-6)+brush('SKRRRT',490,507,146,690);break
case 5:a=burst(540,925,390,n)+many(13,j=>group(path('M-42 -1120L0 -'+(225+e*371+j%3*79)+'L69 -811Z',j%2?K:dot,K,6),540,864,1,j*27+13))+hero('strained',538,868,1.13,160+u*44)+ball(514,1206,137,n*6)+bubbles('A FLIP RESET?!',543,469,907);break
case 6:a=box(0,0,1080,1920,K)+group(box(-20,180,1120,716,W)+box(-20,182,1120,711,dot)+box(112,283,847,545,W,K,14)+tag('STRANGER    /    CHAT',537,385,478,W,K,54)+txt('“WHAT A',535,582,152,670)+txt('SAVE!”',536,766,182,560),0,24,1,-2)+hero('smug',562,1202,1.62+.19*u,-5)+stars(238,980,3*n)+stars(833,907,23);break
case 7:a=burst(540,933,578,n)+hero('strained',542,595+u*146,1.03,175+5*u)+ball(537,1136-93*u,188,n*3)+many(2,j=>group(path('M-55 0H55M0 -55V55','none',K,6)+oval(0,0,65,65,'none',K,3),j?839:492,887,1,7*n));break
case 8:a=garage()+rays(540,885,518,n,W)+ball(527-121*u,1084-79*Math.sin(u*3.14),164,n*14)+hero('smug',520+197*u,636-145*Math.sin(u*3.14),1.07,180+335*u)+runLines(u);break
case 9:a=garage()+goal()+car(0,'denial',791+u*414,685+u*u*390,.91,165+164*u,true,32*n)+ball(841-540*u,1044+68*u,136,-340*u)+brush('WHIFF',492,468,186,817,O,-6)+sweat(n);break
case 10:a=garage()+goal()+ball(302-165*Math.min(1,3*u)+116*Math.max(0,u-.4),1106-93*Math.abs(Math.sin(6*u)),143,-247*u)+hero('side-eye',878,1197,.78,-8)+brush('CLANG',715,804,116,477)+stamp('OWN GOAL',531,438,750,-7)+plate(2,765,1018,-8);break
case 11:a=burst(540,977,604,n)+tag('VEX    1   –   0    CHIP',540,363,653)+hero('serene',523,995,1.34+.21*u,6)+stars(217,838,n*4)+bubbles('WHAT A SAVE!',557,580,786);break
case 12:a=burst(540,1027,628,n)+hero('denial',514,1157,1.62,2)+sweat(n)+ (n>=7?group(ping(),0,0):brush('?!',522,682,289,381,O));break
case 13:a=garage()+rays(540,914,644,n,W)+hero('smug',498,1037,1.21,-7)+tag('EP 2: REMATCH',531,475,814,W,K,135)+stamp('FILED',547,690,421,-8,O)+plate(0,236,872,-6);break
}
if([0,5,9,10].includes(i)&&f===1)return box(0,0,1080,1920,W)
if([5,9,10,12].includes(i))p=(i===12?Math.max(0,5-Math.abs(n-7)):Math.max(0,5-n))*4
return box(0,0,1080,1920,W)+group(a,p*Math.sin(n*4),p*Math.cos(n*3))+panel()+grain+caption(words.filter(w=>w.id===b.id),t,k)
}


