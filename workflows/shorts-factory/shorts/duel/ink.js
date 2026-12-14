// Original Underground vector artwork. Dimensions are in 1080-wide page units.
export const K='#101013', W='#fffef8', G='#a7a7a7', O='#ff651b', T='#00c5b4', Y='#ffbf24'
export const names=['Chip','Vex','Gus'], colors=[O,Y,T]
export const many=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
export const path=(d,c=K,s='none',w=0)=>'<path d="'+d+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+w+'"/>'
export const box=(x,y,w,h,c=K,s='none',b=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+b+'"/>'
export const oval=(x,y,a,b,c,s='none',w=0)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+a+'" ry="'+b+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+w+'"/>'
export const group=(v,x=0,y=0,s=1,r=0,sy=s)=>'<g transform="translate('+x+' '+y+') rotate('+r+') scale('+s+' '+sy+')">'+v+'</g>'
export const txt=(t,x,y,h,w,c=K,brush=false,s='none',b=0)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" font-family="'+(brush?'Rush':'Big')+'" font-size="'+h+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+b+'" paint-order="stroke" textLength="'+w+'" lengthAdjust="spacingAndGlyphs">'+t+'</text>'
export const dot='url(#dots)', hatch='url(#lines)', steel='url(#steel)'
export const defs=`<defs>
<pattern id="dots" patternUnits="userSpaceOnUse" width="10" height="10"><path fill="#15151a" d="M0 0h3a3 3 0 0 1-3 3M10 0H7a3 3 0 0 0 3 3M0 10h3a3 3 0 0 0-3-3M10 10H7a3 3 0 0 1 3-3"/><circle cx="5" cy="5" r="2.8"/></pattern>
<pattern id="lines" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0 9L9 0M-1 1L1 -1M8 10L10 8" stroke="#111" stroke-width="2.8"/></pattern>
<linearGradient id="steel" x2=".2" y2="1"><stop stop-color="#fff"/><stop offset=".3" stop-color="#b4b4b4"/><stop offset=".31" stop-color="#fafafa"/><stop offset=".64" stop-color="#eee"/><stop offset=".65" stop-color="#888"/><stop offset="1" stop-color="#333"/></linearGradient>
<pattern id="paper" width="183" height="181" patternUnits="userSpaceOnUse">${many(125,i=>path('M'+(i*i*773%183)+' '+(i*i*71%181)+'l'+(i%5+1)+' -1v1.6z',i%2?K:W))}</pattern>
<pattern id="net" width="54" height="68" patternUnits="userSpaceOnUse"><path d="M0 0L54 68M54 0L0 68" stroke="white" stroke-width="5"/></pattern>
</defs>`
export function rays(x,y,rad,phase=0,c=K,n=100){
return group(path(many(n,i=>{let a=6.283*(i+.21*Math.sin(i*19))/n, r=rad*(1.05+.25*Math.cos(43*i+phase)+.18*Math.sin(12*i)), b=a+.004+(i%6)*.002
return 'M'+Math.round(2000*Math.cos(a))+' '+Math.round(2000*Math.sin(a))+'L'+Math.round(r*Math.cos(a))+' '+Math.round(r*Math.sin(a))+' '+Math.round(2000*Math.cos(b))+' '+Math.round(2000*Math.sin(b))+'Z'}),c),x,y)}
function tire(x,y,s,c,spin=0){
return group(oval(-11,0,72,86,K,W,4)+oval(0,0,65,83,'#242426',K,6)+oval(4,0,53,67,K,'#555',3)+oval(6,0,46,59,K,W,5)+group(many(7,i=>group(path('M-6 0L-13 -43L-5 -45L7 -6Z',steel),0,0,1,spin+360*i/7)),6,0,1,0,1.26)+oval(6,0,17,22,K,c,5)+oval(6,0,6,8,W),x,y,s)}
export function eye(m,c){
let wide=m==='denial'||m==='wow',flat=m==='deadpan'||m==='side-eye',strain=m==='strained'
let pupil=wide?8:16, p=m==='side-eye'?-21:5
return many(2,i=>group(oval(0,0,wide?42:36,34,W,K,4)+oval(p,0,pupil,wide?14:27,K)+oval(p+3,-7,4,5,W)+
(wide?path('M-43 -39Q-12 -64 38 -33Q-14 -49 -43 -39',K):
path(flat?(i&&m==='side-eye'?'M-50 -45H45V-26L-50 0Z':'M-50 -45H45V-1H-50Z'):m==='serene'?'M-46 -42H46V-1Q0 -14 -46 0Z':'M-50 -47H45V17L-50 -24Z',K))+
(strain?path('M-50 37L38 10L49 48H-50Z',K):''),i?80:-80,0,i?-1:1,0,1))}
export function drop(x,y,s=1){return group(path('M0 -54Q-60 27 -10 39Q48 46 21 -15Z',W,K,7)+path('M-12 -10Q-35 26 -5 28Q-21 18 -12 -10',K),x,y,s)}
export function car(k,m,x,y,s=1,r=0,active=true,spin=0,mirror=false){
let chip=k===0,vex=k===1,gus=k===2,c=active?colors[k]:G,body=chip?'#505056':vex?K:'#a5a5a7',h=chip?0:vex?57:20
let wing=chip?path('M74 174L48 57L72 48L110 153L219 135L206 53H224L248 156Z',steel,K,9)+path('M2 74L31 22L296 5L275 46L54 85Z',K,W,5)+path('M1 92L0 13L74 3L73 70Z',c,K,8)+path('M87 42L276 18L258 32L88 53Z',c):''
let base=path('M44 181L149 142L304 127L641 152L765 213L790 309L780 356L476 399L69 350L25 311Z',K,W,12)+path('M44 181L149 142L304 127L641 152L765 213L790 309L780 356L476 399L69 350L25 311Z',body,K,8)
let roof=path('M79 174L'+(chip?'140 61Q163 30 277 30':'222 49Q269 29 323 30')+'L501 22Q542 19 566 52L646 166L333 203Z',body,K,10)+path('M104 163L'+(chip?'163 73L217 63':'239 70L264 65')+'L311 62L313 167Z',K,K,7)+path('M163 153L217 77L276 71L201 153Z','#555')+path('M305 55Q461 22 538 39L626 162L337 183Z',K,W,5)+path('M333 65L416 49L343 130Z M513 48L540 50L605 145Z','#454549')+path('M141 53L228 26L492 15L524 23L260 41Z',c,K,4)+group(eye(m,c),469,116,1,-3)+path('M329 177L278 165L273 137L324 136L350 154Z',c,K,8)
let hood=path('M330 187L635 156L759 205L772 229L485 271Z',vex?'#28282b':steel,K,8)+path('M351 192L621 163L567 181L409 212L467 228L661 196L512 238Z',body)+(chip?path('M502 170L561 165L711 209L656 226Z',c):path('M502 170L515 168L676 222L660 225Z',gus?W:c))+path('M581 190L687 218L665 222Z M565 180L592 185L572 186Z',K)+path('M414 213L531 188L592 207L462 232Z',K,W,3)+path('M448 216L557 205L468 226Z',W)
let flank=path('M63 189L316 184L425 224L203 206Z',W)+path('M178 211L353 224L297 344L177 313Z',hatch)+(chip?path('M176 252L346 224L307 263L356 254L282 318L184 301Z',c):gus?path('M176 241L333 248L312 283L177 270Z',W):path('M171 253L353 265L353 275L171 260Z',c))+path('M170 266L304 250L219 277L254 279L169 300Z M243 297L326 271L265 301Z',K)+path('M175 171L184 306L261 343L284 341L329 190','none',K,5)+path('M46 197L87 196L69 228L35 221Z',c,K,6)+path('M161 330L351 354L388 382L144 350Z',K,W,3)
let face=path('M465 255L780 215L786 279L481 325Z',K,K,6)+path('M475 255L573 257L602 288L496 298Z M709 244L773 226L772 258L693 277Z',W,c,6)+path('M484 264L559 265L553 270L502 278Z M718 256L765 236L756 249Z',G)+
(gus?path('M517 249L536 272L521 277L546 299L530 280L553 278Z'):'')+
path('M484 335L785 289L786 336L467 386Z',K,W,4)+path(m==='denial'||m==='wow'?'M599 346Q630 287 684 330Q646 318 599 346Z':m==='deadpan'||m==='side-eye'?'M576 337L716 314L716 321L576 344Z':'M558 326Q633 352 715 303Q656 363 558 326Z',W)+path('M457 388L794 330L798 351L465 409Z',c,K,7)
let wheels=many(2,i=>{let a=i?375:112,b=i?331:288,z=i?1.03:.82;return group(path('M-98 12Q-93 -112 -13 -111Q68 -112 88 20L70 19L-91 34Z',K,W,5)+path('M-102 -10Q-53 -199 76 -56Q-28 -162 -102 -10Z',c,K,5)+tire(0,0,1,c,spin),a,b,z)})
let art=wing+base+group(roof,0,h,1,0,(185-h)/185)+flank+hood+face+wheels+(m==='denial'||m==='strained'?drop(609,85+h,.75):'')
return group(group(art,-400,-210),x,y,(mirror?-1:1)*s*(gus?1.11:1),r,s*(vex?.88:1))}
export function direct(k,m,side){
let c=colors[k],base=[ '#505056',K,G][k], h=k===1?45:0
if(side)return group((k===0?path('M25 46H174V70H79L114 179H83Z',c,K,9):'')+path('M27 191L145 151L235 56L469 56L631 151L766 176L788 275H23Z',base,K,10)+path('M177 149L248 77H342V147ZM364 77H459L580 147H364Z',K,W,4)+path('M25 179H611L269 223L474 209L158 267L51 239Z',c)+path('M697 170L760 184L776 213L705 197Z',W,K,6)+tire(155,262,1,c)+tire(635,262,1,c),140,0,1,0,k===1?.78:1)
return group((k===0?box(-340,12,680,42,K)+box(-345,5,55,69,c,K,8)+box(290,5,55,69,c,K,8):'')+box(-292,234,99,142,K)+box(193,234,99,142,K)+path('M-315 323L-300 207L-229 63Q0 8 229 63L300 207L315 323Z',base,K,12)+path('M-265 196L-207 78Q0 34 207 78L265 196Z',K,W,5)+group(eye(m,c),0,144,1.3)+path('M-270 207H270L311 254H-311Z',steel,K,7)+box(-32,205,64,47,c)+box(-302,263,604,59,K)+many(2,i=>group(path('M-292 243L-119 254L-76 290H-275Z',W,c,6),0,0,i?-1:1,0,1))+(k===2?path('M-218 239L-187 266L-212 273L-177 296L-192 279L-168 266Z'):'')+box(-311,322,622,16,c,K,5),540,h,1,0,k===1?.82:1)}
export function ball(x,y,r,a=0){
let patch=path('M0 -31L32 -7L20 27H-20L-32 -7Z')
return group(oval(0,0,100,100,W,K,9)+path('M-97 19Q-8 132 95 -27Q90 82 11 97Q-72 100 -97 19',dot)+patch+many(5,i=>group(path('M0 -27L-9 -69L-48 -86M-9 -69L27 -95','none',K,5)+path('M-40 -90L-9 -62L22 -83L11 -99Z'),0,0,1,i*72))+path('M-87 -5Q-70 -84 12 -88Q-59 -69 -87 -5',W),x,y,r/100,a)}
export function crowd(){
return many(9,i=>group(path('M0 80L6 40L23 9L91 5L115 49V81Z',i%3?G:W,K,6)+path('M18 41L31 16H83L101 41ZM3 47H111V80H3Z')+path('M10 54H42L46 64H12ZM71 54H106L101 64H68Z',W),i*131-49,0,1,0,.8+(i%3)/10))}
export function garage(tilt=0){
let floor=box(-500,950,2080,1600,W)+box(-500,970,2080,1350,dot)+many(15,i=>path('M540 902L'+(-3000+i*500)+' 2220l60 0Z',K))+many(7,i=>box(-410,965+i*i*28,2000,8+i*3,K))+path('M510 968L340 2160H685L550 968Z',W)
let roof=box(-500,-600,2250,1600,'#202024')+many(13,i=>group(path('M-17 -1742L-4 0H4L17 -1742Z',i%2?W:G),540,895,1,12*(i-6)))+many(5,i=>box(-440,626-i*i*55,2050,25+i*15,K,W,3))
let tier=box(-450,70,2100,35,K)+box(-450,92,2100,9,W)+crowd()+group(crowd(),1155,0)+group(crowd(),-1155,0)
return group(roof+floor+group(tier,0,637)+group(tier,0,743)+group(tier,0,849),0,0,1,tilt)}


