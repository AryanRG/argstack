import React from 'react';
import {AbsoluteFill,Composition,OffthreadVideo,registerRoot,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';

const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>1-Math.pow(1-clamp(x),3);
function Motion({source,cues,railOffsetY=0}){
 const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps;
 const cue=cues.find(c=>t>=c.start && t<c.end);
 const bg=<OffthreadVideo muted src={staticFile(source)} style={{width:'100%',height:'100%'}}/>;
 if(!cue)return <AbsoluteFill>{bg}</AbsoluteFill>;
 const local=t-cue.start,remaining=cue.end-t,enter=ease(local/.38),exit=ease(remaining/.26),v=enter*exit;
 const [x,y,w,h]=cue.focus;const accent='#176b52';
 return <AbsoluteFill style={{background:'#172622'}}>{bg}
 <svg viewBox="0 0 1920 1080" style={{position:'absolute',inset:0,width:'100%',height:'100%'}} aria-hidden="true">
 <g opacity={v} fill="none" stroke={accent} strokeWidth="4" strokeLinecap="round">
 {[ [x,y,1,1],[x+w,y,-1,1],[x,y+h,1,-1],[x+w,y+h,-1,-1] ].map(([a,b,s,d],i)=><path key={i} d={`M${a},${b+d*(8+12*enter)} V${b} H${a+s*(10+22*enter)}`}/>)}
 </g>
 <g transform={`translate(0,${railOffsetY+(1-enter)*12})`} opacity={v}>
 <rect x="166" y="854" width="1588" height="72" rx="9" fill="#203a31"/>
 <rect x="166" y="854" width="5" height="72" rx="2" fill="#b8dc8a"/>
 <text x="194" y="897" fill="#c9e2af" fontFamily="Arial, sans-serif" fontWeight="700" fontSize="19" letterSpacing="2.3">{cue.kicker}</text>
 <path d="M482 875v30" stroke="#648374"/>
 {cue.parts.map((part,i)=>{let u=ease((local-.10-i*.12)/.32);return <text key={i} x={part.x} y={900+8*(1-u)} opacity={u} fill={part.accent?'#d8f3ab':'#f7f5e8'} fontFamily={part.accent?'Georgia, serif':'Arial, sans-serif'} fontSize={part.accent?35:29} fontWeight={part.accent?'bold':'normal'}>{part.text}</text>})}
 </g></svg></AbsoluteFill>;
}
const Root=()=> <Composition id="DemoMotion" component={Motion} durationInFrames={570} fps={30} width={1920} height={1080} defaultProps={{source:'walkthrough.mp4',cues:[]}} calculateMetadata={({props})=>({durationInFrames:props.frames??570})}/>;
registerRoot(Root);
