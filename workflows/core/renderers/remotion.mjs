import {bundle} from '@remotion/bundler';
import {selectComposition,renderMedia,renderStill} from '@remotion/renderer';
import {mkdtempSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';

export async function render({entryPoint,id,inputProps,outputLocation,still}) {
    // Webpack treats "!" in Windows sandbox temp paths as a loader separator.
    const base = tmpdir().includes('!') ? fileURLToPath(new URL('../../../.factory/tmp/',import.meta.url)) : tmpdir();
    mkdirSync(base,{recursive:true});
    const temp = mkdtempSync(join(base,'factory-remotion-'));
    const publicDir = join(temp,'public');
    mkdirSync(publicDir);
    const serveUrl = await bundle({entryPoint, publicDir, outDir:join(temp,'bundle')});
    const settings = {serveUrl,inputProps,browserExecutable:process.env.HYPERFRAMES_BROWSER_PATH,
        chromiumOptions:{gl:'swiftshader'},timeoutInMilliseconds:90000};
    const composition = await selectComposition({...settings,id});
    if(still){
        const cover = await selectComposition({...settings,id,inputProps:still.inputProps});
        await renderStill({...settings,composition:cover,inputProps:still.inputProps,frame:still.frame,
            output:still.output,imageFormat:'png'});
    }
    await renderMedia({...settings,composition,codec:'h264',pixelFormat:'yuv420p',
        ...(process.env.FACTORY_BINARIES_DIR ? {binariesDirectory:process.env.FACTORY_BINARIES_DIR} : {}),
        concurrency:2,outputLocation,overwrite:true,muted:true,crf:16});
}
