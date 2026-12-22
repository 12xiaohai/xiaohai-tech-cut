import React from 'react';
import {registerRoot,AbsoluteFill,Composition,Sequence,Audio,OffthreadVideo,useCurrentFrame,staticFile,interpolate,Easing} from 'remotion';
import d from './data.json';
const C='#8bd6ff',body={fontFamily:'Microsoft YaHei, sans-serif',color:'white',fontWeight:900}
function Film(){
 const f=useCurrentFrame(),ease=(a,b)=>interpolate(f,[a,b],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.out(Easing.cubic)}),ev=d.events.filter(h=>f>=h.a&&f<h.b)
 const amount=h=>ease(h.a,h.a+9)*(1-ease(h.b-8,h.b)),z=ev.find(h=>h.kind==='zoom'),cue=d.cues.find(c=>f>=c.start_frame&&f<c.end_frame)
 return <AbsoluteFill style={{...body,background:'#080e18'}}>
 <Audio src={staticFile('mic.wav')}/>
 <AbsoluteFill style={{transform:z?'scale('+(1+(z.scale-1)*amount(z))+')':'none',transformOrigin:z?z.x*100+'% '+z.y*100+'%':'center'}}>
 {d.shots.map(h=><Sequence key={h.at} from={h.at} durationInFrames={h.n}><OffthreadVideo muted trimBefore={h.src} src={staticFile(d.src)} style={{width:'100%',height:'100%',objectFit:'contain'}}/></Sequence>)}
 {ev.filter(h=>h.kind==='box'||h.kind==='mask').map((h,i)=><div key={i} style={{position:'absolute',left:h.x*100+'%',top:h.y*100+'%',width:h.w*100+'%',height:h.h*100+'%',...(h.kind==='mask'?{background:'#111827'}:{opacity:amount(h),border:'6px solid '+C,borderRadius:20,boxShadow:'0 0 0 3000px #01091670'})}}/>)}
 </AbsoluteFill>
 {ev.filter(h=>['title','label','number'].includes(h.kind)).map((h,i)=>{
 let n=amount(h),big=h.kind==='title',num=h.kind==='number'
 return <AbsoluteFill key={i} style={{opacity:n,background:big?'linear-gradient(90deg,#040812fa,#060c18ad 54%,transparent)':'none'}}>
 <div style={{position:'absolute',left:h.side==='right'?undefined:94,right:h.side==='right'?94:undefined,top:big?330:105,transform:'translateY('+32*(1-n)+'px) skewX(-5deg)',background:big?'transparent':'#060e1bed',borderLeft:big?'none':'10px solid '+C,padding:'18px 36px',fontSize:big?108:59,lineHeight:1.2,textShadow:'0 4px 12px #0008'}}>
 {h.text}<div style={{color:C,fontSize:num?130:big?128:65}}>{num?Math.round(h.value*ease(h.a,h.a+16)):''}{h.accent}</div></div></AbsoluteFill>})}
 {cue&&<div style={{position:'absolute',bottom:65,width:'100%',textAlign:'center'}}><span style={{fontSize:Math.min(54,1550/cue.text.length),padding:'8px 25px 14px',background:'#02050bd9',borderRadius:12}}>{cue.text}</span></div>}
 </AbsoluteFill>}
registerRoot(()=> <Composition id="Tech" component={Film} durationInFrames={d.n} fps={30} width={1920} height={1080}/>)
