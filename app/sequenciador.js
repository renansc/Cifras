/* NT_CIFRAS_SONG_SEQUENCER_V1 */
function ntCreateSongSequencer({panel,tones,onTone,playNote,onStart,highlight,noteName}){
 const $=key=>panel.querySelector('#ntvi-seq-'+key);
 const storageKey='cifras-sequencias-v1';
 const defaults={openingTone:'',sequenceTone:'',mode:'steps',bpm:110,division:2,direction:'up',steps:'',repeat:true};
 const tracks=new Map();
 const pressed=new Map();
 const fields=['openingTone','sequenceTone','mode','bpm','division','direction','steps','repeat'];
 let songId='',data={...defaults},run=null,index=0,nextAt=0,tickTimer=0,gateTimer=0,release=null,recording=false;

 function sanitize(raw){
  const patch={...defaults};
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
  for(const [key,label] of [['openingTone','Piano suave (padrão)'],['sequenceTone','Mesmo timbre do teclado']]){
   const select=$(key);
   select.replaceChildren(new Option(label,''),...options.map(item=>new Option(item.name,item.id)));
   if(data[key]&&!options.some(item=>item.id===data[key])){
    const missing=new Option('Timbre ausente · '+data[key].split(':').slice(1).join(':'),data[key]);
    missing.disabled=true;
    select.add(missing);
   }
   select.value=data[key];
  }
 }
 function refreshMode(){
  const arp=data.mode==='arp';
  $('step-options').hidden=arp;
  $('arp-options').hidden=!arp;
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
  const arp=run.mode==='arp';
  const notes=arp?[...pressed.keys()].sort((a,b)=>a-b):run.notes;
  if(!notes.length)return;
  if(arp&&run.direction==='down')notes.reverse();
  if(arp&&run.direction==='bounce')notes.push(...notes.slice(1,-1).reverse());
  if(!arp&&!run.repeat&&index===notes.length){stop();return;}
  const step=index++%notes.length;
  $('position').textContent=arp?noteName(notes[step]):'Passo '+(step+1)+' de '+notes.length;
  release?.();
  release=notes[step]===null?null:playNote(notes[step],run.sequenceTone);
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
   if(key==='openingTone')onTone(data.openingTone);
  });
 }
 $('play').addEventListener('click',()=>run?stop():start());
 $('record').addEventListener('click',()=>{
  const next=!recording;
  if(run)stop();
  setRecording(next);
  $('status').textContent=next?'Toque as notas na ordem desejada.':'';
 });
 $('rest').addEventListener('click',()=>appendStep('-'));

 return {
  setSong(id,title=''){
   stop();
   songId=id;
   data=tracks.get(id)||{...defaults};
   $('song').textContent=title;
   refresh();
   return data.openingTone;
  },
  key(note,source,down){
   if(!songId)return false;
   if(down&&recording)appendStep(noteName(note));
   if(run?.mode!=='arp')return false;
   if(down){
    const first=!pressed.size;
    if(!pressed.has(note))pressed.set(note,new Set());
    pressed.get(note).add(source);
    highlight(note,true);
    if(first){index=0;nextAt=performance.now();tick()}
   }else{
    const sources=pressed.get(note);
    sources?.delete(source);
    if(!sources?.size){pressed.delete(note);highlight(note,false)}
    if(!pressed.size){silence();$('position').textContent=''}
   }
   return true;
  },
  refreshTones,stop,backup,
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

