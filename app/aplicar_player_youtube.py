from pathlib import Path

target = Path("saida/NanotechSoft-Cifras.html")
html = target.read_text(encoding="utf-8")

CSS = r'''/* NT_PLAYER_COMPACT_V3 */
#float{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto;position:fixed;left:4px;right:4px;bottom:4px;width:auto;max-width:none;align-items:center;gap:7px;padding:5px 7px;background:#111;border:1px solid #405447;border-radius:8px;z-index:40;box-shadow:0 4px 18px #0008}
#nt-player{grid-column:1;grid-row:1;flex:none;width:100%;min-width:0;max-width:100%;overflow:hidden;display:flex;align-items:center;gap:5px;margin:0;padding:0;background:transparent;color:#f3f6f3;border:0;font:12px Arial,sans-serif;position:relative;z-index:1;pointer-events:none}
#nt-player button,#nt-player select,#nt-player input{pointer-events:auto}
#nt-stage-controls{grid-column:1;grid-row:2;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:4px;min-width:0;width:100%;position:relative;z-index:2}
#nt-stage-controls>button{position:relative;z-index:2;flex:1 1 auto;min-width:0;pointer-events:auto}
#nt-stage-controls button{font-size:11px;padding:6px 7px;white-space:nowrap}
#nt-player .ntp-toolbar{display:flex;align-items:center;gap:5px;flex-wrap:nowrap;min-width:0;width:100%;max-width:100%;overflow-x:auto;overflow-y:hidden;overscroll-behavior-x:contain}
#nt-player .ntp-brand{font-weight:bold;color:#c4ef9a;white-space:nowrap;background:#263b2a;border:1px solid #667968;border-radius:5px;padding:6px 8px;cursor:pointer}
#nt-player #ntp-status{font-size:11px;color:#cbd6cb;flex:1 1 90px;min-width:50px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#nt-player button{background:#303d32;border:1px solid #667968;color:#fff;border-radius:5px;padding:6px 8px;font-size:10px;cursor:pointer;white-space:nowrap}
#nt-player button.active{background:#b8ff56;color:#101a11;border-color:#b8ff56}
#nt-player label{display:flex;align-items:center;gap:4px;color:#d6e4d8;font-size:10px;white-space:nowrap}
#nt-player select{background:#101a13;color:#fff;border:1px solid #667968;border-radius:5px;padding:5px;font-size:10px}
#nt-player input[type=range]{accent-color:#b8ff56;width:62px;max-width:8vw}
#ntp-frame-wrap{display:none;position:fixed;left:50%;bottom:58px;transform:translateX(-50%);width:min(720px,calc(100vw - 24px));aspect-ratio:16/9;background:#050805;border-radius:7px;overflow:hidden;z-index:39;box-shadow:0 5px 28px #000b;pointer-events:auto}
#nt-player.ntp-expanded #ntp-frame-wrap{display:block;pointer-events:auto}
#ntp-frame{position:absolute;inset:0;width:100%;height:100%;pointer-events:auto}
#ntp-frame-wrap iframe{position:absolute;inset:0;width:100%;height:100%;border:0;pointer-events:auto}
#nt-player .ntp-extra{display:none;position:fixed;left:50%;bottom:calc(58px + min(40vw,405px));transform:translateX(-50%);align-items:center;gap:5px;flex-wrap:wrap;background:#17221a;padding:6px;border-radius:6px;z-index:39}
#nt-player.ntp-expanded .ntp-extra{display:flex}
#nt-player .ntp-progress{display:flex;align-items:center;gap:6px;font-variant-numeric:tabular-nums;color:#c7d8ca;flex:1 1 150px}
#nt-player .ntp-progress input{flex:1;min-width:70px}
@media(max-width:900px){#float{grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto}#nt-player{grid-column:1;grid-row:1;width:100%;max-width:100%;min-width:0;overflow-x:auto}#nt-stage-controls{grid-column:1;grid-row:2;justify-content:center}#nt-player .ntp-toolbar{flex-wrap:wrap}#nt-player #ntp-status{flex-basis:100%;order:99}}
@media print{#float,#ntp-frame-wrap{display:none!important}}
'''
PLAYER = """<section id=\"nt-player\" aria-label=\"Player da música\">\n <div class=\"ntp-toolbar\">\n  <button type=\"button\" class=\"ntp-brand\" id=\"ntp-source\" title=\"Alternar entre YouTube e arquivo local\">♫ YOUTUBE ▾</button>\n  <button type=\"button\" id=\"ntp-visualizar\">▶ VISUALIZAR VÍDEO</button>
  <button type=\"button\" id=\"ntp-search\" hidden>⌕ BUSCAR VÍDEO</button>\n  <button type=\"button\" id=\"ntp-play\">▶/Ⅱ</button>\n  <button type=\"button\" id=\"ntp-back\">↶ 5s</button>\n  <button type=\"button\" id=\"ntp-forward\">5s ↷</button>\n  <label>VELOCIDADE <select id=\"ntp-speed\"><option value=\"0.5\">0,50x</option><option value=\"0.75\">0,75x</option><option value=\"1\" selected>1,00x</option><option value=\"1.25\">1,25x</option><option value=\"1.5\">1,50x</option><option value=\"2\">2,00x</option></select></label>\n  <label>VOL. <input id=\"ntp-volume\" type=\"range\" min=\"0\" max=\"100\" value=\"80\"></label>\n  <span id=\"ntp-status\">Selecione uma música com vídeo cadastrado</span>\n </div>\n <input id=\"ntp-local-file\" type=\"file\" accept=\"audio/*,.mp3,.wav,.m4a,.aac,.ogg,.flac\" hidden>\n <audio id=\"ntp-local-audio\" preload=\"metadata\"></audio>\n <div id=\"ntp-frame-wrap\"><div id=\"ntp-frame\"></div></div>\n <div class=\"ntp-extra\">\n  <strong>LOOP A–B</strong><button type=\"button\" id=\"ntp-mark-a\">MARCAR A</button><span id=\"ntp-a\">A: --:--</span>\n  <button type=\"button\" id=\"ntp-mark-b\">MARCAR B</button><span id=\"ntp-b\">B: --:--</span>\n  <button type=\"button\" id=\"ntp-loop-toggle\" aria-pressed=\"false\">⟲ LOOP DESLIGADO</button><button type=\"button\" id=\"ntp-loop-clear\">LIMPAR</button>\n  <div class=\"ntp-progress\"><span id=\"ntp-current\">00:00</span><input id=\"ntp-seek\" type=\"range\" min=\"0\" max=\"1000\" value=\"0\"><span id=\"ntp-duration\">00:00</span></div>\n </div>\n</section><div id=\"nt-stage-controls\">"""
