import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
const requireLocal = createRequire(new URL('../.factory/js/package.json',import.meta.url));
const {launch}=await import(pathToFileURL(requireLocal.resolve('puppeteer-core')).href);
const dir=process.argv[2], {width,height,times,checks}=JSON.parse(readFileSync(resolve(dir,'seek.json'),'utf8'));
const browser=await launch({executablePath:process.env.HYPERFRAMES_BROWSER_PATH,headless:'shell',args:['--disable-background-networking','--disable-gpu']});
try {
 const page=await browser.newPage(), errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('requestfailed',r=>errors.push(r.url()));
 await page.setViewport({width,height,deviceScaleFactor:1});
 await page.setOfflineMode(true);
 await page.goto(pathToFileURL(resolve(dir,'index.html')).href);
 await page.evaluate(async()=>{await window.lessonAssetsReady; await document.fonts.ready});
 const sample = async t=>{
   await page.evaluate(t=>window.seekLesson(t),t);
   return createHash('sha256').update(await page.screenshot({type:'png'})).digest('hex');
 };
 const before=await sample(times[0]);
 await sample(times[1]);
 const again=await sample(times[0]);
 if(before!==again) errors.push("Different pictures after out-of-order seek");
 const findings=await page.evaluate(checks=>{
   const failures=[];
   if(!document.fonts.check('600 40px Geist')) failures.push('Font missing');
   for (const [t,word,head,mouth] of checks) {
     window.seekLesson(t);
     const node = document.getElementById('caption');
     const active=node.querySelectorAll('.spoken');
     if(active.length!==1 || active[0].textContent!==word || Number(getComputedStyle(node).opacity)<0.1)
       failures.push('Missing caption at '+t+' '+word);
     const layers=[...document.querySelectorAll('#figure img')].filter(img=>getComputedStyle(img).visibility==='visible' && img.naturalWidth && img.getBoundingClientRect().height>0);
     if(layers.length!==2 || ![head,mouth].every(src=>layers.some(img=>img.getAttribute('src')===src)))
       failures.push('Incorrect presenter at '+t);
     for(const id of ['caption','title']){
        const el=document.getElementById(id), b=el.getBoundingClientRect();
        if(b.left<0 || b.right>innerWidth || b.top<0 || b.bottom>innerHeight || b.height<1)
          failures.push(id+' outside viewport at '+t);
     }
   }
   return failures;
 },checks);
 errors.push(...findings);
 console.log(JSON.stringify({pass:!errors.length,seekHash:before,captions:checks.length,errors}));
 if(errors.length) process.exitCode=1;
} finally {await browser.close()}
