#!/usr/bin/env python3
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'saida/NanotechSoft-Cifras.html'
s=p.read_text(encoding='utf-8')
def replace_one(a,b):
 global s
 if s.count(a)!=1: raise RuntimeError('marcador ausente ou duplicado: '+a[:60])
 s=s.replace(a,b,1)
replace_one('function restore(){',"""const NT_DATA_URL='/Cifras/Dados_App_Cifras.json';
const NT_SYNC_KEY='nt_github_backup_last_applied_v1';
async function atualizarDrive(silent=false){
 if(location.protocol==='file:'){
  if(!silent)alert('Abra o Cifras pelo site para atualizar a biblioteca publicada.');
  return;
 }
 try{
  const response=await fetch(NT_DATA_URL+'?t='+Date.now(),{cache:'no-store'});
  if(!response.ok)throw new Error('HTTP '+response.status);
  const x=await response.json();
  if(x.app!=='NanotechSoft-Cifras'||x.version!==7||!x.db||x.db.version!==7||!Array.isArray(x.db.songs)||!Array.isArray(x.db.reps))throw new Error('Backup v7 inválido');

  // O JSON do GitHub é a fonte principal. Dados locais só completam campos
  // ausentes e músicas/repertórios que ainda não existem no JSON.
  let local=null;
  try{local=JSON.parse(localStorage.getItem(K)||'null')}catch(e){}
  const merged=JSON.parse(JSON.stringify(x.db));
  const localSongs=new Map((local&&Array.isArray(local.songs)?local.songs:[]).map(s=>[String(s.id),s]));
  const remoteIds=new Set(merged.songs.map(s=>String(s.id)));
  merged.songs=merged.songs.map(remote=>{
   const localSong=localSongs.get(String(remote.id));
   if(localSong)Object.keys(localSong).forEach(key=>{
    if(!Object.prototype.hasOwnProperty.call(remote,key)||remote[key]===null||remote[key]===undefined||remote[key]==='')remote[key]=localSong[key];
   });
   const localVideo=localSong&&songYoutubeLink(localSong);
   if(localVideo?.id&&localSong.title===remote.title)remote.youtubeUrl=localVideo.url;
   return remote;
  });
  if(local&&Array.isArray(local.songs))local.songs.forEach(s=>{if(!remoteIds.has(String(s.id)))merged.songs.push(s)});
  const localReps=new Map((local&&Array.isArray(local.reps)?local.reps:[]).map(r=>[String(r.id),r]));
  const remoteRepIds=new Set(merged.reps.map(r=>String(r.id)));
  merged.reps=merged.reps.map(remote=>{
   const localRep=localReps.get(String(remote.id));
   if(localRep)Object.keys(localRep).forEach(key=>{
    if(!Object.prototype.hasOwnProperty.call(remote,key)||remote[key]===null||remote[key]===undefined||remote[key]==='')remote[key]=localRep[key];
   });
   return remote;
  });
  if(local&&Array.isArray(local.reps))local.reps.forEach(r=>{if(!remoteRepIds.has(String(r.id)))merged.reps.push(r)});

  const previousSong=sid&&song(sid);
  const old=db;db=merged;
  try{save()}catch(e){db=old;throw e}
  const ids=new Set(db.songs.map(item=>String(item.id)));
  for(let i=localStorage.length-1;i>=0;i--){const k=localStorage.key(i);if(k&&k.startsWith('nanotech_note_'))localStorage.removeItem(k);}
  for(const [k,v] of Object.entries(x.notes||{}))if(k.startsWith('nanotech_note_')&&ids.has(k.slice(14)))localStorage.setItem(k,v);
  if(x.settings){
   if(x.date && (x.settings.synth || x.settings.songSynth) && localStorage.getItem('nt_timbres_publicados_v1')!==x.date){
    if(document.readyState==='loading')await new Promise(resolve=>document.addEventListener('DOMContentLoaded',resolve,{once:true}));
    const published=x.settings.synth;
    if(Array.isArray(published?.presets)){
     const local=JSON.parse(localStorage.getItem('cifras-synth-v1')||'null');
     const presets=local?.presets||[];
     const missing=published.presets.filter(item=>!presets.some(existing=>existing.name===item.name));
     if(missing.length)window.ntRestoreSynth({...(local||published),presets:[...presets,...missing]});
    }
    const songs=window.ntSongSynthBackup()||{};
    const missing=Object.entries(x.settings.songSynth||{}).filter(([id])=>ids.has(id)&&!Object.hasOwn(songs,id));
    if(missing.length)window.ntRestoreSongSynth(Object.fromEntries(missing));
    localStorage.setItem('nt_timbres_publicados_v1',x.date);
   }
   if(x.settings.font)localStorage.palco_fonte=x.settings.font;
   if(x.settings.theme)localStorage.palco_tema=x.settings.theme;
  }
  localStorage.setItem(NT_SYNC_KEY,JSON.stringify(db));
  selectedSongIds.clear();selectedRepIds.clear();
  if(window.ntRefreshViewAfterSync)window.ntRefreshViewAfterSync(previousSong);
  else reps();
  if(!silent)alert('Repertório sincronizado: dados do GitHub atualizados; itens locais ausentes no JSON foram preservados.');
 }catch(e){
  if(!silent)alert('Falha ao consultar o JSON do GitHub: '+e.message+'. Dados locais preservados.');
  else console.warn('Falha na atualização do GitHub',e);
 }
}
function restore(){""")
replace_one('reps();</script><script>','reps();atualizarDrive(true);</script><script>')
# Registro do service worker no escopo raiz, válido também na rota /saida/.
replace_one('</head>', '''<link rel="manifest" href="/Cifras/manifest.webmanifest">
<meta name="theme-color" content="#202020">
<script>
if ('serviceWorker' in navigator && location.protocol === 'https:') {
 window.addEventListener('load', () => navigator.serviceWorker.register('/Cifras/sw.js', {scope:'/Cifras/'}).catch(e => console.warn('Offline indisponível:', e)));
}
</script>
</head>''')
p.write_text(s,encoding='utf-8')
print('Botão Atualizar Drive incorporado ao HTML final.')