EDITOR = """/* Editor de cifra no palco: modifica os dados originais, sem sair da apresentação. */\n(function(){\n let panel=null, editingId=null;\n function close(){if(panel){panel.remove();panel=null;}editingId=null;}\n window.ntEditOnStage=function(){\n   if(panel)return;\n   const s=typeof song===\"function\"&&sid?song(sid):null;\n   if(!s)return alert(\"Abra uma cifra antes de editar.\");\n   editingId=s.id;\n   panel=document.createElement(\"section\");\n   panel.id=\"nt-stage-editor\";\n   panel.style.cssText=\"position:fixed;inset:52px 12px 85px;z-index:1000;background:#202020;color:white;border:2px solid #6c9cbd;border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px;box-shadow:0 0 0 100vmax #0009;\";\n   const heading=document.createElement(\"strong\");\n   heading.textContent=\"✎ Editar cifra e letra — \"+(s.title||\"\");\n   const hint=document.createElement(\"small\");\n   hint.textContent=\"Editando a cifra original (tom \"+(s.key||\"não informado\")+\"). Alterações de tom feitas na apresentação não são gravadas automaticamente.\";\n   const metadata=document.createElement(\"div\");\n   metadata.style.cssText=\"display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px\";\n   function field(label,value){\n     const wrap=document.createElement(\"label\");\n     wrap.style.cssText=\"display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:bold\";\n     const input=document.createElement(\"input\");\n     input.type=\"text\";input.value=value||\"\";\n     input.style.cssText=\"width:100%;padding:9px;background:#fff;color:#111;border:1px solid #999;border-radius:7px\";\n     wrap.append(document.createTextNode(label),input);\n     metadata.appendChild(wrap);\n     return input;\n   }\n   const nameInput=field(\"NOME DA MÚSICA\",s.title);\n   const artistInput=field(\"ARTISTA\",s.artist);\n   const keyInput=field(\"TOM ORIGINAL\",s.key);\n   const observationInput=field(\"OBSERVAÇÃO / DESCRIÇÃO\",s.observation);\n   const youtubeInput=field(\"LINK DO YOUTUBE\",s.youtubeUrl);\n   const area=document.createElement(\"textarea\");\n   area.id=\"nt-stage-editor-text\";\n   area.style.cssText=\"flex:1;min-height:100px;width:100%;resize:none;background:#fff;color:#111;font:16px/1.5 monospace;padding:12px;border-radius:7px;white-space:pre;tab-size:4;\";\n   area.value=typeof textof===\"function\"?textof(s):(s.text||\"\");\n   const marking=document.createElement(\"div\");\n   marking.style.cssText=\"display:flex;gap:6px;flex-wrap:wrap;align-items:center\";\n   function markLines(symbol){\n     const start=area.selectionStart,end=area.selectionEnd,old=area.value;\n     const from=old.lastIndexOf(\"\n\",Math.max(0,start-1))+1;\n     const next=old.indexOf(\"\n\",end>start?end-1:start);\n     const to=next<0?old.length:next;\n     const selected=old.slice(from,to),lines=selected.split(\"\n\");\n     const result=lines.map(line=>{\n       if(!line.trim())return line;\n       const clean=line.replace(/^(\\s*)[@=]\\s?/, \"$1\");\n       return symbol?clean.replace(/^(\\s*)/, \"$1\"+symbol+\" \"):clean;\n     }).join(\"\n\");\n     area.value=old.slice(0,from)+result+old.slice(to);\n     area.focus();area.setSelectionRange(from,from+result.length);\n   }\n   for(const [label,symbol] of [[\"♪ ACORDE\",\"@\"],[\"T LETRA\",\"=\"],[\"LIMPAR MARCAÇÃO\",\"\"]]){\n     const btn=document.createElement(\"button\");btn.type=\"button\";btn.textContent=label;\n     btn.onclick=()=>markLines(symbol);marking.appendChild(btn);\n   }\n   const help=document.createElement(\"small\");\n   help.textContent=\"Selecione uma ou mais linhas e clique em ACORDE ou LETRA. @ = acorde, = = letra; as marcas não aparecem no palco. Linhas antigas continuam automáticas.\";\n   const actions=document.createElement(\"div\");\n   actions.style.cssText=\"display:flex;gap:8px;flex-wrap:wrap\";\n   const saveButton=document.createElement(\"button\");\n   saveButton.textContent=\"✓ SALVAR E VOLTAR À CIFRA\";\n   saveButton.style.background=\"#226e45\";\n   const cancelButton=document.createElement(\"button\");\n   cancelButton.textContent=\"CANCELAR\";\n   const initial=JSON.stringify([area.value,nameInput.value,artistInput.value,keyInput.value,observationInput.value,youtubeInput.value]);\n   cancelButton.onclick=()=>{if(JSON.stringify([area.value,nameInput.value,artistInput.value,keyInput.value,observationInput.value,youtubeInput.value])!==initial&&!confirm(\"Descartar alterações?\"))return;close();};\n   saveButton.onclick=()=>{\n     const current=typeof song===\"function\"?song(editingId):null;\n     if(!current)return alert(\"Cifra não encontrada.\");\n     const newTitle=nameInput.value.trim();\n     if(!newTitle)return alert(\"Informe o nome da música.\");\n     const previous={title:current.title,artist:current.artist,key:current.key,observation:current.observation,youtubeUrl:current.youtubeUrl,text:current.text,html:current.html,pending:current.pending};\n     current.title=newTitle;\n     current.artist=artistInput.value.trim();\n     current.key=keyInput.value.trim();\n     current.observation=observationInput.value.trim();\n     const youtubeValue=youtubeInput.value.trim();\n     if(youtubeValue&&!/^https?:\\/\\/(?:www\\.|music\\.)?(?:youtube\\.com|youtu\\.be)\\//i.test(youtubeValue))return alert(\"Informe um link válido do YouTube.\");\n     current.youtubeUrl=youtubeValue;\n     if(area.value!==(typeof textof===\"function\"?textof({text:previous.text,html:previous.html}):(previous.text||\"\"))){\n       current.text=area.value;\n       current.html=\"\";\n       current.pending=!area.value.trim();\n     }\n     try{save();}catch(e){\n       Object.assign(current,previous);\n       return;\n     }\n     close();\n     if(typeof stage===\"function\")stage(current.id,rep);\n   };\n   actions.append(saveButton,cancelButton);\n   panel.append(heading,hint,metadata,marking,help,area,actions);\n   document.body.appendChild(panel);\n   area.focus();\n };\n})();\n\n"""
PLAYER_SCRIPT = r'''/* NANOTECH_YOUTUBE_STUDY_PLAYER_V3 */
(function(){
 const $=id=>document.getElementById(id);
 if(!$('nt-player'))return;
 let player=null,playerReady=false,apiReady=!!(window.YT&&window.YT.Player),apiLoading=false;
 let currentVideo='',pendingVideo='',currentSearchUrl='',loopA=null,loopB=null,loopOn=false,poll=null,seeking=false,wantPlay=false,sourceMode='youtube',localObjectUrl='';
 const localAudio=$('ntp-local-audio'),localInput=$('ntp-local-file');
 function parseVideoId(raw){
  try{
   const u=new URL(String(raw||'').trim()),host=u.hostname.toLowerCase();
   if(host==='youtu.be')return u.pathname.split('/').filter(Boolean)[0]||'';
   if(host==='youtube.com'||host.endsWith('.youtube.com')||host==='youtube-nocookie.com'){
    const v=u.searchParams.get('v');if(v)return v;
    const m=u.pathname.match(/\/(?:embed|shorts|live)\/([^/?]+)/);if(m)return m[1];
   }
  }catch(e){}
  return '';
 }
 function status(t){const e=$('ntp-status');if(e)e.textContent=t}
 function time(v){v=Math.max(0,Math.floor(Number(v)||0));return String(Math.floor(v/60)).padStart(2,'0')+':'+String(v%60).padStart(2,'0')}
 function getTime(){try{return sourceMode==='local'?(localAudio.currentTime||0):(player&&player.getCurrentTime?player.getCurrentTime():0)}catch(e){return 0}}
 function duration(){try{return sourceMode==='local'?(Number.isFinite(localAudio.duration)?localAudio.duration:0):(player&&player.getDuration?player.getDuration():0)}catch(e){return 0}}
 function seekTo(seconds){if(sourceMode==='local'){if(duration())localAudio.currentTime=Math.max(0,Math.min(duration(),seconds));}else if(playerReady)player.seekTo(Math.max(0,seconds),true)}
 function playCurrent(){if(sourceMode==='local'){const p=localAudio.play();if(p&&p.catch)p.catch(()=>status('Não foi possível reproduzir este arquivo. Verifique o formato.'));}else if(playerReady)player.playVideo()}
 function pauseCurrent(){if(sourceMode==='local')localAudio.pause();else if(playerReady)player.pauseVideo()}
 function releaseLocal(){localAudio.pause();localAudio.removeAttribute('src');localAudio.load();if(localObjectUrl){URL.revokeObjectURL(localObjectUrl);localObjectUrl='';}}
 function setSource(mode){sourceMode=mode;$('ntp-source').textContent=mode==='local'?'♫ ARQUIVO LOCAL ▾':'♫ YOUTUBE ▾';$('ntp-visualizar').hidden=mode==='local';if(mode==='local'){if(playerReady)try{player.pauseVideo()}catch(e){}status(localAudio.src?'Arquivo local carregado':'Escolha um arquivo de áudio neste dispositivo');}else{localAudio.pause();status(currentVideo?'YouTube selecionado — clique em reproduzir':'Esta música não tem vídeo cadastrado');}}
 function paintLoop(){
  $('ntp-a').textContent='A: '+(loopA===null?'--:--':time(loopA));
  $('ntp-b').textContent='B: '+(loopB===null?'--:--':time(loopB));
  const b=$('ntp-loop-toggle');b.textContent=loopOn?'⟲ LOOP ATIVADO':'⟲ LOOP DESLIGADO';b.classList.toggle('active',loopOn);b.setAttribute('aria-pressed',String(loopOn));
 }
 function update(){
  const d=duration(),t=getTime(),seek=$('ntp-seek');
  if(!seeking&&seek&&d>0)seek.value=Math.round(t/d*1000);
  $('ntp-current').textContent=time(t);$('ntp-duration').textContent=time(d);
  if(loopOn&&loopA!==null&&loopB!==null&&loopB>loopA&&t>=loopB-.12){seekTo(loopA);playCurrent()}
 }
 function playerError(code){
  const messages={
   2:'Link ou ID de vídeo inválido (erro 2). Confira o endereço do YouTube.',
   5:'O YouTube não conseguiu reproduzir este vídeo no player HTML5 (erro 5). Pode ser uma limitação do vídeo ou uma falha de reprodução do navegador.',
   100:'Vídeo não encontrado, removido ou definido como privado (erro 100).',
   101:'O proprietário do vídeo não permite reprodução em players incorporados (erro 101). Abra diretamente no YouTube.',
   150:'O proprietário do vídeo não permite reprodução em players incorporados (erro 150). Abra diretamente no YouTube.',
   153:'O YouTube não recebeu o identificador de origem (Referer) necessário (erro 153). Verifique as políticas de privacidade/extensões do navegador e acesse a página por HTTPS.'
  };
  status(messages[code]||('Falha do player do YouTube (erro '+code+').'));
 }
 function ensurePlayer(){
  if(player||!apiReady||!currentVideo)return;
  const initialVideo=currentVideo;
  status('Inicializando player do YouTube…');
  player=new YT.Player('ntp-frame',{videoId:initialVideo,playerVars:{enablejsapi:1,playsinline:1,rel:0,origin:location.origin},events:{
   onReady:function(){
    playerReady=true;
    try{player.setVolume(Number($('ntp-volume').value||80));player.setPlaybackRate(Number($('ntp-speed').value||1))}catch(e){}
    if(poll)clearInterval(poll);poll=setInterval(update,250);
    if(currentVideo&&currentVideo!==initialVideo)player.cueVideoById(currentVideo);
    status('Vídeo pronto');
    if(wantPlay){wantPlay=false;player.playVideo()}
   },
   onStateChange:function(e){
    if(e.data===YT.PlayerState.PLAYING)status('Reproduzindo');
    else if(e.data===YT.PlayerState.PAUSED)status('Pausado');
    else if(e.data===YT.PlayerState.ENDED)status('Vídeo finalizado');
    else if(e.data===YT.PlayerState.BUFFERING)status('Carregando vídeo…');
   },
   onError:function(e){playerError(e.data)}
  }});
 }
 function selectVideo(id){
  if(!id){currentVideo='';pendingVideo='';if(playerReady)player.stopVideo();status('Esta música não tem vídeo cadastrado');return}
  id=parseVideoId(id)||String(id||'').trim();
  if(!id){currentVideo='';if(playerReady)try{player.stopVideo()}catch(e){}status('Link de vídeo inválido ou ausente nesta música');return}
  if(id===currentVideo)return;
  currentVideo=id;pendingVideo=id;loopA=loopB=null;loopOn=false;paintLoop();
  status('Vídeo cadastrado — clique em reproduzir');
  if(playerReady){
   try{
    const state=player.getPlayerState();
    if(state===YT.PlayerState.PLAYING||state===YT.PlayerState.BUFFERING)player.loadVideoById(id);
    else player.cueVideoById(id);
   }catch(e){status('Não foi possível carregar este vídeo.')}
  }else if($('nt-player').classList.contains('ntp-expanded')){loadApi()}
 }
 function loadApi(){
  if(window.YT&&window.YT.Player){apiReady=true;ensurePlayer();return}
  if(apiLoading)return;
  apiLoading=true;
  const previous=window.onYouTubeIframeAPIReady;
  window.onYouTubeIframeAPIReady=function(){
   if(typeof previous==='function')try{previous()}catch(e){}
   apiReady=true;apiLoading=false;ensurePlayer();
  };
  if(!document.querySelector('script[data-nt-youtube-api]')){
   const tag=document.createElement('script');tag.src='https://www.youtube.com/iframe_api';tag.async=true;tag.dataset.ntYoutubeApi='1';
   tag.onerror=function(){apiLoading=false;status('Não foi possível carregar a API do YouTube. Verifique a conexão ou bloqueadores.')};
   document.head.appendChild(tag);
  }
 }
 const oldStage=window.stage;
 if(typeof oldStage==='function')window.stage=function(id,rid){
  oldStage(id,rid);
  if(sourceMode==='local'){releaseLocal();setSource('youtube');}
  const current=typeof song==='function'?song(id):null;
  const videoUrl=current?(current.youtubeUrl||current.youtube||current.videoUrl||''):'';
  currentSearchUrl=/youtube\.com\/results\?/.test(videoUrl)?videoUrl:'';
  $('ntp-search').hidden=!currentSearchUrl;
  selectVideo(parseVideoId(videoUrl));
  if(currentSearchUrl)status('Pesquisa do YouTube pronta — abra para escolher o vídeo correto');
  const bar=$('float');if(bar)bar.style.display='grid';
 };
 const oldEdit=window.editsong;
 if(typeof oldEdit==='function')window.editsong=function(id){oldEdit(id);const s=id&&typeof song==='function'?song(id):null;if($('syoutube'))$('syoutube').value=s?(s.youtubeUrl||''):''};
 const oldSave=window.savesong;
 if(typeof oldSave==='function')window.savesong=function(){
  const id=$('sid').value,url=$('syoutube')?$('syoutube').value.trim():'';
  const isSearch=/^https?:\/\/(?:www\.)?youtube\.com\/results\?/.test(url);
  if(url&&!parseVideoId(url)&&!isSearch){alert('Informe um link de vídeo ou pesquisa do YouTube.');return}
  oldSave();
  const updated=id&&typeof song==='function'?song(id):(window.db&&db.songs?db.songs[db.songs.length-1]:null);
  if(updated){updated.youtubeUrl=url;save();if(typeof sid!=='undefined'&&sid===updated.id)selectVideo(parseVideoId(url))}
 };
 const oldBack=window.back;
 if(typeof oldBack==='function')window.back=function(){if(playerReady&&player.pauseVideo)try{player.pauseVideo()}catch(e){}oldBack()};
 paintLoop();
 $('ntp-search').onclick=function(){if(currentSearchUrl)window.open(currentSearchUrl,'_blank','noopener,noreferrer')};
 $('ntp-source').onclick=function(){if(sourceMode==='youtube'){setSource('local');localInput.click();}else{setSource('youtube');}};
 localInput.onchange=function(){const file=this.files&&this.files[0];if(!file)return;releaseLocal();localObjectUrl=URL.createObjectURL(file);localAudio.src=localObjectUrl;localAudio.volume=Number($('ntp-volume').value||80)/100;localAudio.playbackRate=Number($('ntp-speed').value||1);localAudio.load();status('Arquivo carregado: '+file.name);loopA=loopB=null;loopOn=false;paintLoop();};
 localAudio.addEventListener('loadedmetadata',function(){update();status('Pronto: '+(localInput.files[0]?.name||'áudio local'));});
 localAudio.addEventListener('timeupdate',update);
 localAudio.addEventListener('play',function(){status('Reproduzindo arquivo local');});
 localAudio.addEventListener('pause',function(){if(!localAudio.ended)status('Arquivo local pausado');});
 localAudio.addEventListener('ended',function(){status('Arquivo local finalizado');});
 localAudio.addEventListener('error',function(){status('Não foi possível abrir este formato de áudio.');});
 $('ntp-visualizar').onclick=function(){
  const expanded=$('nt-player').classList.toggle('ntp-expanded');
  this.textContent=expanded?'▼ OCULTAR VÍDEO':'▶ VISUALIZAR VÍDEO';
  if(expanded&&currentVideo)loadApi();
 };
 $('ntp-play').onclick=function(){
  if(sourceMode==='local'){if(!localAudio.src){status('Selecione primeiro um arquivo de áudio');localInput.click();return}if(localAudio.paused)playCurrent();else pauseCurrent();return;}
  if(!currentVideo){status('Esta música não possui um link de vídeo válido');return}
  if(!playerReady){wantPlay=true;loadApi();return}
  const state=player.getPlayerState();
  if(state===YT.PlayerState.PLAYING)player.pauseVideo();else player.playVideo();
 };
 $('ntp-back').onclick=function(){if(duration())seekTo(getTime()-5)};
 $('ntp-forward').onclick=function(){if(duration())seekTo(getTime()+5)};
 $('ntp-speed').onchange=function(){if(sourceMode==='local')localAudio.playbackRate=Number(this.value);else if(playerReady)player.setPlaybackRate(Number(this.value))};
 $('ntp-volume').oninput=function(){if(sourceMode==='local')localAudio.volume=Number(this.value)/100;else if(playerReady)player.setVolume(Number(this.value))};
 $('ntp-mark-a').onclick=function(){if(!duration())return;loopA=getTime();if(loopB!==null&&loopB<=loopA)loopB=null;loopOn=false;paintLoop()};
 $('ntp-mark-b').onclick=function(){if(!duration())return;const t=getTime();if(loopA===null){status('Marque primeiro o ponto A');return}if(t<=loopA){status('O ponto B precisa ser depois do ponto A');return}loopB=t;loopOn=true;paintLoop();status('Trecho A–B configurado')};
 $('ntp-loop-toggle').onclick=function(){if(loopA===null||loopB===null){status('Marque os pontos A e B primeiro');return}loopOn=!loopOn;paintLoop();if(loopOn&&getTime()>=loopB){seekTo(loopA);playCurrent()}};
 $('ntp-loop-clear').onclick=function(){loopA=loopB=null;loopOn=false;paintLoop()};
 $('ntp-seek').oninput=function(){seeking=true};
 $('ntp-seek').onchange=function(){if(duration())seekTo(duration()*Number(this.value)/1000);seeking=false};
})();
'''
def once_replace(old, new, label):
    global html
    if new in html:
        return
    if old not in html:
        raise SystemExit(f"ERRO: ponto de inserção não encontrado: {label}")
    html = html.replace(old, new, 1)

