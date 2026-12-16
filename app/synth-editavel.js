/* NT_CIFRAS_EDITABLE_SYNTH_V1 */
const ntSynthWaves={sine:'Senoidal',triangle:'Triangular',sawtooth:'Dente de serra',square:'Quadrada'};
const ntSynthFilters={lowpass:'Passa-baixas',highpass:'Passa-altas',bandpass:'Passa-faixa'};
const ntSynthGroups=[
 {title:'Oscilador 1',fields:[
  ['wave1','Forma de onda',ntSynthWaves,'sawtooth'],
  ['octave1','Oitava',-2,2,1,0],
  ['detune1','Afinação (cents)',-50,50,1,-5],
  ['level1','Nível (%)',0,100,1,70]
 ]},
 {title:'Oscilador 2',fields:[
  ['wave2','Forma de onda',ntSynthWaves,'triangle'],
  ['octave2','Oitava',-2,2,1,0],
  ['detune2','Afinação (cents)',-50,50,1,5],
  ['level2','Nível (%)',0,100,1,35]
 ]},
 {title:'Filtro',fields:[
  ['filter','Tipo',ntSynthFilters,'lowpass'],
  ['cutoff','Corte (Hz)',80,16000,10,3800],
  ['resonance','Ressonância',0.1,10,0.1,0.7]
 ]},
 {title:'Envelope ADSR',fields:[
  ['attack','Ataque (ms)',5,2000,5,25],
  ['decay','Decaimento (ms)',5,2500,5,180],
  ['sustain','Sustain (%)',0,100,1,65],
  ['release','Soltura (ms)',20,3000,10,300]
 ]}
];
const ntSynthFields=ntSynthGroups.flatMap(group=>group.fields);

function ntSynthPatch(raw={}){
 return Object.fromEntries(ntSynthFields.map(([id,label,min,max,step,fallback])=>{
  const value=raw?.[id];
  if(typeof min==='object')return [id,Object.hasOwn(min,value)?value:max];
  return [id,Number.isFinite(value)?Math.max(min,Math.min(max,value)):fallback];
 }));
}

const ntSynthFactory=[
 {name:'Inicial',patch:ntSynthPatch()},
 {name:'Baixo redondo',patch:ntSynthPatch({wave1:'triangle',octave1:-1,wave2:'sine',octave2:-2,cutoff:740,attack:10,release:150})},
 {name:'Lead brilhante',patch:ntSynthPatch({wave2:'square',octave2:1,level2:22,cutoff:6200,resonance:2.6,attack:10,release:180})},
 {name:'Pad suave',patch:ntSynthPatch({wave1:'triangle',wave2:'sawtooth',detune1:-15,detune2:15,cutoff:1800,attack:720,decay:600,sustain:80,release:1100})}
];

