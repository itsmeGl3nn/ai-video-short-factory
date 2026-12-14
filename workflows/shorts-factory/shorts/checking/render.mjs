import {readFileSync,mkdtempSync,mkdirSync,writeFileSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {bundle} from '@remotion/bundler';
import {openBrowser,selectComposition,renderStill,renderMedia} from '@remotion/renderer';
const here=dirname(fileURLToPath(import.meta.url)),job=resolve(process.argv[2]),mode=process.argv[3];
const load=f=>JSON.parse(readFileSync(join(job,f),'utf8'));
const spec=load('02_script.json'),out=join(job,'out'),visual=join(job,'assets/visual');
const scratch=resolve(here,'../../../../.factory/tmp');
mkdirSync(scratch,{recursive:true});
const temp=mkdtempSync(join(scratch,'checking-')),publicDir=join(temp,'public');
mkdirSync(publicDir);
const serveUrl=await bundle({entryPoint:join(here,'frames.jsx'),publicDir,outDir:join(temp,'bundle')});
const browserExecutable=process.env.HYPERFRAMES_BROWSER_PATH;
const browser=await openBrowser('chrome',{browserExecutable});
const options={browserExecutable,serveUrl,puppeteerInstance:browser,timeoutInMilliseconds:90000};
async function setup(id,inputProps){
    return {...options,inputProps,composition:await selectComposition({...options,id,inputProps})};
}
try{
    if(mode!=='render'){
        for(const [sheet,file] of [['Dex','Dex'],['Nina','Nina'],['Mr. Fee','Mr-Fee']]){
            await renderStill({...await setup('Reference',{sheet}),frame:0,imageFormat:'png',output:join(out,file+'.png')});
        }
    }
    if(mode!=='assets'){
        const opt=await setup('FreeChecking',{beats:spec.beats,words:load('assets/audio/words.json')});
        if(mode==='proof'){
            for(const b of spec.beats)await renderStill({...opt,frame:30*b.start_s+Math.floor(b.seconds*20),scale:.3333333333333333,output:join(visual,b.id+'.png'),imageFormat:'png'});
        }else{
            const picture=join(job,'picture.mp4');
            await renderMedia({...opt,codec:'h264',pixelFormat:'yuv420p',concurrency:3,outputLocation:picture,
                overwrite:true,muted:true,crf:15,onProgress:({renderedFrames:f})=>{if(f>0&&f%90===0)writeFileSync(join(job,'frames.txt'),String(f))}});
            execFileSync(process.env.FFMPEG,['-v','error','-y','-i',picture,'-i',join(job,'assets/audio/mix.wav'),
                '-map','0:v:0','-map','1:a:0','-vf','scale=in_range=auto:out_range=tv,format=yuv420p','-color_range','tv',
                '-c:v','libx264','-crf','15','-preset','veryfast','-threads','4',
                '-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',join(out,'encoding.mp4')]);
        }
    }
}finally{await browser.close({silent:true})}
