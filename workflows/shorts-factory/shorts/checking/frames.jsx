import React,{useLayoutEffect,useRef} from 'react';
import {Composition,registerRoot,useCurrentFrame} from 'remotion';
import {draw} from './scenes';
function Frame(props){
    const canvas=useRef(), frame=useCurrentFrame();
    useLayoutEffect(()=>{draw(canvas.current.getContext('2d'),props,frame)},[frame,props]);
    return <canvas width={props.sheet?1920:1080} height={props.sheet?1080:1920} ref={canvas}/>;
}
const Root=()=><>
    <Composition id="FreeChecking" component={Frame} width={1080} height={1920} durationInFrames={1350} fps={30}/>
    <Composition id="Reference" component={Frame} width={1920} height={1080} durationInFrames={1} fps={30}/>
</>;
registerRoot(Root);