function ntCreateSynthVoice(audio,destination,frequency,velocity,patch){
 const now=audio.currentTime;
 const filter=audio.createBiquadFilter(),envelope=audio.createGain();
 const layers=[1,2].map(()=>{
  const oscillator=audio.createOscillator(), level=audio.createGain();
  oscillator.connect(level).connect(filter);
  return {oscillator,level};
 });
 filter.connect(envelope).connect(destination);

 function apply(settings,initial=false){
  const time=audio.currentTime;
  const set=(param,value)=>{
   if(initial)param.setValueAtTime(value,time);
   else param.setTargetAtTime(value,time,0.015);
  };
  filter.type=settings.filter;
  set(filter.frequency,Math.min(settings.cutoff,audio.sampleRate*.47));
  set(filter.Q,settings.resonance);
  const mix=Math.max(100,settings.level1+settings.level2);
  for(const [index,{oscillator,level}] of layers.entries()){
   const layer=index+1;
   oscillator.type=settings['wave'+layer];
   set(oscillator.frequency,Math.min(frequency*2**settings['octave'+layer],audio.sampleRate*.45));
   set(oscillator.detune,settings['detune'+layer]);
   set(level.gain,settings['level'+layer]/mix);
  }
  patch=settings;
 }

 apply(patch,true);
 const attackEnd=now+patch.attack/1000, decayEnd=attackEnd+patch.decay/1000;
 const peak=.22*velocity/127, held=peak*patch.sustain/100;
 envelope.gain.setValueAtTime(0,now);
 envelope.gain.linearRampToValueAtTime(peak,attackEnd);
 envelope.gain.linearRampToValueAtTime(held,decayEnd);

 for(const {oscillator,level} of layers){
  oscillator.onended=()=>{oscillator.disconnect();level.disconnect()};
  oscillator.start(now);
 }
 layers.at(-1).oscillator.addEventListener('ended',()=>{filter.disconnect();envelope.disconnect()});
 return {
  release:patch.release/1000,
  updateSynth:apply,
  releaseSynth(){
   const time=audio.currentTime, gain=envelope.gain;
   if(gain.cancelAndHoldAtTime)gain.cancelAndHoldAtTime(time);
   else{
    const current=time<attackEnd?peak*(time-now)/(attackEnd-now)
     :time<decayEnd?peak+(held-peak)*(time-attackEnd)/(decayEnd-attackEnd):held;
    gain.cancelScheduledValues(time);
    gain.setValueAtTime(current,time);
   }
   const end=time+patch.release/1000;
   gain.linearRampToValueAtTime(0,end);
   for(const {oscillator} of layers)oscillator.stop(end+.015);
  }
 };
}

