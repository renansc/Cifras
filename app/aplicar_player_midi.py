from pathlib import Path

target = Path("saida/NanotechSoft-Cifras.html")
html = target.read_text(encoding="utf-8")

if "NT_CIFRAS_MIDI_PLAYER_V1" in html:
    print("Player MIDI já aplicado.")
    raise SystemExit(0)

css = r"""
/* NT_CIFRAS_MIDI_PLAYER_V1 */
#nt-midi-panel{display:none;position:fixed;left:50%;bottom:62px;transform:translateX(-50%);width:min(560px,calc(100vw - 20px));max-height:calc(100vh - 100px);overflow:auto;z-index:1002;background:#17221a;color:#f3f6f3;border:1px solid #667968;border-radius:10px;padding:12px;box-shadow:0 8px 30px #000b;font:13px Arial,sans-serif}
#nt-midi-panel.open{display:block}
#nt-midi-panel .ntm-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
#nt-midi-panel .ntm-title{font-weight:bold;color:#c4ef9a}
#nt-midi-panel button{background:#303d32;border:1px solid #667968;color:#fff;border-radius:6px;padding:8px 10px;font-size:12px;cursor:pointer}
#nt-midi-panel button:disabled{opacity:.45;cursor:not-allowed}
#nt-midi-panel .ntm-row{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:8px 0}
#nt-midi-panel #ntm-file-name{min-width:0;flex:1 1 150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#d6e4d8}
#nt-midi-panel .ntm-status{font-size:11px;color:#cbd6cb;line-height:1.45;min-height:16px}
#nt-midi-panel .ntm-progress{display:flex;align-items:center;gap:7px;font-variant-numeric:tabular-nums}
#nt-midi-panel .ntm-progress input{flex:1;min-width:80px;accent-color:#b8ff56}
#nt-midi-panel input[type=range]{accent-color:#b8ff56}
#nt-midi-panel label{display:flex;align-items:center;gap:5px;color:#d6e4d8;font-size:11px}
#nt-midi-panel input[type=range]{width:90px}
@media(max-width:600px){#nt-midi-panel{bottom:68px;padding:10px}#nt-midi-panel .ntm-row{gap:5px}#nt-midi-panel button{padding:8px}}
"""

button = '<button type="button" id="ntp-midi-open" title="Reproduzir arquivo MIDI">♫ MIDI</button>'
anchor = '<button type="button" class="ntp-brand" id="ntp-source" title="Alternar entre YouTube e arquivo local">♫ YOUTUBE ▾</button>'
if anchor not in html:
    raise SystemExit("ERRO: não encontrei o botão de origem do player para adicionar MIDI.")
html = html.replace(anchor, anchor + "\n  " + button, 1)

panel = r"""
<div id="nt-midi-panel" aria-label="Player de arquivos MIDI">
 <div class="ntm-head"><span class="ntm-title">♫ REPRODUZIR ARQUIVO MIDI</span><button type="button" id="ntm-close" aria-label="Fechar">✕</button></div>
 <div class="ntm-row"><button type="button" id="ntm-choose">ESCOLHER ARQUIVO .MID</button><span id="ntm-file-name">Nenhum arquivo selecionado</span></div>
 <input type="file" id="ntm-file" accept=".mid,.midi,.kar,audio/midi,audio/x-midi" hidden>
 <div class="ntm-row"><button type="button" id="ntm-play" disabled>▶ REPRODUZIR</button><button type="button" id="ntm-pause" disabled>Ⅱ PAUSAR</button><button type="button" id="ntm-stop" disabled>■ PARAR</button></div>
 <div class="ntm-progress"><span id="ntm-current">00:00</span><input type="range" id="ntm-seek" min="0" max="1000" value="0" disabled><span id="ntm-duration">00:00</span></div>
 <div class="ntm-row"><label>VOLUME <input type="range" id="ntm-volume" min="0" max="100" value="80"></label><label>REVERB <input type="range" id="ntm-reverb" min="0" max="100" value="25"></label></div>
 <div class="ntm-status" id="ntm-status">Selecione um arquivo MIDI. O Cifras usará instrumentos General MIDI por meio do sintetizador integrado.</div>
 <div class="ntm-status">Na primeira reprodução, os instrumentos podem precisar ser baixados. Depois ficam armazenados em cache no navegador.</div>
</div>
"""
if 'id="nt-midi-panel"' not in html:
    audio_anchor = '<audio id="ntp-local-audio" preload="metadata"></audio>'
    if audio_anchor not in html:
        raise SystemExit("ERRO: não encontrei o elemento de áudio para inserir o painel MIDI.")
    html = html.replace(audio_anchor, audio_anchor + "\n" + panel, 1)

