/* NT_CIFRAS_GUITAR_DRUMS_V1 */
const ntDrumPads=new Map([
 [42,{name:'Chimbal fechado',kind:'cymbal'}],
 [46,{name:'Chimbal aberto',kind:'cymbal'}],
 [49,{name:'Prato de ataque',kind:'cymbal'}],
 [51,{name:'Prato de condução',kind:'cymbal'}],
 [50,{name:'Tom agudo',kind:'tom',frequency:173}],
 [48,{name:'Tom médio',kind:'tom',frequency:138}],
 [45,{name:'Tom grave',kind:'tom',frequency:103}],
 [38,{name:'Caixa',kind:'snare'}],
 [39,{name:'Palmas',kind:'snare'}],
 [36,{name:'Bumbo',kind:'kick'}]
]);

function ntCreateAdditionalVoices(audio,master){
 let guitarWave=null;
 let noise=null;
 const hits=new Set();

 function guitar(frequency,velocity){
  const now=audio.currentTime;
  const touch=velocity/127;
  const peak=Math.max(0.00022,0.24*Math.pow(touch,1.13));
  if(!guitarWave){
   const harmonics=Float32Array.of(0,1,.64,.34,.23,.19,.124,.103,.071,.046,.028,.018);
   guitarWave=audio.createPeriodicWave(new Float32Array(harmonics.length),harmonics);
  }
  const string=audio.createOscillator();
  string.frequency.value=frequency;
  string.setPeriodicWave(guitarWave);
  const filter=audio.createBiquadFilter();
  filter.type='lowpass';
  filter.Q.value=.9;
  const body=Math.min(3400,Math.max(500,frequency*5.5));
  const attack=Math.max(body,Math.min(6800,frequency*(9+13*touch)));
  filter.frequency.setValueAtTime(attack,now);
  filter.frequency.exponentialRampToValueAtTime(body,now+.12);
  const gain=audio.createGain();
  gain.gain.setValueAtTime(.0001,now);
  gain.gain.exponentialRampToValueAtTime(peak,now+.004);
  gain.gain.exponentialRampToValueAtTime(peak*.46,now+.105);
  gain.gain.setTargetAtTime(.0001,now+.105,.53);
  string.connect(filter);
  filter.connect(gain);
  gain.connect(master);
  string.start(now);
  return {gain,oscillators:[string],release:.14};
 }

 function noiseSource(){
  if(!noise){
   noise=audio.createBuffer(1,audio.sampleRate,audio.sampleRate);
   const samples=noise.getChannelData(0);
   for(let i=0;i<samples.length;i++)samples[i]=Math.random()*2-1;
  }
  const source=audio.createBufferSource();
  source.buffer=noise;
  source.loop=true;
  return source;
 }

 function mute(hit){
  if(hit.muted)return;
  hit.muted=true;
  const now=audio.currentTime;
  hit.bus.gain.setTargetAtTime(0,now,.008);
  for(const source of hit.sources)source.stop(now+.045);
 }

 function drum(note,velocity){
  const pad=ntDrumPads.get(note);
  if(!pad)return null;
  if(note===42)for(const hit of hits)if(hit.note===46)mute(hit);
  const now=audio.currentTime;
  const bus=audio.createGain();
  bus.gain.value=Math.pow(velocity/127,.9);
  bus.connect(master);
  const hit={note,bus,sources:new Set()};
  hits.add(hit);

  function play(source,level,duration,delay=0,filter=null){
   const start=now+delay;
   const gain=audio.createGain();
   gain.gain.setValueAtTime(.0001,start);
   gain.gain.linearRampToValueAtTime(level,start+.002);
   gain.gain.exponentialRampToValueAtTime(.0001,start+duration);
   if(filter){source.connect(filter);filter.connect(gain)}
   else source.connect(gain);
   gain.connect(bus);
   hit.sources.add(source);
   source.onended=()=>{
    source.disconnect();
    filter?.disconnect();
    gain.disconnect();
    hit.sources.delete(source);
    if(!hit.sources.size){bus.disconnect();hits.delete(hit)}
   };
   source.start(start);
   source.stop(start+duration+.003);
  }
  function tone(type,from,to,sweep,level,duration){
   const source=audio.createOscillator();
   source.type=type;
   source.frequency.setValueAtTime(from,now);
   source.frequency.exponentialRampToValueAtTime(to,now+sweep);
   play(source,level,duration);
  }
  function filteredNoise(type,cutoff,level,duration,delay=0){
   const filter=audio.createBiquadFilter();
   filter.type=type;
   filter.frequency.value=cutoff;
   play(noiseSource(),level,duration,delay,filter);
  }

  if(note===36){
   tone('sine',145,48,.07,.66,.32);
   filteredNoise('highpass',2200,.12,.035);
  }else if(note===38){
   filteredNoise('bandpass',2100,.58,.23);
   tone('triangle',205,153,.055,.27,.13);
  }else if(note===39){
   filteredNoise('bandpass',1450,.3,.065);
   filteredNoise('bandpass',1550,.29,.07,.012);
   filteredNoise('bandpass',1900,.43,.23,.026);
  }else if(pad.kind==='tom'){
   tone('sine',pad.frequency*1.46,pad.frequency,.07,.51,.36);
   filteredNoise('lowpass',1250,.12,.066);
  }else if(note===42||note===46){
   filteredNoise('highpass',6700,.43,note===42?.075:.44);
  }else if(note===49){
   filteredNoise('highpass',4150,.38,1.25);
   filteredNoise('bandpass',2500,.2,.66);
  }else{
   filteredNoise('highpass',5500,.32,.78);
   tone('triangle',2600,2390,.095,.10,.33);
  }
  return {oneShot:true};
 }
 return {guitar,drum,stopPercussion:()=>{for(const hit of hits)mute(hit)}};
}