function ntCreateSynthEditor({panel,onPatch,preview,onPresets}){
 const fieldArea=panel.querySelector('#ntvi-synth-fields');
 const select=panel.querySelector('#ntvi-synth-presets');
 const name=panel.querySelector('#ntvi-synth-name');
 const message=panel.querySelector('#ntvi-synth-status');
 const remove=panel.querySelector('#ntvi-synth-delete');
 const form=panel.querySelector('form');
 const storageKey='cifras-synth-v1';
 const controls=new Map();
 const maxPresets=60;
 let state={presets:[],selected:'factory:0',draft:ntSynthFactory[0].patch};
 let songSelection=null;
 const current=()=>songSelection||state;
 const presetId=entry=>'saved:'+entry.name;
 const readName=value=>typeof value==='string'?value.trim().slice(0,48):'';
 const lookup=key=>key.startsWith('saved:')?state.presets.find(entry=>presetId(entry)===key)
  :/^factory:[0-3]$/.test(key)?ntSynthFactory[Number(key.slice(8))]:undefined;

 function readState(data){
  if(!Array.isArray(data?.presets))return;
  const presets=[];
  for(const value of data.presets.slice(0,maxPresets)){
   const label=readName(value?.name);
   if(label&&value.patch&&typeof value.patch==='object'&&!presets.some(entry=>entry.name===label)){
    presets.push({name:label,patch:ntSynthPatch(value.patch)});
   }
  }
  const picked=typeof data.selected==='string'?data.selected:'';
  const selected=presets.some(entry=>presetId(entry)===picked)||/^factory:[0-3]$/.test(picked)
   ?picked:'factory:0';
  state={presets,selected,draft:ntSynthPatch(data.draft)};
 }

 try{readState(JSON.parse(localStorage.getItem(storageKey)))}catch{}
 function persist(){
  try{localStorage.setItem(storageKey,JSON.stringify(state));return true}
  catch{message.textContent='O navegador não permitiu gravar os timbres.';return false}
 }

 for(const {title,fields} of ntSynthGroups){
  const group=document.createElement('fieldset');
  const legend=document.createElement('legend');
  legend.textContent=title;
  group.append(legend);
  for(const [id,text,min,max,step] of fields){
   const label=document.createElement('label');
   label.append(text);
   const numeric=typeof min==='number';
   const input=document.createElement(numeric?'input':'select');
   input.id='ntvi-synth-'+id;
   const value=numeric?document.createElement('output'):null;
   if(numeric){
    Object.assign(input,{type:'range',min,max,step});
    value.htmlFor=input.id;
   }else for(const [key,text] of Object.entries(min))input.add(new Option(text,key));
   label.htmlFor=input.id;
   label.append(input);
   if(value)label.append(value);
   group.append(label);
   controls.set(id,{input,value});
   input.addEventListener('input',()=>{
    const next=numeric?Number(input.value):input.value;
    current().draft={...current().draft,[id]:next};
    if(value)value.textContent=next;
    message.textContent='';
    onPatch(current().draft);
   });
   input.addEventListener('change',persist);
  }
  fieldArea.append(group);
 }

 function refresh(){
  select.replaceChildren(...ntSynthFactory.map(({name},index)=>new Option(name,'factory:'+index)));
  if(state.presets.length){
   const group=document.createElement('optgroup');
   group.label='Meus timbres';
   for(const entry of state.presets)group.append(new Option(entry.name,presetId(entry)));
   select.append(group);
  }
  const selection=current();
  select.value=selection.selected;
  const custom=lookup(selection.selected)&&selection.selected.startsWith('saved:');
  name.value=custom?lookup(selection.selected).name:'';
  remove.disabled=!custom;
  for(const [id,{input,value}] of controls){
   input.value=selection.draft[id];
   if(value)value.textContent=input.value;
  }
 }

 select.addEventListener('change',()=>{
  const selection=current();
  selection.selected=select.value;
  selection.draft=lookup(selection.selected).patch;
  message.textContent='';
  refresh();
  persist();
  onPatch(selection.draft);
 });
 form.addEventListener('submit',event=>{
  event.preventDefault();
  const label=readName(name.value);
  if(!label){message.textContent='Informe um nome para o timbre.';name.focus();return}
  const index=state.presets.findIndex(entry=>entry.name===label);
  if(index<0&&state.presets.length>=maxPresets){message.textContent='Limite de 60 timbres salvos.';return}
  if(index>=0&&current().selected!==presetId(state.presets[index])){
   message.textContent='Esse nome já existe. Escolha outro nome ou selecione o timbre para editá-lo.';
   return;
  }
  const entry={name:label,patch:current().draft};
  if(index<0)state.presets.push(entry);
  else state.presets[index]=entry;
  current().selected=presetId(entry);
  refresh();
  onPresets();
  if(persist())message.textContent='Timbre salvo.';
 });
 remove.addEventListener('click',()=>{
  const selected=current().selected;
  const entry=lookup(selected);
  if(!selected.startsWith('saved:')||!entry||!confirm('Excluir o timbre "'+entry.name+'"?'))return;
  state.presets=state.presets.filter(item=>item!==entry);
  if(state.selected===selected)state.selected='factory:0';
  current().selected='factory:0';
  refresh();
  onPresets();
  if(persist())message.textContent='Timbre excluído. O som atual fica disponível para salvar novamente.';
 });
 panel.querySelector('#ntvi-synth-preview').addEventListener('click',preview);
 refresh();
 return {
  patch:()=>current().draft,
  setPadPatch(value){
   const selection=current();
   selection.selected='';
   selection.draft=ntSynthPatch(value);
   refresh();
   onPatch(selection.draft);
  },
  patchFor:key=>lookup(key)?.patch,
  tones:()=>[
   ...ntSynthFactory.map(({name},index)=>({name:'Synth · '+name,id:'factory:'+index})),
   ...state.presets.map(({name})=>({name,id:'saved:'+name}))
  ],
  setSongPreset(key){
   const entry=key===null?null:lookup(key);
   songSelection=key===null?null:{selected:entry?key:'factory:0',draft:entry?.patch||ntSynthFactory[0].patch};
   message.textContent='';
   refresh();
  },
  backup:()=>state.presets.length?state:undefined,
  restore(data){
   if(!Array.isArray(data?.presets))return;
   readState(data);
   if(songSelection){
    const key=songSelection.selected;
    const entry=lookup(key);
    songSelection={selected:entry?key:'factory:0',draft:entry?.patch||ntSynthFactory[0].patch};
   }
   refresh();
   persist();
   onPresets();
   onPatch(current().draft);
  }
 };
}