script = r"""
<script>
/* NT_CIFRAS_MIDI_PLAYER_V1 */
(function(){
 const $=id=>document.getElementById(id);
 const panel=$('nt-midi-panel'),open=$('ntp-midi-open'),file=$('ntm-file');
 if(!panel||!open||!file)return;
 let midi=null,duration=0,loaded=false,playing=false,timer=null,loading=false,scriptPromise=null,seeking=false,presetsResolve=null,presetsPromise=null;
 const status=t=>$('ntm-status').textContent=t;
 const fmt=n=>{n=Math.max(0,Math.floor(Number(n)||0));return String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0')};
 function loadLibrary(){
  if(window.MidiAudioPlayer)return Promise.resolve();
  if(scriptPromise)return scriptPromise;
  scriptPromise=new Promise((resolve,reject)=>{
   const s=document.createElement('script');
   s.src='https://cdn.jsdelivr.net/npm/midi-audio-player/dist/midi-audio-player.min.js';
   s.onload=()=>window.MidiAudioPlayer?resolve():reject(new Error('Biblioteca MIDI carregou, mas não disponibilizou o player.'));
   s.onerror=()=>reject(new Error('Não foi possível baixar o sintetizador MIDI. Verifique a conexão.'));
   document.head.appendChild(s);
  });
  return scriptPromise;
 }
 function update(){
  if(!midi||!duration)return;
  const remaining=Number(midi.getSongTimeRemaining&&midi.getSongTimeRemaining());
  const elapsed=Math.max(0,Math.min(duration,duration-(Number.isFinite(remaining)?remaining:duration)));
  $('ntm-current').textContent=fmt(elapsed);$('ntm-duration').textContent=fmt(duration);
  if(!seeking)$('ntm-seek').value=Math.round(elapsed/duration*1000);
 }
 function buttons(on){$('ntm-play').disabled=!on;$('ntm-pause').disabled=!on;$('ntm-stop').disabled=!on;$('ntm-seek').disabled=!on}
 function stopTimer(){if(timer){clearInterval(timer);timer=null}}
 function createPlayer(){
  if(midi)return midi;
  midi=new window.MidiAudioPlayer({volume:Number($('ntm-volume').value)/100,reverb:Number($('ntm-reverb').value)/100,localCache:true,preferred:['FluidR3_GM']});
  midi.on('computed',info=>{duration=Number(info.duration)||0;$('ntm-duration').textContent=fmt(duration);$('ntm-file-name').title=info.title||'';});
  midi.on('presetsLoaded',()=>{loaded=true;buttons(true);status('MIDI pronto. Pressione REPRODUZIR.');if(presetsResolve){presetsResolve();presetsResolve=null;}});
  midi.on('endOfFile',()=>{playing=false;stopTimer();$('ntm-play').disabled=false;update();status('Reprodução MIDI finalizada.');});
  midi.on('logs',message=>{if(typeof message==='string'&&/error|fail/i.test(message))status(message);});
  return midi;
 }
 open.addEventListener('click',()=>{panel.classList.toggle('open');});
 $('ntm-close').addEventListener('click',()=>panel.classList.remove('open'));
 $('ntm-choose').addEventListener('click',()=>file.click());
 file.addEventListener('change',async()=>{
  const chosen=file.files&&file.files[0];if(!chosen)return;
  if(loading)return;
  loading=true;loaded=false;playing=false;duration=0;stopTimer();buttons(false);
  $('ntm-file-name').textContent=chosen.name;$('ntm-file-name').title=chosen.name;
  $('ntm-current').textContent='00:00';$('ntm-duration').textContent='00:00';$('ntm-seek').value=0;
  try{
   status('Carregando sintetizador e analisando o arquivo MIDI…');
   await loadLibrary();
   const engine=createPlayer();
   presetsPromise=new Promise(resolve=>{presetsResolve=resolve;});
   await engine.load(await chosen.arrayBuffer());
   status('Arquivo MIDI analisado. Carregando instrumentos e sons…');
   if(!loaded){await Promise.race([presetsPromise,new Promise((_,reject)=>setTimeout(()=>reject(new Error('Tempo limite ao carregar os instrumentos MIDI. Verifique sua conexão.')),90000))]);}
   buttons(true);status('MIDI pronto. Pressione REPRODUZIR.');
  }catch(e){status('Erro ao abrir MIDI: '+(e&&e.message?e.message:String(e)));buttons(false);}
  finally{loading=false;}
 });
 $('ntm-play').addEventListener('click',async()=>{
  if(!midi||loading)return;
  try{
   status('Iniciando reprodução MIDI…');
   const ok=await midi.play();
   if(ok===false){status('O navegador bloqueou o áudio. Toque em reproduzir novamente.');return;}
   playing=true;status('Reproduzindo MIDI');stopTimer();timer=setInterval(update,200);update();
  }catch(e){status('Falha na reprodução: '+(e&&e.message?e.message:String(e)));}
 });
 $('ntm-pause').addEventListener('click',async()=>{
  if(!midi)return;
  try{await midi.pause();playing=false;stopTimer();update();status('MIDI pausado.');}catch(e){status('Falha ao pausar: '+e.message);}
 });
 $('ntm-stop').addEventListener('click',async()=>{
  if(!midi)return;
  try{await midi.stop();playing=false;stopTimer();update();$('ntm-seek').value=0;$('ntm-current').textContent='00:00';status('MIDI parado.');}catch(e){status('Falha ao parar: '+e.message);}
 });
 $('ntm-volume').addEventListener('input',e=>{if(midi)midi.volume=Number(e.target.value)/100;});
 $('ntm-reverb').addEventListener('input',e=>{if(midi)midi.reverb=Number(e.target.value)/100;});
 $('ntm-seek').addEventListener('input',()=>{seeking=true;});
 $('ntm-seek').addEventListener('change',async e=>{
  if(midi&&duration){const seconds=duration*Number(e.target.value)/1000;try{await midi.skipToSeconds(seconds);update();}catch(err){status('Não foi possível avançar para este ponto: '+err.message);}}
  seeking=false;
 });
 window.addEventListener('pagehide',()=>{stopTimer();});
})();
</script>
"""
if "NT_CIFRAS_MIDI_PLAYER_V1" not in html:
    if "</body>" not in html:
        raise SystemExit("ERRO: não encontrei </body> para inserir o player MIDI.")
    html = html.replace("</body>", script + "\n</body>", 1)

if "</head>" in html:
    html = html.replace("</head>", "<style>\n" + css + "\n</style>\n</head>", 1)
else:
    raise SystemExit("ERRO: não encontrei </head> para inserir o CSS do player MIDI.")

target.write_text(html, encoding="utf-8")
print("Player MIDI integrado ao HTML gerado.")
