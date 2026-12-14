import React,{useRef,useLayoutEffect} from 'react'
import {registerRoot,Composition,useCurrentFrame,staticFile,delayRender,continueRender,cancelRender} from 'remotion'
import {drawTrack} from './track'
const hold=delayRender('Type')
new FontFace('Big','url('+staticFile('Anton.ttf')+')').load().then(face=>{document.fonts.add(face);continueRender(hold)}).catch(cancelRender)
function Page(props){
 let f=useCurrentFrame(),render=useRef(),el=useRef()
 useLayoutEffect(()=>{if(!render.current)render.current=drawTrack(props)
 let page=render.current(f);if(!el.current.firstChild)el.current.appendChild(page)},[f])
 return <div ref={el}/>
}
function Root(){return <Composition id="Street" component={Page} width={1080} height={1920} fps={30} durationInFrames={1050} calculateMetadata={({props})=>props.mode==='thumbnail'?{width:1920,height:1080}:{}}/>}
registerRoot(Root)
