/* NT_CIFRAS_PRESET_PADS_V1 */
function ntCreateSongSequencer({panel,padBar,arpButton,tones,onTone,playNote,playArpNote,onStart,releaseKeys,highlight,noteName}){
 const $=key=>panel.querySelector('#ntvi-seq-'+key);
 const storageKey='cifras-sequencias-v1';
 const padCount=4;
 const readPads=raw=>Array.from({length:padCount},(_,index)=>{
  const pad=raw?.[index];
  return {tone:typeof pad?.tone==='string'?pad.tone.slice(0,60):'',arp:pad?.arp===true};
 });
 const defaults={pads:readPads(),openingTone:'',sequenceTone:'',mode:'steps',bpm:110,division:2,direction:'up',steps:'',repeat:true};
 const tracks=new Map();
 const pressed=new Map();
 const fields=['openingTone','sequenceTone','mode','bpm','division','direction','steps','repeat'];
 let songId='',data={...defaults},run=null,index=0,nextAt=0,tickTimer=0,gateTimer=0,release=null,recording=false;

 let activePad=-1,liveArp=false;
 const pads=Array.from({length:padCount},(_,index)=>{
  const label='Pad '+(index+1);
  const button=document.createElement('button');
  button.type='button';
  button.addEventListener('click',()=>selectPad(index));
  padBar.append(button);

  const row=document.createElement('div');
  row.className='ntvi-network-row';
  const toneLabel=document.createElement('label'),arpLabel=document.createElement('label');
  const select=document.createElement('select'),arp=document.createElement('input');
  select.setAttribute('aria-label',label);
  arp.type='checkbox';
  arp.setAttribute('aria-label','Arpejador do '+label);
  toneLabel.append(label,select);
  arpLabel.append(arp,'Arpejador');
  row.append(toneLabel,arpLabel);
  panel.querySelector('#ntvi-pad-settings').append(row);
  select.addEventListener('change',()=>{
   updatePad(index,{tone:select.value});
   if(activePad===index){
    if(select.value)selectPad(index);
    else clearPad();
   }
  });
  arp.addEventListener('change',()=>{
   updatePad(index,{arp:arp.checked});
   if(activePad===index)setLiveArp(arp.checked);
  });
  return {label,button,select,arp};
 });

 function sanitize(raw){
  const patch={...defaults,pads:readPads(raw?.pads)};
  for(const key of ['openingTone','sequenceTone','steps']){
   if(typeof raw?.[key]==='string')patch[key]=raw[key].slice(0,key==='steps'?280:60);
  }
  if(Number.isFinite(raw?.bpm))patch.bpm=Math.min(240,Math.max(35,raw.bpm));
  if([1,2,4].includes(raw?.division))patch.division=raw.division;
  if(['steps','arp'].includes(raw?.mode))patch.mode=raw.mode;
  if(['up','down','bounce'].includes(raw?.direction))patch.direction=raw.direction;
  if(typeof raw?.repeat==='boolean')patch.repeat=raw.repeat;
  return patch;
 }

 function read(raw){
  if(!raw||typeof raw!=='object'||Array.isArray(raw))return;
  for(const [id,settings] of Object.entries(raw))tracks.set(id,sanitize(settings));
 }
 try{read(JSON.parse(localStorage.getItem(storageKey)))}catch{}

 function backup(){return tracks.size?Object.fromEntries(tracks):undefined}
 function persist(){
  try{localStorage.setItem(storageKey,JSON.stringify(backup()||{}))}
  catch{$('status').textContent='O navegador não permitiu gravar a sequência.'}
 }
 function save(next){
  if(!songId)return;
  data=sanitize(next);
  tracks.set(songId,data);
  persist();
 }
 function refreshTones(){
  const options=tones();
  function fill(select,label,value){
   select.replaceChildren(new Option(label,''),...options.map(item=>new Option(item.name,item.id)));
   if(value&&!options.some(item=>item.id===value)){
    const missing=new Option('Timbre ausente · '+value.split(':').slice(1).join(':'),value);
    missing.disabled=true;
    select.add(missing);
   }
   select.value=value;
  }
  fill($('openingTone'),'Primeiro pad ou piano',data.openingTone);
  fill($('sequenceTone'),'Mesmo timbre do teclado',data.sequenceTone);
  pads.forEach(({label,button,select,arp},index)=>{
   const slot=data.pads[index];
   const tone=options.find(item=>item.id===slot.tone);
   fill(select,'Escolher timbre',slot.tone);
   arp.checked=slot.arp;
   arp.disabled=!tone;
   button.disabled=!tone;
   button.textContent=label+' · '+(tone?.name||(slot.tone?'Ausente':'Vazio'));
   button.title=button.textContent;
  });
  displaySelection();
 }
 function displaySelection(){
  pads.forEach(({button},index)=>button.setAttribute('aria-pressed',String(index===activePad&&!button.disabled)));
 }
 function updatePad(index,change){
  save({...data,pads:data.pads.map((pad,i)=>i===index?{...pad,...change}:pad)});
  refreshTones();
 }
 function arm(value){
  liveArp=value;
  arpButton.setAttribute('aria-pressed',String(value));
 }
 function setLiveArp(value){
  releaseKeys();
  arm(value);
 }
 function clearPad(){
  activePad=-1;
  setLiveArp(false);
  displaySelection();
 }
 function selectPad(index){
  const slot=data.pads[index];
  if(!slot?.tone||pads[index].button.disabled)return;
  onTone(slot.tone);
  activePad=index;
  arm(slot.arp);
  displaySelection();
 }
 arpButton.addEventListener('click',()=>{
  setLiveArp(!liveArp);
  if(activePad>=0)updatePad(activePad,{arp:liveArp});
 });
 function refreshMode(){
  $('step-options').hidden=data.mode==='arp';
 }
 function refresh(){
  refreshTones();
  for(const key of fields.filter(key=>!key.endsWith('Tone'))){
   const input=$(key);
   if(input.type==='checkbox')input.checked=data[key];
   else input.value=data[key];
  }
  refreshMode();
 }

 function setRecording(value){
  recording=value;
  $('record').setAttribute('aria-pressed',String(value));
  $('record').textContent=value?'Encerrar gravação':'Gravar pelas teclas';
 }
 function tokens(){return $('steps').value.trim().split(/[\s,;]+/).filter(Boolean)}
 function appendStep(step){
  const current=tokens();
  if(current.length>=32){
   setRecording(false);
   $('status').textContent='Limite de 32 passos.';
   return;
  }
  current.push(step);
  $('steps').value=current.join(' ');
  save({...data,steps:$('steps').value});
  $('status').textContent=current.length+' de 32 passos.';
 }
 function parseSteps(){
  const entries=tokens();
  if(!entries.length||entries.length>32)throw new Error('Insira de 1 a 32 passos.');
  const pitch={C:0,D:2,E:4,F:5,G:7,A:9,B:11,DO:0,RE:2,MI:4,FA:5,SOL:7,LA:9,SI:11};
  return entries.map(token=>{
   if(token==='-')return null;
   const normalized=token.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace('♯','#').replace('♭','b').toUpperCase();
   const parts=/^(SOL|DO|RE|MI|FA|LA|SI|[A-G])([#B]?)(-1|[0-9])$/.exec(normalized);
   if(!parts)throw new Error('Nota inválida: '+token+'. Use C4, D#4, Eb4 ou - para uma pausa.');
   const note=(Number(parts[3])+1)*12+pitch[parts[1]]+(parts[2]==='#'?1:parts[2]==='B'?-1:0);
   if(note<0||note>127)throw new Error('Nota fora do intervalo MIDI: '+token+'.');
   return note;
  });
 }

 function silence(){
  clearTimeout(tickTimer);
  clearTimeout(gateTimer);
  release?.(true);
  release=null;
 }
 function stop(){
  if(!run&&!recording)return;
  silence();
  run=null;
  for(const note of pressed.keys())highlight(note,false);
  pressed.clear();
  setRecording(false);
  $('play').textContent='Tocar';
  $('position').textContent='';
  $('status').textContent='';
 }
 function tick(){
  if(!run)return;
  const arp=run.mode!=='steps';
  const notes=arp?[...pressed.keys()].sort((a,b)=>a-b):run.notes;
  if(!notes.length)return;
  if(arp&&run.direction==='down')notes.reverse();
  if(arp&&run.direction==='bounce')notes.push(...notes.slice(1,-1).reverse());
  if(!arp&&!run.repeat&&index===notes.length){stop();return;}
  const step=index++%notes.length;
  $('position').textContent=arp?noteName(notes[step]):'Passo '+(step+1)+' de '+notes.length;
  release?.();
  const note=notes[step];
  if(run.mode==='live')release=playArpNote(note,[...pressed.get(note).values()]);
  else release=note===null?null:playNote(note,run.sequenceTone);
  clearTimeout(gateTimer);
  gateTimer=setTimeout(()=>{release?.();release=null},run.period*.72);
  nextAt=Math.max(nextAt+run.period,performance.now()+20);
  tickTimer=setTimeout(tick,Math.max(0,nextAt-performance.now()));
 }

 function start(){
  let notes=[];
  try{if(data.mode==='steps')notes=parseSteps()}
  catch(error){$('status').textContent=error.message;return}
  if(data.mode==='steps'&&notes.every(note=>note===null)){
   $('status').textContent='Adicione pelo menos uma nota.';
   return;
  }
  arm(false);
  onStart(data.sequenceTone,notes.filter(note=>note!==null));
  setRecording(false);
  run={...data,notes,period:60000/data.bpm/data.division};
  index=0;
  nextAt=performance.now();
  $('play').textContent='Parar';
  $('status').textContent=run.mode==='arp'?'Segure uma ou mais teclas.':'';
  if(run.mode==='steps')tick();
 }

 for(const key of fields){
  const input=$(key);
  input.addEventListener('change',()=>{
   stop();
   const value=input.type==='checkbox'?input.checked:
    ['bpm','division'].includes(key)?Number(input.value):input.value;
   save({...data,[key]:value});
   if(key==='mode')refreshMode();
   if(key==='bpm')input.value=data.bpm;
   if(key==='openingTone')onTone(openingPreset());
  });
 }
 $('play').addEventListener('click',()=>run&&run.mode!=='live'?stop():start());
 $('record').addEventListener('click',()=>{
  const next=!recording;
  if(run)stop();
  if(next){releaseKeys();arm(false)}
  setRecording(next);
  $('status').textContent=next?'Toque as notas na ordem desejada.':'';
 });
 $('rest').addEventListener('click',()=>appendStep('-'));

 function openingPreset(){
  const index=data.pads.findIndex((slot,i)=>!pads[i].button.disabled&&(!data.openingTone||slot.tone===data.openingTone));
  activePad=index;
  arm(index>=0&&data.pads[index].arp);
  displaySelection();
  return data.openingTone||data.pads[index]?.tone||'';
 }
 function releaseInput(note,source){
  const sources=pressed.get(note);
  if(!sources?.delete(source))return;
  if(!sources.size){pressed.delete(note);highlight(note,false)}
  if(!pressed.size){silence();$('position').textContent=''}
 }
 return {
  setSong(id,title=''){
   stop();
   songId=id;
   data=tracks.get(id)||{...defaults};
   padBar.hidden=!id;
   $('song').textContent=title;
   refresh();
   return openingPreset();
  },
  key(note,source,down,velocity,sound){
   if(down&&recording)appendStep(noteName(note));
   if(down&&liveArp&&!run){
    run={...data,mode:'live',period:60000/data.bpm/data.division};
   }
   if(run?.mode!=='live'&&run?.mode!=='arp')return false;
   if(down){
    const first=!pressed.size;
    if(!pressed.has(note))pressed.set(note,new Map());
    pressed.get(note).set(source,{source,velocity,sound});
    highlight(note,true);
    if(first){index=0;nextAt=performance.now();tick()}
   }else releaseInput(note,source);
   return true;
  },
  releaseSource(source){for(const note of pressed.keys())releaseInput(note,source)},
  refreshTones,clearPad,stop,backup,
  stopRecording(){if(recording)setRecording(false)},
  restore(raw){
   if(!raw||typeof raw!=='object'||Array.isArray(raw))return;
   read(raw);
   persist();
   const selected=this.setSong(songId,$('song').textContent);
   if(songId)onTone(selected);
  }
 };
}

