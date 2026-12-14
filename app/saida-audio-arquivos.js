/* NT_CIFRAS_AUDIO_FILES_V1 */
function ntWavFile(samples,sampleRate){
 const bytes=new Uint8Array(44+samples.length*2);
 const view=new DataView(bytes.buffer);
 const ascii=new TextEncoder();
 bytes.set(ascii.encode('RIFF'),0);
 view.setUint32(4,bytes.length-8,true);
 bytes.set(ascii.encode('WAVEfmt '),8);
 view.setUint32(16,16,true);
 view.setUint16(20,1,true);
 view.setUint16(22,1,true);
 view.setUint32(24,sampleRate,true);
 view.setUint32(28,sampleRate*2,true);
 view.setUint16(32,2,true);
 view.setUint16(34,16,true);
 bytes.set(ascii.encode('data'),36);
 view.setUint32(40,samples.length*2,true);
 for(let i=0;i<samples.length;i++){
  const sample=Math.max(-1,Math.min(1,samples[i]));
  view.setInt16(44+i*2,Math.round(sample*32767),true);
 }
 return new Blob([bytes],{type:'audio/wav'});
}

function ntCreateFileInstrument({volume,synthSettings,onError}){
 const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
 const supported=Boolean(Offline&&'preservesPitch' in HTMLMediaElement.prototype);
 const clips=new Map();
 const playing=new Set();
 const sampleRate=32000;
 let preparation=0;

 function rootNote(preset,note){
  return preset==='drums'?note:Math.min(126,Math.round(note/6)*6);
 }

 async function renderClip(preset,note,patch){
  const seconds=preset==='drums'?1.36:(preset==='bass'||preset==='guitar'?3.1:10);
  const context=new Offline(1,Math.ceil(sampleRate*seconds),sampleRate);
  const voice=ntCreateInstrumentVoices(context,context.destination).play(preset,note,127,patch);
  const buffer=await context.startRendering();
  const samples=buffer.getChannelData(0);
  const tail=Math.round(sampleRate*.025);
  for(let i=0;i<tail;i++)samples[samples.length-tail+i]*=(tail-i-1)/tail;
  return {file:ntWavFile(samples,sampleRate),release:voice?.release||0.12};
 }

 function sample(preset,root,settings){
  const patch=preset==='synth'?settings??synthSettings():undefined;
  const key=preset+':'+root+(patch?':'+JSON.stringify(patch):'');
  let clip=clips.get(key);
  if(!clip){
   clip=renderClip(preset,root,patch).catch(error=>{
    if(clips.get(key)===clip)clips.delete(key);
    throw error;
   });
  }
  clips.delete(key);
  clips.set(key,clip);
  if(clips.size>32)clips.delete(clips.keys().next().value);
  return clip;
 }

 async function prepare(preset,notes,patch){
  const generation=++preparation;
  const roots=new Set(notes.map(note=>rootNote(preset,note)));
  for(const note of roots){
   if(generation!==preparation)return;
   try{await sample(preset,note,patch)}catch{return}
  }
 }

 function setLevel(hit){
  if(hit.player)hit.player.volume=Math.max(0,Math.min(1,volume()*hit.velocity/127*hit.fade));
 }

 function stop(hit){
  if(!playing.delete(hit))return;
  clearTimeout(hit.timer);
  if(hit.player){
   hit.player.onended=null;
   hit.player.pause();
   hit.player.removeAttribute('src');
   hit.player.load();
   URL.revokeObjectURL(hit.url);
  }
 }

 function release(hit){
  if(!playing.has(hit))return;
  hit.released=true;
  if(!hit.started||hit.timer)return;
  const delay=Math.max(0,90-(performance.now()-hit.started));
  const start=performance.now()+delay;
  const duration=Math.max(35,hit.releaseTime*1000);
  function fade(){
   const remaining=1-(performance.now()-start)/duration;
   if(remaining<=0){stop(hit);return}
   hit.fade=Math.min(1,remaining);
   setLevel(hit);
   hit.timer=setTimeout(fade,16);
  }
  hit.timer=setTimeout(fade,delay);
 }

 function play(preset,note,velocity,patch){
  const oneShot=preset==='drums';
  if(oneShot&&note===42){
   for(const hit of playing)if(hit.preset==='drums'&&hit.note===46)stop(hit);
  }
  if(playing.size>=12)stop(playing.values().next().value);
  const hit={preset,note,velocity,fade:1,started:0,player:null,url:null,released:false,timer:0};
  playing.add(hit);
  const root=rootNote(preset,note);
  const ready=sample(preset,root,patch).then(clip=>{
   if(!playing.has(hit))return;
   hit.releaseTime=clip.release;
   hit.url=URL.createObjectURL(clip.file);
   const player=new Audio(hit.url);
   hit.player=player;
   player.preservesPitch=false;
   player.playbackRate=2**((note-root)/12);
   setLevel(hit);
   player.onended=()=>stop(hit);
   return player.play().then(()=>{
    if(!playing.has(hit))return;
    hit.started=performance.now();
    if(hit.released)release(hit);
    return true;
   });
  }).catch(error=>{
   if(!playing.has(hit))return;
   stop(hit);
   onError(error);
  });
  return {
   oneShot,ready,stop:()=>stop(hit),releaseFile:()=>release(hit),
   releaseTimed(immediate){if(immediate||!hit.started)stop(hit);else release(hit)}
  };
 }

 return {
  supported,prepare,play,
  stopAll:()=>{preparation++;for(const hit of playing)stop(hit)},
  updateVolume:()=>{for(const hit of playing)setLevel(hit)}
 };
}
