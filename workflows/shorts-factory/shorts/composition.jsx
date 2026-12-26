import React, {useLayoutEffect, useRef} from 'react';
import {Composition, registerRoot, useCurrentFrame} from 'remotion';
import {arena} from './arena';
import {lifestyle} from './lifestyle';
import {prime} from './prime';
import {stickman} from './stickman';
import {footballSpeed} from './football-speed';

function Shot(props) {
    const frame = useCurrentFrame();
    const host = useRef();
    const draw = useRef();
    useLayoutEffect(() => {
        if (!draw.current) draw.current = props.niche==='football-speed' ? footballSpeed(props) :
            props.niche==='stickman' ? stickman(props) :
            props.beats[0].action==='faceoff' ? prime(props) :
            props.topic ? lifestyle(props) : arena(props);
        const idx = props.beats.findIndex(beat => frame < beat.end_s * 30);
        const canvas = draw.current(idx, frame - props.beats[idx].start_s * 30);
        if (!host.current.firstChild) host.current.appendChild(canvas);
    }, [frame, props]);
    return <div ref={host}/>;
}
function Root() {
    return <Composition id="NightLeague" component={Shot} durationInFrames={30}
        width={1080} height={1920} fps={30}
        calculateMetadata={({props}) => ({durationInFrames: props.beats.at(-1).end_s * 30})}/>;
}
registerRoot(Root);
