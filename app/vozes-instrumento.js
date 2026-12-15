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

const ntWindVoices=new Map([
 ['flute',    {partials:[1,.13,.055,.018],                   attack:.055,release:.10,brightness:5, vibrato:9}],
 ['clarinet', {partials:[1,.035,.65,.035,.31,.02,.13,.01],   attack:.035,release:.08,brightness:10,vibrato:2}],
 ['alto-sax', {partials:[1,.82,.56,.32,.22,.16,.09,.05],     attack:.045,release:.12,brightness:9, vibrato:12}],
 ['trumpet',  {partials:[.78,1,.87,.71,.54,.39,.28,.18,.10],attack:.028,release:.09,brightness:14,vibrato:6}],
 ['trombone', {partials:[1,.71,.37,.21,.12,.06,.025],        attack:.065,release:.14,brightness:6, vibrato:4}]
]);

function ntCreateInstrumentVoices(audio,master){
 let bassWave=null,guitarWave=null;
 let noise=null;
 const hits=new Set();
 const windWaves=new Map();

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
 function makeBassVoice(frequency,velocity){
  const now=audio.currentTime;
  const touch=velocity/127;
  const peak=Math.max(0.0002,0.29*Math.pow(touch,1.16));
  const gain=audio.createGain();
  const filter=audio.createBiquadFilter();
  const string=audio.createOscillator();
  if(!bassWave){
   // Fundamental e parciais de uma corda dedilhada, lidos pelo captador.
   const harmonics=Float32Array.of(0,1,0.43,0.22,0.13,0.084,0.045,0.025,0.013);
   bassWave=audio.createPeriodicWave(new Float32Array(harmonics.length),harmonics);
  }
  string.setPeriodicWave(bassWave);
  string.frequency.value=frequency;
  filter.type='lowpass';
  filter.Q.value=0.68;
  const bodyCutoff=Math.min(2000,Math.max(130,frequency*3.2));
  const attackCutoff=Math.min(5800,Math.max(bodyCutoff,frequency*(5+8*touch)));
  filter.frequency.setValueAtTime(attackCutoff,now);
  filter.frequency.exponentialRampToValueAtTime(bodyCutoff,now+0.16);
  gain.gain.setValueAtTime(0.0001,now);
  gain.gain.exponentialRampToValueAtTime(peak,now+0.008);
  gain.gain.exponentialRampToValueAtTime(Math.max(0.00012,peak*0.57),now+0.14);
  gain.gain.setTargetAtTime(0.0001,now+0.14,0.61);
  string.connect(filter);
  filter.connect(gain);
  gain.connect(master);
  string.start(now);
  return {gain,filter,oscillators:[string],release:0.11};
 }
 function windVoice(tone,frequency,velocity){
  const now=audio.currentTime;
  const touch=velocity/127;
  let wave=windWaves.get(tone);
  if(!wave){
   const harmonics=Float32Array.of(0,...tone.partials);
   wave=audio.createPeriodicWave(new Float32Array(harmonics.length),harmonics);
   windWaves.set(tone,wave);
  }
  const pipe=audio.createOscillator();
  pipe.setPeriodicWave(wave);
  pipe.frequency.value=frequency;

  const vibrato=audio.createOscillator();
  const depth=audio.createGain();
  vibrato.frequency.value=5.2;
  depth.gain.setValueAtTime(0,now);
  depth.gain.setTargetAtTime(tone.vibrato,now+.16,.12);
  vibrato.connect(depth);
  depth.connect(pipe.detune);

  const filter=audio.createBiquadFilter();
  const cutoff=Math.min(audio.sampleRate*.45,frequency*(2+tone.brightness*touch));
  filter.type='lowpass';
  filter.Q.value=.7;
  filter.frequency.setValueAtTime(cutoff*.48,now);
  filter.frequency.exponentialRampToValueAtTime(cutoff,now+tone.attack);
  const gain=audio.createGain();
  gain.gain.setValueAtTime(.0001,now);
  gain.gain.linearRampToValueAtTime(.23*touch,now+tone.attack);
  pipe.connect(filter);
  filter.connect(gain);
  gain.connect(master);
  pipe.start(now);
  vibrato.start(now);
  return {gain,filter,oscillators:[pipe,vibrato],release:tone.release};
 }

 function play(preset,note,velocity,synthPatch){
  const freq=440*Math.pow(2,(note-69)/12);
  const wind=ntWindVoices.get(preset);
  if(wind)return windVoice(wind,freq,velocity);
  if(preset==='synth')return ntCreateSynthVoice(audio,master,freq,velocity,synthPatch);
  if(preset==='bass')return makeBassVoice(freq,velocity);
  if(preset==='guitar')return guitar(freq,velocity);
  if(preset==='drums')return drum(note,velocity);
  const now=audio.currentTime;
  const gain=audio.createGain(),filter=audio.createBiquadFilter();
  const cutoffs={piano:5200,grand:6800,rhodes:6200,wurlitzer:4800,electric:3800,organ:10500,strings:7200,pad:5200,lead:7600,pluck:6500};
  filter.type='lowpass';filter.frequency.value=cutoffs[preset]||6000;filter.Q.value=preset==='wurlitzer'?1.8:0.7;
  gain.gain.setValueAtTime(0.0001,now);
  const attack={piano:0.012,grand:0.008,rhodes:0.006,wurlitzer:0.004,electric:0.012,organ:0.018,strings:0.16,pad:0.34,lead:0.012,pluck:0.004}[preset]||0.012;
  const strength=velocity/100;
  const peak=(preset==='organ'?0.19:0.21)*strength;
  gain.gain.exponentialRampToValueAtTime(peak,now+attack);
  const decay={piano:0.16,grand:0.11,rhodes:0.09,wurlitzer:0.075,electric:0.13,pluck:0.045}[preset];
  if(decay)gain.gain.exponentialRampToValueAtTime((preset==='grand'?0.075:0.085)*strength,now+decay);
  filter.connect(gain);gain.connect(master);
  const oscillators=[];
  function osc(type,f,level,detune=0){
   const o=audio.createOscillator(),g=audio.createGain();o.type=type;o.frequency.value=f;o.detune.value=detune;g.gain.value=level;o.connect(g);g.connect(filter);o.start();oscillators.push(o);
  }
  if(preset==='grand'){
   // Modelo harmônico de piano acústico: ataque brilhante e decaimento por parciais.
   osc('sine',freq,0.72);osc('sine',freq*2.01,0.22);osc('sine',freq*3.98,0.075);osc('sine',freq*6.04,0.026);osc('triangle',freq*0.5,0.035);
  }else if(preset==='piano'){
   osc('triangle',freq,0.78);osc('sine',freq*2,0.16);osc('sine',freq*3,0.035);
  }else if(preset==='rhodes'){
   osc('sine',freq,0.7);osc('sine',freq*2.01,0.2);osc('sine',freq*3.9,0.075);osc('triangle',freq*0.5,0.035);
  }else if(preset==='wurlitzer'){
   osc('triangle',freq,0.62);osc('sine',freq*2.4,0.2);osc('square',freq*3.1,0.045);osc('sine',freq*0.5,0.08);
  }else if(preset==='electric'){
   osc('sine',freq,0.75);osc('triangle',freq*2,0.22);
  }else if(preset==='organ'){
   // Harmônicos aditivos inspirados nos drawbars de órgão.
   osc('sine',freq,0.62);osc('sine',freq*2,0.25);osc('sine',freq*3,0.16);osc('sine',freq*4,0.10);osc('sine',freq*5,0.07);osc('sine',freq*6,0.045);osc('sine',freq*8,0.025);
  }else if(preset==='strings'){
   osc('sawtooth',freq,0.42,-7);osc('sawtooth',freq,0.42,7);osc('triangle',freq*2,0.12);
  }else if(preset==='pad'){
   osc('sawtooth',freq,0.34,-11);osc('sawtooth',freq,0.34,11);osc('triangle',freq*0.5,0.18);osc('sine',freq*2,0.07);
  }else if(preset==='lead'){
   osc('sawtooth',freq,0.55,-4);osc('square',freq*2,0.16,4);
  }else{
   osc('triangle',freq,0.68);osc('sine',freq*2.5,0.20);osc('sine',freq*4,0.045);
  }
  const release={grand:0.34,piano:0.24,rhodes:0.22,wurlitzer:0.18,electric:0.2,organ:0.12,strings:0.48,pad:0.85,lead:0.16,pluck:0.13}[preset]||0.18;
  return {gain,filter,oscillators,release};
 }
 return {play,stopPercussion:()=>{for(const hit of hits)mute(hit)}};
}
