import React from 'react'
import {registerRoot,Composition,useCurrentFrame,staticFile,delayRender,continueRender,cancelRender} from 'remotion'
import {defs} from './ink'
import {scene} from './page'
const hold=delayRender('Lettering')
Promise.all([['Big','Anton'],['Rush','PermanentMarker']].map(async ([family,file])=>{
const face=await new FontFace(family,'url('+staticFile(file+'.ttf')+')').load()
document.fonts.add(face)
})).then(()=>continueRender(hold)).catch(cancelRender)
function Page(props){
let f=useCurrentFrame()
return <svg width="100%" height="100%" viewBox={props.mode==='thumbnail'?'0 0 1920 1080':'0 0 1080 1920'} strokeLinejoin="round" dangerouslySetInnerHTML={{__html:defs+scene(props,f)}}/>
}
function Root(){return <Composition id="Underground" component={Page} width={1080} height={1920} fps={30} durationInFrames={1050} calculateMetadata={({props})=>props.mode==='thumbnail'?{width:1920,height:1080}:props.mode&&props.mode!=='cover'?{width:2160,height:3840}:{}}/>}
registerRoot(Root)
