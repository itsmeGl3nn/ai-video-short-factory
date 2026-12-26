import {readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {render} from '../../core/renderers/remotion.mjs';

const dir=resolve(process.argv[2]);
const load=name=>JSON.parse(readFileSync(join(dir,name),'utf8'));
const beats=load('03_visual_manifest.json').beats;
const spec=load('02_script.json');
const inputProps={beats,niche:spec.niche,words:load('assets/audio/words.json'),
    ...(spec.niche==='lifestyle' ? {topic:spec.topic} : {sport:spec.sport})};
if (load('02_script.json').presenter) inputProps.tracks=load('assets/audio/presenter.json').tracks;
const picture=join(dir,'picture.mp4');
await render({entryPoint:fileURLToPath(new URL('./composition.jsx',import.meta.url)),
    id:'NightLeague',inputProps,outputLocation:picture,
    still:{inputProps:{...inputProps,poster:true},frame:18,output:join(dir,'out/cover.png')}});
const ff=(...args)=>execFileSync(process.env.FFMPEG,['-v','error','-y',...args]);
ff('-i',picture,'-i',join(dir,'assets/audio/mix.wav'),'-map','0:v','-map','1:a',
   '-vf','scale=in_range=auto:out_range=tv,format=yuv420p','-color_range','tv',
   '-c:v','libx264','-crf','16','-threads','4','-preset','veryfast',
   '-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac',
   '-b:a','160k','-movflags','+faststart',join(dir,'out/encoding.mp4'));
const still=(at,name)=>ff('-ss',String(at),'-i',picture,'-frames:v','1','-q:v','2',join(dir,name));
for(const b of beats) still(b.start_s+b.seconds/2,'assets/visual/'+b.id+'.jpg');
