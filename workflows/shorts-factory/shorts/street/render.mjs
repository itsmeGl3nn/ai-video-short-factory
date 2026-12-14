import {readFileSync,writeFileSync,mkdtempSync,mkdirSync,copyFileSync,existsSync} from 'node:fs'
import {dirname,join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {tmpdir,homedir} from 'node:os'
import {execFileSync} from 'node:child_process'
import {bundle} from '@remotion/bundler'
import {openBrowser,selectComposition,renderStill,renderMedia} from '@remotion/renderer'
const home=dirname(fileURLToPath(import.meta.url)), job=resolve(process.argv[2]), step=process.argv[3], pic=join(job,'assets/visual')
const tmp=mkdtempSync(join(tmpdir(),'underground-')),publicDir=join(tmp,'public')
mkdirSync(publicDir)
for(let f of ['Anton.ttf'])copyFileSync(join(home,'../duel',f),join(publicDir,f))
const serveUrl=await bundle({entryPoint:join(home,'frames.jsx'),publicDir,outDir:join(tmp,'bundle')})
const settings={serveUrl,browserExecutable:process.env.HYPERFRAMES_BROWSER_PATH||join(homedir(),'.cache/hyperframes/chrome/chrome-headless-shell/win64-152.0.7977.30/chrome-headless-shell-win64/chrome-headless-shell.exe'),chromiumOptions:{gl:'angle'},timeoutInMilliseconds:90000}
settings.puppeteerInstance=await openBrowser('chrome',{browserExecutable:settings.browserExecutable,chromiumOptions:settings.chromiumOptions})
const load=f=>JSON.parse(readFileSync(join(job,f),'utf8').replace(/^\uFEFF/,''))
const ep=load('02_script.json').beats[0].action==='street02'?2:1
const base={ep,beats:load('02_script.json').beats,cast:ep===2?[0,1,2,0,1,0,2,0,1,0,2,0,0,2]:[0,1,2,0,2,0,0,0,0,0,2,1,0,0],words:step==='render'?load('assets/audio/words.json'):[]}
const comp=async(mode)=>{let inputProps={...base,mode},composition=await selectComposition({...settings,inputProps,id:'Street'});return {...settings,inputProps,composition}}
const still=async(mode,output,frame=0,scale=1)=>renderStill({...await comp(mode),frame,scale,output,imageFormat:'png'})
if(step==='proof'){
for(let i of [0,1,2,7,8,13])await still('',join(job,i+'.png'),base.beats[i].start_s*30+32,.5)
await still('thumbnail',join(job,'thumbnail.png'),0,.5)
}else if(step==='assets'){
await still('cover',join(job,'out/cover.png'))
await still('thumbnail',join(job,'out/thumbnail.png'))

}else if(step==='render'){
let opt=await comp(''),movie=join(job,'picture.mp4')
await renderStill({...opt,frame:12,output:join(pic,'proof.png'),imageFormat:'png'})
await renderMedia({...opt,codec:'h264',pixelFormat:'yuv420p',concurrency:2,outputLocation:movie,overwrite:true,muted:true,crf:15,onProgress:({renderedFrames:f})=>{if(f%50===0&&f)writeFileSync(join(job,'frames.txt'),String(f))}})
let ff=(...args)=>execFileSync(process.env.FFMPEG,['-v','error','-y',...args])
ff('-i',movie,'-i',join(job,'assets/audio/mix.wav'),'-map','0:v','-map','1:a','-vf','scale=in_range=auto:out_range=tv,format=yuv420p','-color_range','tv','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',join(job,'out/encoding.mp4'))
for(let b of base.beats)ff('-ss',String(b.start_s+b.seconds/2),'-i',movie,'-frames:v','1','-q:v','2',join(pic,b.id+'.jpg'))
}

await settings.puppeteerInstance.close({silent:true})