if "NANOTECH_YOUTUBE_STUDY_PLAYER_V3" not in html:
    once_replace("</style>", CSS + "\n</style>", "CSS")
    once_replace('<div id="float">', '<div id="float">' + PLAYER, "player na barra de controles")
    once_replace('onclick="exportpdf()">PDF</button></div>', 'onclick="exportpdf()">PDF</button></div></div>', "fechamento do grupo de controles")
    if 'id="syoutube"' not in html:
        once_replace('<label>Cifra / letra</label>', '<label>Link do YouTube ou YouTube Music (vídeo)</label><input id="syoutube" class="field" type="url" placeholder="https://music.youtube.com/watch?v=..."><label>Cifra / letra</label>', "campo do YouTube")
    # O formulário-base já pode trazer esse campo. Nunca criar IDs duplicados, pois
    # getElementById("syoutube") precisa apontar para um único input.
    marker = "/* NANOTECH_TRANSPOSICAO_EMBUTIDA */"
    pos = html.find(marker)
    if pos < 0:
        raise SystemExit("ERRO: script de transposição não encontrado para inserir editor")
    end = html.find("</script>", pos)
    if end < 0:
        raise SystemExit("ERRO: fechamento do script de transposição não encontrado")
    transposition_script = html[pos:end]
    # O editor já faz parte de app/transposicao.js nas versões atuais.
    # Só injeta o fallback quando a implementação ainda não estiver nesse script.
    if "window.ntEditOnStage=function" not in transposition_script:
        html = html[:end] + "\n" + EDITOR + html[end:]
    once_replace("</body>", "<script>\n" + PLAYER_SCRIPT + "\n</script>\n</body>", "script do player")

target.write_text(html, encoding="utf-8")
print("Player YouTube V2 aplicado ao HTML gerado.")
