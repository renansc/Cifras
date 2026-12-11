from pathlib import Path
import re

target = Path("saida/NanotechSoft-Cifras.html")
html = target.read_text(encoding="utf-8")

MARK = "NT_CIFRAS_VIRTUAL_INSTRUMENT_V1"
if MARK in html and "NT_CIFRAS_HARMONY_V1" in html:
    print("Instrumento virtual já aplicado.")
    raise SystemExit(0)
if MARK in html:
    print("Atualizando o instrumento virtual existente...")
    css_marker="/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 — layout teclado inferior 50% */"
    css_at=html.find(css_marker)
    if css_at>=0:
        style_at=html.rfind("<style",0,css_at)
        style_end=html.find("</style>",css_at)
        if style_at>=0 and style_end>=0:
            html=html[:style_at]+html[style_end+len("</style>"):]
    panel_at=html.find('<div id="nt-vi-panel"')
    if panel_at>=0:
        depth=0
        for token in re.finditer(r'<div\b[^>]*>|</div\s*>',html[panel_at:],re.I):
            if token.group(0).lower().startswith("</div"):
                depth-=1
            else:
                depth+=1
            if depth==0:
                panel_end=panel_at+token.end()
                html=html[:panel_at]+html[panel_end:]
                break
    js_at=html.find("/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 */")
    if js_at>=0:
        main_at=html.rfind("<script",0,js_at)
        qr_at=html.rfind("<script",0,main_at)
        js_end=html.find("</script>",js_at)
        if qr_at>=0 and js_end>=0:
            html=html[:qr_at]+html[js_end+len("</script>"):]
    html=html.replace('  <button type="button" id="ntp-instrument-open" title="Abrir instrumento virtual">♫ INSTRUMENTO</button>',"",1)

button_anchor = '<button type="button" id="ntp-midi-open" title="Reproduzir arquivo MIDI">♫ MIDI</button>'
if button_anchor not in html:
    raise SystemExit("ERRO: não encontrei o botão do player MIDI.")
html = html.replace(button_anchor, button_anchor + '\n  <button type="button" id="ntp-instrument-open" title="Abrir instrumento virtual">♫ INSTRUMENTO</button>', 1)

css = r"""
/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 — layout teclado inferior 50% */
#nt-vi-panel{display:none;position:fixed;left:0;right:0;bottom:0;top:auto;width:100vw;height:50vh;height:50dvh;z-index:1200;background:#07100df2;color:#f2f8f2;font:14px Arial,sans-serif;padding:0;overflow:hidden;touch-action:pan-y}
#nt-vi-panel.open{display:flex;align-items:stretch;justify-content:flex-end}
#nt-vi-panel.controller-full{inset:0;width:100vw;height:100vh;height:100dvh;border-radius:0;z-index:3000}
#nt-vi-panel.controller-full .ntvi-shell{border-radius:0;padding:12px 14px 8px}
#nt-vi-panel.controller-full .ntvi-keyboard-wrap{padding:8px 3px 10px}
#nt-vi-panel .ntvi-shell{box-sizing:border-box;width:100%;height:100%;min-height:0;background:linear-gradient(145deg,#1a3023,#0c1711);border:1px solid #62836b;border-bottom:0;border-radius:14px 14px 0 0;padding:7px 10px 5px;box-shadow:0 -8px 30px #0008;display:flex;flex-direction:column;gap:3px}
#nt-vi-panel .ntvi-head{display:flex;align-items:center;gap:8px;flex-wrap:nowrap;margin:0;min-height:28px}
#nt-vi-panel .ntvi-title{font-weight:800;color:#c4ef9a;font-size:13px;flex:1;white-space:nowrap}
#nt-vi-panel button,#nt-vi-panel select{background:#263b2c;border:1px solid #66836b;color:#f4fff4;border-radius:7px;padding:6px 9px;font-size:11px;font-weight:700}
#nt-vi-panel button{cursor:pointer}
#nt-vi-panel button:active{background:#b8ff56;color:#102013}
#nt-vi-panel .ntvi-controls{display:flex;align-items:center;gap:7px;flex-wrap:nowrap;margin:0;min-height:30px}
#nt-vi-panel label{display:flex;align-items:center;gap:5px;color:#d7e6d8;font-size:10px;white-space:nowrap}
#nt-vi-panel input[type=range]{accent-color:#b8ff56;width:75px}
#nt-vi-panel .ntvi-effects input{width:58px}
#nt-vi-panel .ntvi-octave{display:flex;align-items:center;gap:4px}
#nt-vi-panel .ntvi-octave strong{min-width:36px;text-align:center;color:#c4ef9a;font-size:10px}
#nt-vi-panel .ntvi-harmony{display:flex;align-items:center;gap:5px;min-width:105px;max-width:300px;flex:1;overflow:hidden;color:#d7e6d8;font-size:9px}
#nt-vi-panel .ntvi-harmony span{color:#b9cdbb;font-size:8px;font-weight:700;white-space:nowrap}
#nt-vi-panel .ntvi-harmony strong{color:#d4ff9d;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#nt-vi-panel .ntvi-harmony small{color:#b9cdbb;font-size:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#nt-vi-panel .ntvi-effects{display:flex;align-items:center;gap:12px;min-height:22px}
#nt-vi-panel .ntvi-effects label{display:flex;align-items:center;gap:4px;color:#d7e6d8;font-size:9px;white-space:nowrap}
#nt-vi-panel .ntvi-effects input{accent-color:#b8ff56;width:65px}
#nt-vi-panel .ntvi-status{display:none}
#nt-vi-panel .ntvi-network{display:none;flex-direction:column;gap:5px;padding:6px;background:#0b1710;border:1px solid #55715b;border-radius:8px;max-height:34%;overflow:auto}
#nt-vi-panel .ntvi-network.open{display:flex;position:absolute;inset:42px 8px 34px;z-index:30;max-height:none;overflow:auto;background:#0b1710f7;box-shadow:0 8px 28px #000b;padding:10px}
#nt-vi-panel .ntvi-network-row{display:flex;gap:5px;align-items:center;flex-wrap:wrap}
#nt-vi-panel .ntvi-network textarea{box-sizing:border-box;width:100%;height:62px;resize:vertical;background:#07100d;color:#dff5df;border:1px solid #66836b;border-radius:6px;padding:6px;font:10px monospace}
#nt-vi-panel .ntvi-network textarea{display:none}
#nt-vi-panel .ntvi-network.manual-mode textarea{display:block}
#nt-vi-panel .ntvi-network small{color:#b9cdbb;font-size:10px}
#nt-vi-panel .ntvi-net-state{color:#c4ef9a;font-size:10px;font-weight:700}
#nt-vi-panel .ntvi-codebox{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:6px;background:#14271a;border:1px solid #55715b;border-radius:8px}
#nt-vi-panel .ntvi-codebox span{font-size:9px;color:#b9cdbb;font-weight:700}
#nt-vi-panel .ntvi-codebox strong{font:800 22px monospace;letter-spacing:3px;color:#d4ff9d}
#nt-vi-panel .ntvi-codebox small{font-size:9px;color:#b9cdbb;flex:1;min-width:140px}
#nt-vi-panel .ntvi-qr-area{display:flex;align-items:center;justify-content:center;gap:10px;min-height:0}
#nt-vi-panel #ntvi-qr{background:#fff;padding:7px;border-radius:7px;min-width:0}
#nt-vi-panel #ntvi-qr canvas,#nt-vi-panel #ntvi-qr img{display:block;max-width:min(210px,42vw);height:auto}
#nt-vi-panel #ntvi-qr-video{display:none;width:min(230px,45vw);max-height:190px;background:#000;border-radius:7px}
#nt-vi-panel #ntvi-qr-video.scanning{display:block}
#nt-vi-panel .ntvi-keyboard-wrap{box-sizing:border-box;flex:1;min-height:0;width:100%;overflow:hidden;padding:3px 1px 5px;touch-action:pan-x}
#nt-vi-panel .ntvi-keyboard{position:relative;display:flex;width:100%;min-width:0;height:100%;user-select:none;-webkit-user-select:none}
#nt-vi-panel .ntvi-white{position:relative;flex:1;min-width:0;background:linear-gradient(180deg,#fff,#dfe6df);border:1px solid #66756a;border-radius:0 0 6px 6px;z-index:1;display:flex;align-items:flex-end;justify-content:center;padding-bottom:7px;color:#26342a;font-size:9px;font-weight:700;touch-action:none}
#nt-vi-panel .ntvi-white.active{background:linear-gradient(180deg,#caff8b,#82c94a)}
#nt-vi-panel .ntvi-black{position:absolute;top:0;height:62%;width:4.45%;margin-left:-2.225%;background:linear-gradient(110deg,#354039,#080d0a 65%);border:1px solid #000;border-radius:0 0 5px 5px;z-index:3;box-shadow:0 4px 5px #0008;touch-action:none}
#nt-vi-panel .ntvi-black.active{background:linear-gradient(110deg,#b8e88c,#527b38)}
#nt-vi-panel .ntvi-black:after{content:"";position:absolute;bottom:5px;left:20%;right:20%;height:3px;border-radius:3px;background:#ffffff35}
#nt-vi-panel .ntvi-foot{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:nowrap;color:#aebfb1;font-size:9px;min-height:14px}
@media(max-width:600px){#nt-vi-panel .ntvi-shell{padding:5px 5px 3px;gap:2px}#nt-vi-panel .ntvi-title{font-size:11px}#nt-vi-panel .ntvi-head{min-height:25px}#nt-vi-panel .ntvi-controls{gap:4px;min-height:28px;flex-wrap:wrap}#nt-vi-panel .ntvi-harmony{flex:1 1 125px;max-width:none}#nt-vi-panel .ntvi-effects{gap:7px;min-height:19px}#nt-vi-panel .ntvi-effects label{font-size:8px}#nt-vi-panel .ntvi-effects input{width:48px}#nt-vi-panel button,#nt-vi-panel select{padding:5px 6px;font-size:9px}#nt-vi-panel label{font-size:9px;gap:3px}#nt-vi-panel input[type=range]{width:48px}#nt-vi-panel .ntvi-foot{font-size:8px}}
@media(max-height:420px){#nt-vi-panel .ntvi-foot{display:none}#nt-vi-panel .ntvi-head{min-height:22px}#nt-vi-panel .ntvi-controls{min-height:24px}}
body.ntvi-open #float{bottom:calc(50vh + 4px);bottom:calc(50dvh + 4px)}
@media print{#nt-vi-panel{display:none!important}}
"""
if "</head>" not in html:
    raise SystemExit("ERRO: não encontrei </head>.")
html = html.replace("</head>", "<style>\n" + css + "\n</style>\n</head>", 1)

panel = r"""
<div id="nt-vi-panel" aria-label="Instrumento virtual">
 <section class="ntvi-shell">
  <div class="ntvi-head"><span class="ntvi-title">♫ CONTROLADOR MIDI — CIFRAS</span><button type="button" id="ntvi-audio-enable">ATIVAR ÁUDIO</button><button type="button" id="ntvi-fullscreen">TELA CHEIA</button><button type="button" id="ntvi-audio-reset">ATUALIZAR SAÍDA</button><button type="button" id="ntvi-network-toggle">CONEXÃO WI-FI</button><button type="button" id="ntvi-close">FECHAR ✕</button></div>
  <div class="ntvi-controls">
   <label>TIMBRE
    <select id="ntvi-preset">
     <option value="piano">Piano suave</option>
     <option value="grand">Piano de cauda (modelado)</option>
     <option value="rhodes">Piano elétrico Rhodes</option>
     <option value="wurlitzer">Piano elétrico Wurlitzer</option>
     <option value="electric">Piano elétrico clássico</option>
     <option value="organ">Órgão drawbar</option>
     <option value="strings">Cordas</option>
     <option value="pad">Synth Pad</option>
     <option value="lead">Synth Lead</option>
     <option value="pluck">Pluck</option>
    </select>
   </label>
   <div class="ntvi-octave"><button type="button" id="ntvi-oct-down">− OITAVA</button><strong id="ntvi-oct-label">C3–B4</strong><button type="button" id="ntvi-oct-up">+ OITAVA</button></div>
   <label>VOLUME <input type="range" id="ntvi-volume" min="0" max="100" value="70"></label>
   <div class="ntvi-harmony" aria-live="polite" aria-atomic="true"><span>ACORDE / INTERVALO</span><strong id="ntvi-harmony-name">—</strong><small id="ntvi-harmony-detail">Toque uma ou mais notas</small></div>
  </div>
  <div class="ntvi-effects">
   <label>REVERB <input type="range" id="ntvi-reverb" min="0" max="100" value="22"></label>
   <label>CHORUS <input type="range" id="ntvi-chorus" min="0" max="100" value="12"></label>
   <label>DELAY <input type="range" id="ntvi-delay" min="0" max="100" value="8"></label>
  </div>
  <div class="ntvi-network" id="ntvi-network"><div class="ntvi-net-state" id="ntvi-net-state">Sem conexão • Wi-Fi local ponto a ponto</div><div class="ntvi-network-row"><label>ENDEREÇO DO SERVIÇO LOCAL <input id="ntvi-signal-url" type="url" value="wss://192.168.200.10:8766" style="min-width:210px;width:260px"></label><button type="button" id="ntvi-save-signal">SALVAR ENDEREÇO</button><button type="button" id="ntvi-offer">GERAR QR DE CONEXÃO</button><button type="button" id="ntvi-disconnect">DESCONECTAR</button></div><small>O endereço salvo fica neste aparelho. A conexão tenta se recuperar ao voltar à página; use DESCONECTAR em qualquer aparelho para encerrar nos dois.</small><div class="ntvi-codebox"><span> CÓDIGO DA SESSÃO </span><strong id="ntvi-session-code">------</strong><small>Leia o QR no pareamento inicial. Depois, a sessão salva pode ser retomada sem ler outro QR.</small></div><div class="ntvi-qr-area"><div id="ntvi-qr" aria-label="QR Code de pareamento"></div><video id="ntvi-qr-video" playsinline muted></video></div><div class="ntvi-network-row"><button type="button" id="ntvi-scan">LER QR CODE</button><button type="button" id="ntvi-stop-scan">PARAR CÂMERA</button><button type="button" id="ntvi-manual-toggle">MOSTRAR CAMPO MANUAL</button><button type="button" id="ntvi-copy">COPIAR CÓDIGO COMPLETO</button></div><textarea id="ntvi-sdp" spellcheck="false" placeholder="Alternativa: cole aqui o código completo recebido..."></textarea><div class="ntvi-network-row"><button type="button" id="ntvi-midi-input">ATIVAR MIDI USB / BLE</button><label>ENTRADA <select id="ntvi-midi-input-port"><option value="">Sem entrada MIDI</option></select></label><label>SAÍDA <select id="ntvi-midi-output-port"><option value="">Sem saída MIDI</option></select></label><small id="ntvi-midi-state">MIDI ainda não ativado</small></div></div>
  <div class="ntvi-status" id="ntvi-status">Toque nas teclas para ouvir. Se usar fone Bluetooth, selecione-o como saída de mídia no Android.</div>
  <div class="ntvi-keyboard-wrap"><div class="ntvi-keyboard" id="ntvi-keyboard" role="group" aria-label="Teclado de duas oitavas"></div></div>
  <div class="ntvi-foot"><span>Teclado sensível ao toque • Polifonia • Sem instalação de sintetizador externo</span><span id="ntvi-note">Nota: —</span></div>
 </section>
</div>
"""
if 'id="nt-vi-panel"' not in html:
    html = html.replace("</body>", panel + "\n</body>", 1)

js = r"""
<script>
/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 */
/* NT_CIFRAS_HARMONY_V1 — intervalos e acordes ativos */
(function(){
 const $=id=>document.getElementById(id);
 const panel=$('nt-vi-panel'),open=$('ntp-instrument-open'),keyboard=$('ntvi-keyboard');
 if(!panel||!open||!keyboard)return;
 let audio=null,master=null,reverbWet=null,chorusWet=null,delayWet=null,base=48,active=new Map(),midiHeld=new Set(),preset='piano',pendingRelayAck=null;
 let peer=null,dataChannel=null,midiAccess=null,midiOutput=null,sessionCode="",qrStream=null,qrScanTimer=null,signalSocket=null,signalUrl="",sessionRole="",reconnectTimer=null,reconnectDelay=1000,renegotiating=false,intentionalDisconnect=false;
 const DEFAULT_SIGNAL_URL='wss://192.168.200.10:8766',SESSION_KEY='cifras-midi-session-v1',CLIENT_KEY='cifras-midi-client-v1',SIGNAL_KEY='cifras-midi-signal-url-v1';
 let clientId=localStorage.getItem(CLIENT_KEY);if(!clientId){clientId=crypto.randomUUID?crypto.randomUUID():String(Date.now())+Math.random().toString(36).slice(2);localStorage.setItem(CLIENT_KEY,clientId)}
 const white=[0,2,4,5,7,9,11,12,14,16,17,19,21,23];
 const black=[1,3,6,8,10,13,15,18,20,22];
 const names=['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'];
 function status(t){$('ntvi-status').textContent=t}
 function noteName(n){return names[n%12]+(Math.floor(n/12)-1)}
 const harmonyPitchNames=['Dó','Dó♯','Ré','Ré♯','Mi','Fá','Fá♯','Sol','Sol♯','Lá','Lá♯','Si'];
 const intervalQualities=['justa','menor','maior','menor','maior','justa','aumentada / diminuta','justa','menor','maior','menor','maior'];
 const intervalDegrees=[1,2,2,3,3,4,4,5,6,6,7,7];
 const chordShapes=[
  {tones:[0,4,7],symbol:'maior',label:'tríade maior'},{tones:[0,3,7],symbol:'menor',label:'tríade menor'},
  {tones:[0,3,6],symbol:'dim',label:'acorde diminuto'},{tones:[0,4,8],symbol:'aum',label:'acorde aumentado'},
  {tones:[0,2,7],symbol:'sus2',label:'acorde suspenso 2'},{tones:[0,5,7],symbol:'sus4',label:'acorde suspenso 4'},
  {tones:[0,4,7,10],symbol:'7',label:'sétima dominante'},{tones:[0,4,7,11],symbol:'maj7',label:'sétima maior'},
  {tones:[0,3,7,10],symbol:'m7',label:'menor com sétima'},{tones:[0,3,6,10],symbol:'m7♭5',label:'meio-diminuto'},
  {tones:[0,3,6,9],symbol:'dim7',label:'diminuto com sétima'},{tones:[0,3,7,11],symbol:'m(maj7)',label:'menor com sétima maior'},
  {tones:[0,4,7,9],symbol:'6',label:'maior com sexta'},{tones:[0,3,7,9],symbol:'m6',label:'menor com sexta'},
  {tones:[0,2,4,7],symbol:'add9',label:'maior add9'},{tones:[0,2,4,7,10],symbol:'9',label:'nona dominante'},
  {tones:[0,2,4,7,11],symbol:'maj9',label:'maior com nona'},{tones:[0,2,3,7,10],symbol:'m9',label:'menor com nona'},
  {tones:[0,2,4,5,7,10],symbol:'11',label:'décima primeira dominante'},
  {tones:[0,2,4,5,7,9,10],symbol:'13',label:'décima terceira dominante'},
  {tones:[0,2,4,5,7,9,11],symbol:'maj13',label:'maior com décima terceira'}
 ];
 function harmonyPitch(pc){return harmonyPitchNames[(pc+12)%12]}
 function midiPitch(note){return harmonyPitch(note%12)+(Math.floor(note/12)-1)}
 function intervalName(semitones){const octaves=Math.floor(semitones/12),pc=semitones%12;if(semitones===0)return 'uníssono';return (intervalDegrees[pc]+octaves*7)+'ª '+intervalQualities[pc]}
 function chordMatches(pcs){
  const found=[];
  for(let root=0;root<12;root++){
   const offsets=pcs.map(pc=>(pc-root+12)%12).sort((a,b)=>a-b);
   for(const shape of chordShapes){
    const exact=offsets.length===shape.tones.length&&offsets.every((n,i)=>n===shape.tones[i]);
    const partial=!exact&&pcs.length>=3&&(offsets.includes(3)||offsets.includes(4))&&offsets.every(n=>shape.tones.includes(n));
    if(exact||partial)found.push({root,shape,exact,missing:shape.tones.filter(n=>!offsets.includes(n))});
   }
  }
  found.sort((a,b)=>Number(b.exact)-Number(a.exact)||a.shape.tones.length-b.shape.tones.length);return found;
 }
 function updateHarmony(){
  const title=$('ntvi-harmony-name'),detail=$('ntvi-harmony-detail');if(!title||!detail)return;
  const notes=[...new Set([...active.keys(),...midiHeld])].sort((a,b)=>a-b),names=notes.map(midiPitch),pcs=[...new Set(notes.map(n=>n%12))].sort((a,b)=>a-b);
  if(!notes.length){title.textContent='—';detail.textContent='Toque uma ou mais notas';title.title=detail.title='';return}
  if(notes.length===1){title.textContent=names[0];detail.textContent='Toque outra nota para ver o intervalo';title.title=detail.title=names[0];return}
  if(pcs.length===1){title.textContent=intervalName(notes[notes.length-1]-notes[0]);detail.textContent=names.join('–');title.title=detail.title=names.join(' • ');return}
  if(pcs.length===2){
   const distance=notes[notes.length-1]-notes[0],root=notes[0]%12,quality=distance%12;
   const guess=quality===4?harmonyPitch(root)+' maior provável':quality===3?harmonyPitch(root)+' menor provável':'';
   title.textContent=guess||intervalName(distance);detail.textContent=(guess?'incompleto • ':'')+intervalName(distance)+' • '+names.join('–');
   title.title=detail.title='Notas: '+names.join(', ')+(guess?' • acorde sugerido, sem a quinta':'');return;
  }
  const found=chordMatches(pcs),exact=found.filter(m=>m.exact),chosen=exact.length?exact:found;
  if(chosen.length){
   const matches=chosen.filter((m,i,a)=>a.findIndex(x=>x.root===m.root&&x.shape.symbol===m.shape.symbol)===i).slice(0,2),first=matches[0];
   const chord=matches.map(m=>harmonyPitch(m.root)+' '+m.shape.symbol).join(' / '),bass=notes[0]%12,inversion=bass!==first.root?' • baixo '+harmonyPitch(bass):'';
   title.textContent=chord+(first.exact?'':' (incompleto)')+inversion;
   const intervals=pcs.map(pc=>(pc-first.root+12)%12).filter(n=>n!==0).sort((a,b)=>a-b).map(intervalName);
   detail.textContent=(intervals.length?'intervalos: '+intervals.join(' + '):first.shape.label)+(first.missing.length&&!first.exact?' • faltam '+first.missing.map(n=>harmonyPitch((first.root+n)%12)).join(', '):'');
   title.title=detail.title=first.shape.label+' • notas: '+names.join(', ')+(inversion?' • inversão'+inversion.replace(' • baixo',''):'');return;
  }
  const intervals=pcs.map(pc=>(pc-pcs[0]+12)%12).filter(n=>n!==0).sort((a,b)=>a-b).map(intervalName);
  title.textContent='Combinação de notas';detail.textContent=intervals.join(' + ')+' • '+names.join('–');
  title.title=detail.title='Não foi identificado um acorde comum • notas: '+names.join(', ');
 }
 function ensureAudio(){
  if(!audio){
   const AC=window.AudioContext||window.webkitAudioContext;
   if(!AC){status('Este navegador não oferece suporte ao áudio Web Audio.');return false}
   audio=new AC();master=audio.createGain();master.gain.value=Number($('ntvi-volume').value)/100;
   const dry=audio.createGain();dry.gain.value=1;master.connect(dry);dry.connect(audio.destination);
   const convolver=audio.createConvolver(),irLength=Math.floor(audio.sampleRate*2.1),ir=audio.createBuffer(2,irLength,audio.sampleRate);
   for(let ch=0;ch<2;ch++){const data=ir.getChannelData(ch);for(let i=0;i<irLength;i++){const fade=Math.pow(1-i/irLength,2.7);data[i]=(Math.random()*2-1)*fade;}}
   convolver.buffer=ir;reverbWet=audio.createGain();reverbWet.gain.value=0.22;master.connect(convolver);convolver.connect(reverbWet);reverbWet.connect(audio.destination);
   const chorusDelay=audio.createDelay(0.06);chorusDelay.delayTime.value=0.018;chorusWet=audio.createGain();chorusWet.gain.value=0.12;
   const lfo=audio.createOscillator(),depth=audio.createGain();lfo.frequency.value=0.75;depth.gain.value=0.006;lfo.connect(depth);depth.connect(chorusDelay.delayTime);lfo.start();master.connect(chorusDelay);chorusDelay.connect(chorusWet);chorusWet.connect(audio.destination);
   const echo=audio.createDelay(1);echo.delayTime.value=0.28;const feedback=audio.createGain();feedback.gain.value=0.22;delayWet=audio.createGain();delayWet.gain.value=0.08;master.connect(echo);echo.connect(feedback);feedback.connect(echo);echo.connect(delayWet);delayWet.connect(audio.destination);
  }
  if(audio.state==='suspended')audio.resume();
  return true;
 }
 function makeVoice(note){
  const freq=440*Math.pow(2,(note-69)/12),now=audio.currentTime;
  const gain=audio.createGain(),filter=audio.createBiquadFilter();
  const cutoffs={piano:5200,grand:6800,rhodes:6200,wurlitzer:4800,electric:3800,organ:10500,strings:7200,pad:5200,lead:7600,pluck:6500};
  filter.type='lowpass';filter.frequency.value=cutoffs[preset]||6000;filter.Q.value=preset==='wurlitzer'?1.8:0.7;
  gain.gain.setValueAtTime(0.0001,now);
  const attack={piano:0.012,grand:0.008,rhodes:0.006,wurlitzer:0.004,electric:0.012,organ:0.018,strings:0.16,pad:0.34,lead:0.012,pluck:0.004}[preset]||0.012;
  const peak=preset==='organ'?0.19:0.21;
  gain.gain.exponentialRampToValueAtTime(peak,now+attack);
  const decay={piano:0.16,grand:0.11,rhodes:0.09,wurlitzer:0.075,electric:0.13,pluck:0.045}[preset];
  if(decay)gain.gain.exponentialRampToValueAtTime(preset==='grand'?0.075:0.085,now+decay);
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
 function down(note,el,remote=false){
  if(active.has(note))return;
  if(!ensureAudio())return;
  const voice=makeVoice(note);active.set(note,voice);
  if(el)el.classList.add('active');
  updateHarmony();
  if(!remote)sendMidi([0x90,note,100]);
  $('ntvi-note').textContent='Nota: '+noteName(note);
 }
 function up(note,el,remote=false){
  const voice=active.get(note);if(!voice)return;
  active.delete(note);if(el)el.classList.remove('active');updateHarmony();if(!remote)sendMidi([0x80,note,0]);
  const now=audio.currentTime,g=voice.gain.gain,release=voice.release||0.18;
  g.cancelScheduledValues(now);g.setValueAtTime(Math.max(g.value,0.0001),now);g.exponentialRampToValueAtTime(0.0001,now+release);
  voice.oscillators.forEach(o=>{try{o.stop(now+release+0.02)}catch(e){}});
 }
 function releaseAll(){for(const [note,voice] of active){up(note,keyboard.querySelector('[data-note="'+note+'"]'))}for(const note of midiHeld)sendMidi([0x80,note,0]);midiHeld.clear();updateHarmony()}
 function render(){
  releaseAll();keyboard.innerHTML='';
  white.forEach((semi,i)=>{
   const note=base+semi,el=document.createElement('div');el.className='ntvi-white';el.dataset.note=note;
   if(semi%12===0)el.textContent=noteName(note);
   keyboard.appendChild(el);wire(el,note);
  });
  black.forEach(semi=>{
   const note=base+semi,before=white.filter(x=>x<semi).length,el=document.createElement('div');
   el.className='ntvi-black';el.dataset.note=note;el.style.left=(before/14*100)+'%';
   keyboard.appendChild(el);wire(el,note);
  });
  $('ntvi-oct-label').textContent=noteName(base)+'–'+noteName(base+23);
 }
 function wire(el,note){
  el.addEventListener('pointerdown',e=>{e.preventDefault();try{el.setPointerCapture(e.pointerId)}catch(_){}down(note,el)});
  const release=e=>{e.preventDefault();up(note,el)};
  el.addEventListener('pointerup',release);el.addEventListener('pointercancel',release);el.addEventListener('lostpointercapture',()=>up(note,el));
 }
 function netState(t){$('ntvi-net-state').textContent=t}
 function newSessionCode(){return String(Math.floor(100000+Math.random()*900000))}
 function sessionPayload(desc){return JSON.stringify({app:"cifras-midi",code:sessionCode,description:desc,signalUrl:signalUrl})}
 function parsePayload(raw){const v=JSON.parse(raw);if(v&&v.app==="cifras-midi"&&v.description)return v;return {app:"cifras-midi",code:"",description:v}}
 function showSessionCode(code){sessionCode=code;$("ntvi-session-code").textContent=code||"------"}
 function savedSession(){try{return JSON.parse(localStorage.getItem(SESSION_KEY)||"null")}catch(_){return null}}
 function storeSession(connected){localStorage.setItem(SESSION_KEY,JSON.stringify({role:sessionRole,code:sessionCode,signalUrl,connected:!!connected}))}
 function signalWsUrl(url){const u=new URL(url);u.searchParams.set("client",clientId);return u.toString()}
 function clearPeer(){if(dataChannel){try{dataChannel.close()}catch(_){}dataChannel=null}if(peer){try{peer.close()}catch(_){}peer=null}}
 function stopLocalSession(notify=false){intentionalDisconnect=true;if(reconnectTimer){clearTimeout(reconnectTimer);reconnectTimer=null}if(notify&&signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.send(JSON.stringify({type:"disconnect",code:sessionCode}))}catch(_){}}clearPeer();if(signalSocket){try{signalSocket.close()}catch(_){}signalSocket=null}localStorage.removeItem(SESSION_KEY);sessionRole="";sessionCode="";signalUrl="";showSessionCode("");netState("Desconectado por solicitação.")}
 function scheduleResume(){if(intentionalDisconnect||reconnectTimer||!savedSession())return;const wait=reconnectDelay;reconnectDelay=Math.min(10000,reconnectDelay*2);reconnectTimer=setTimeout(()=>{reconnectTimer=null;resumeSavedSession()},wait)}
 async function resumeSavedSession(){const saved=savedSession();if(!saved||intentionalDisconnect)return;sessionRole=saved.role;sessionCode=saved.code;signalUrl=saved.signalUrl;showSessionCode(sessionCode);if(sessionRole==="offer"&&!saved.connected){netState("Sessão ainda não pareada; gere um novo QR.");return}netState("Retomando conexão MIDI salva...");try{if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){if(saved.connected&&sessionRole==="offer"&&peer&&peer.connectionState!=="connected")await createReconnectOffer();else if(saved.connected&&sessionRole==="answer"&&peer&&peer.connectionState!=="connected")signalSocket.send(JSON.stringify({type:"reconnect-request",code:sessionCode}));return}await connectSignal(signalUrl);reconnectDelay=1000}catch(e){netState("Reconexão pendente: "+e.message);scheduleResume()}}
 function initSignalSetting(){$('ntvi-signal-url').value=localStorage.getItem(SIGNAL_KEY)||DEFAULT_SIGNAL_URL}
 function disconnectSession(){if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.send(JSON.stringify({type:'disconnect',code:sessionCode}))}catch(_){}}setTimeout(()=>stopLocalSession(false),250)}
 function saveSignalSetting(){const value=$("ntvi-signal-url").value.trim().replace(/\/$/,"");if(!/^wss:\/\//i.test(value)){netState("Endereço inválido. Use wss://IP:8766");return false}try{new URL(value)}catch(_){netState("Endereço WSS inválido.");return false}localStorage.setItem(SIGNAL_KEY,value);$("ntvi-signal-url").value=value;netState("Endereço WSS salvo neste aparelho.");return true}
 function signalAddress(){return (localStorage.getItem(SIGNAL_KEY)||DEFAULT_SIGNAL_URL).replace(/\/$/,"")}
 function waitRelay(expectedType){return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{if(pendingRelayAck){pendingRelayAck=null;reject(new Error("O servidor não confirmou "+expectedType+" em 8 segundos."))}},8000);pendingRelayAck={resolve,reject,timer,expectedType}})}
  function renderQr(){const target=$("ntvi-qr");target.innerHTML="";target.style.display="block";try{const payload=$("ntvi-sdp").value;if(!payload)throw new Error("Os dados do convite ainda não foram gerados.");if(typeof QRCode!=="function")throw new Error("O gerador QR local não foi incorporado nesta versão.");new QRCode(target,{text:payload,width:340,height:340,colorDark:"#000000",colorLight:"#ffffff",correctLevel:QRCode.CorrectLevel.L});netState("QR Code gerado localmente • mostre esta tela ao outro aparelho");}catch(e){target.textContent="Falha ao gerar QR Code: "+String(e.message);target.style.cssText="padding:14px;color:#111;background:#fff;font:12px Arial;overflow-wrap:anywhere";netState("Falha ao gerar QR Code: "+e.message)}}
 async function stopQrScan(){if(qrScanTimer){clearInterval(qrScanTimer);qrScanTimer=null}if(qrStream){qrStream.getTracks().forEach(t=>t.stop());qrStream=null}$("ntvi-qr-video").srcObject=null;$("ntvi-qr-video").classList.remove("scanning")}
 async function startQrScan(){try{if(!("BarcodeDetector" in window))throw new Error("Este navegador não oferece leitura de QR pela câmera integrada. Atualize o Chrome/Edge.");const detector=new BarcodeDetector({formats:["qr_code"]});qrStream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});const video=$("ntvi-qr-video");video.srcObject=qrStream;video.classList.add("scanning");await video.play();netState("Aponte a câmera para o QR Code do computador");qrScanTimer=setInterval(async()=>{try{const codes=await detector.detect(video);if(codes.length){$("ntvi-sdp").value=codes[0].rawValue;await stopQrScan();const p=parsePayload($("ntvi-sdp").value);if(p.code)showSessionCode(p.code);if(p.signalUrl&&p.description&&p.description.type==="offer"){netState("QR lido • iniciando resposta automática...");await makeAnswer()}else netState("QR inválido: convite não reconhecido");}}catch(_){}},350)}catch(e){netState("Leitura indisponível: "+e.message)}}
 function connectSignal(url){return new Promise((resolve,reject)=>{if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){resolve(signalSocket);return}const ws=new WebSocket(signalWsUrl(url));signalSocket=ws;const timeout=setTimeout(()=>{try{ws.close()}catch(_){}reject(new Error('Tempo esgotado ao conectar ao serviço local.'))},10000);ws.onopen=()=>{clearTimeout(timeout);resolve(ws)};ws.onerror=()=>{clearTimeout(timeout);reject(new Error('Falha no canal seguro. Abra primeiro https://192.168.200.10:8766/ e aceite o certificado local.'))};ws.onmessage=async e=>{try{const msg=JSON.parse(e.data);if(msg.type==='ready'){const saved=savedSession();if(msg.count===2&&saved&&saved.role==='offer'&&saved.connected)createReconnectOffer();else if(msg.count===1)netState('Aguardando o outro aparelho...')}else if(msg.type==='answer'&&peer&&msg.description){if(msg.code!==sessionCode)throw new Error('Código de sessão diferente.');await peer.setRemoteDescription(msg.description)}else if(msg.type==='offer'&&sessionRole==='answer'&&msg.description){if(msg.code!==sessionCode)throw new Error('Código de sessão diferente.');await answerIncomingOffer(msg.description)}else if(msg.type==='disconnect'){stopLocalSession(false)}else if(msg.type==='reconnect-request'&&sessionRole==='offer'){createReconnectOffer()}else if(msg.type==='relayed'&&pendingRelayAck){const ack=pendingRelayAck;pendingRelayAck=null;clearTimeout(ack.timer);if(msg.message_type===ack.expectedType&&msg.recipients===1)ack.resolve();else ack.reject(new Error('O servidor não encaminhou '+ack.expectedType+' (destinatários: '+msg.recipients+').'))}else if(msg.type==='error')netState('Serviço local: '+msg.message)}catch(err){netState('Erro na sinalização: '+err.message)}};ws.onclose=()=>{if(pendingRelayAck){pendingRelayAck.reject(new Error('Canal WebSocket fechou antes da confirmação.'));pendingRelayAck=null}if(signalSocket===ws){signalSocket=null;if(!intentionalDisconnect)netState('Canal interrompido • tentando retomar...');scheduleResume()}}})}
 function sendMidiOutput(bytes){if(midiOutput&&midiOutput.state==='connected'){try{midiOutput.send(Array.from(bytes))}catch(e){$('ntvi-midi-state').textContent='Falha na saída MIDI: '+e.message}}}
 function sendMidi(bytes){if(dataChannel&&dataChannel.readyState==='open')dataChannel.send(JSON.stringify({midi:Array.from(bytes)}));sendMidiOutput(bytes)}
 function forwardInputMidi(bytes){const status=bytes[0]&0xf0,note=bytes[1],velocity=bytes[2]||0;if(status===0x90&&velocity>0)midiHeld.add(note);else if(status===0x80||(status===0x90&&velocity===0))midiHeld.delete(note);updateHarmony();if(dataChannel&&dataChannel.readyState==='open')dataChannel.send(JSON.stringify({midi:Array.from(bytes)}))}
 function receiveMidi(bytes){if(!Array.isArray(bytes)||!bytes.length)return;sendMidiOutput(bytes);const status=bytes[0]&0xf0,note=bytes[1],velocity=bytes[2]||0;if(status===0x90&&velocity>0)down(note,null,true);else if(status===0x80||(status===0x90&&velocity===0))up(note,null,true)}
 function setupChannel(ch){dataChannel=ch;ch.onopen=()=>{storeSession(true);reconnectDelay=1000;netState('CONECTADO • MIDI pronto • sessão salva neste aparelho')};ch.onclose=()=>{if(!intentionalDisconnect)netState('Canal MIDI interrompido • retomando...')};ch.onerror=()=>netState('Erro no canal MIDI');ch.onmessage=e=>{try{const m=JSON.parse(e.data);if(m.midi)receiveMidi(m.midi)}catch(_){}}}
 function waitIce(pc){return new Promise(resolve=>{if(pc.iceGatheringState==='complete')return resolve();const timer=setTimeout(()=>resolve(),12000);pc.addEventListener('icegatheringstatechange',()=>{if(pc.iceGatheringState==='complete'){clearTimeout(timer);resolve()}},{once:false})})}
 function createPeer(role){clearPeer();peer=new RTCPeerConnection({iceServers:[]});monitorPeer(peer);if(role==='offer')setupChannel(peer.createDataChannel('cifras-midi',{ordered:true}));else peer.ondatachannel=e=>setupChannel(e.channel);return peer}
 async function createReconnectOffer(){if(renegotiating||!signalSocket||signalSocket.readyState!==WebSocket.OPEN||sessionRole!=='offer')return;renegotiating=true;try{createPeer('offer');const offer=await peer.createOffer();await peer.setLocalDescription(offer);await waitIce(peer);const ack=waitRelay('offer');signalSocket.send(JSON.stringify({type:'offer',code:sessionCode,description:peer.localDescription}));await ack;netState('Sessão retomada • MIDI pronto')}catch(e){netState('Retomando conexão: '+e.message);scheduleResume()}finally{renegotiating=false}}
 async function answerIncomingOffer(offer){if(!signalSocket||signalSocket.readyState!==WebSocket.OPEN)return;createPeer('answer');await peer.setRemoteDescription(offer);const answer=await peer.createAnswer();await peer.setLocalDescription(answer);await waitIce(peer);const ack=waitRelay('answer');signalSocket.send(JSON.stringify({type:'answer',code:sessionCode,description:peer.localDescription}));await ack}
 function monitorPeer(pc){pc.oniceconnectionstatechange=()=>{if(pc.iceConnectionState==='failed'||pc.iceConnectionState==='disconnected'){if(sessionRole==='answer'&&signalSocket&&signalSocket.readyState===WebSocket.OPEN)signalSocket.send(JSON.stringify({type:'reconnect-request',code:sessionCode}));else scheduleResume()}};pc.onconnectionstatechange=()=>{if(pc.connectionState==='connected'){storeSession(true);reconnectDelay=1000;netState('CONECTADO • MIDI pronto • sessão salva neste aparelho')}else if(pc.connectionState==='failed'||pc.connectionState==='disconnected')scheduleResume()};pc.onicegatheringstatechange=()=>{if(pc.iceGatheringState==='complete')netState('Candidatos de rede local preparados')};}
 async function makeOffer(){try{const existing=savedSession();if(existing&&existing.connected){await resumeSavedSession();netState('A sessão salva já está ativa; use DESCONECTAR para criar outro pareamento.');return}if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.close()}catch(_){}signalSocket=null}intentionalDisconnect=false;sessionRole='offer';sessionCode=newSessionCode();const base=signalAddress();if(!/^wss:\/\//i.test(base))throw new Error('Endereço WSS inválido. Salve o endereço antes de conectar.');signalUrl=base+'/signal/'+(crypto.randomUUID?crypto.randomUUID().replace(/-/g,''):sessionCode+Date.now());storeSession(false);await connectSignal(signalUrl);createPeer('offer');const offer=await peer.createOffer();await peer.setLocalDescription(offer);netState('Preparando convite pela rede local...');await waitIce(peer);$('ntvi-sdp').value=sessionPayload(peer.localDescription);await renderQr();netState('QR pronto • leia no outro aparelho apenas no pareamento inicial')}catch(e){netState('Erro ao gerar convite: '+e.message)}}
 async function makeAnswer(){try{const payload=parsePayload($('ntvi-sdp').value.trim()),offer=payload.description;if(!offer||offer.type!=='offer'||!payload.signalUrl)throw new Error('Convite inválido ou sem endereço do serviço local.');intentionalDisconnect=false;sessionRole='answer';sessionCode=payload.code;signalUrl=payload.signalUrl;showSessionCode(sessionCode);storeSession(false);await connectSignal(signalUrl);createPeer('answer');await peer.setRemoteDescription(offer);const answer=await peer.createAnswer();await peer.setLocalDescription(answer);await waitIce(peer);if(!signalSocket||signalSocket.readyState!==WebSocket.OPEN)throw new Error('Canal WebSocket não está aberto; resposta não enviada.');const ack=waitRelay('answer');signalSocket.send(JSON.stringify({type:'answer',code:sessionCode,description:peer.localDescription}));netState('Resposta enviada • aguardando confirmação do servidor...');await ack;}catch(e){netState('Falha ao responder: '+e.message)}}
 async function finishConnection(){stopLocalSession(true)}
 async function enableMidi(){try{if(!navigator.requestMIDIAccess)throw new Error('Este navegador não disponibiliza Web MIDI. Use Chrome/Edge atualizado em HTTPS.');midiAccess=await navigator.requestMIDIAccess({sysex:false});const ins=$('ntvi-midi-input-port'),outs=$('ntvi-midi-output-port');function refresh(){const oldIn=localStorage.getItem('cifras-midi-input-id')||ins.value,oldOut=localStorage.getItem('cifras-midi-output-id')||outs.value;ins.innerHTML='<option value="">Sem entrada MIDI</option>';outs.innerHTML='<option value="">Sem saída MIDI</option>';midiAccess.inputs.forEach(port=>ins.add(new Option((port.name||'Dispositivo MIDI')+(port.state==='connected'?'':' (desconectado)'),port.id)));midiAccess.outputs.forEach(port=>outs.add(new Option((port.name||'Saída MIDI')+(port.state==='connected'?'':' (desconectado)'),port.id)));if([...ins.options].some(option=>option.value===oldIn))ins.value=oldIn;if([...outs.options].some(option=>option.value===oldOut))outs.value=oldOut;bindInput();bindOutput();$('ntvi-midi-state').textContent=midiAccess.inputs.size+' entrada(s) • '+midiAccess.outputs.size+' saída(s) MIDI'}function bindInput(){midiAccess.inputs.forEach(port=>port.onmidimessage=null);const selected=midiAccess.inputs.get(ins.value);if(selected)selected.onmidimessage=e=>forwardInputMidi(e.data);if(ins.value)localStorage.setItem('cifras-midi-input-id',ins.value)}function bindOutput(){midiOutput=outs.value?midiAccess.outputs.get(outs.value):null;if(outs.value)localStorage.setItem('cifras-midi-output-id',outs.value);$('ntvi-midi-state').textContent=midiOutput?'Saída ativa: '+(midiOutput.name||'MIDI')+' • teclado enviado para este dispositivo':midiAccess.inputs.size+' entrada(s) • selecione a saída MIDI'}ins.onchange=bindInput;outs.onchange=bindOutput;midiAccess.onstatechange=refresh;refresh()}catch(e){$('ntvi-midi-state').textContent=e.message}}
 function openController(full=false){panel.classList.add('open');document.body.classList.add('ntvi-open');panel.classList.toggle('controller-full',!!full);$('ntvi-fullscreen').textContent=full?'SAIR DA TELA CHEIA':'TELA CHEIA';}
 window.NTopenController=()=>openController(true);
 open.addEventListener('click',()=>openController(false));
 $('ntvi-network-toggle').addEventListener('click',()=>$('ntvi-network').classList.toggle('open'));
 $('ntvi-offer').addEventListener('click',makeOffer);$('ntvi-disconnect').addEventListener('click',disconnectSession);$('ntvi-save-signal').addEventListener('click',saveSignalSetting);
 $('ntvi-copy').addEventListener('click',()=>{const t=$('ntvi-sdp');t.select();if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t.value).then(()=>netState('Código completo copiado')).catch(()=>netState('Selecione e copie o código manualmente'));else netState('Selecione e copie o código manualmente')});
 $('ntvi-scan').addEventListener('click',startQrScan);$('ntvi-stop-scan').addEventListener('click',stopQrScan);
 $('ntvi-manual-toggle').addEventListener('click',()=>{const box=$('ntvi-network');const on=box.classList.toggle('manual-mode');$('ntvi-manual-toggle').textContent=on?'OCULTAR CAMPO MANUAL':'MOSTRAR CAMPO MANUAL'});
 $('ntvi-midi-input').addEventListener('click',enableMidi);
 $('ntvi-audio-enable').addEventListener('click',()=>{if(ensureAudio())status('Áudio ativado neste aparelho. Agora ele pode receber notas MIDI do tablet.');});
 $('ntvi-fullscreen').addEventListener('click',()=>openController(!panel.classList.contains('controller-full')));
 $('ntvi-audio-reset').addEventListener('click',()=>{releaseAll();if(audio){const old=audio;audio=null;master=null;reverbWet=null;chorusWet=null;delayWet=null;old.close().catch(()=>{});}status('Saída de áudio atualizada. Confira no Android se o fone está selecionado como saída de mídia e toque numa tecla para reiniciar o áudio.');});
 $('ntvi-close').addEventListener('click',()=>{releaseAll();stopQrScan();panel.classList.remove('open','controller-full');document.body.classList.remove('ntvi-open')});
 $('ntvi-oct-down').addEventListener('click',()=>{base=Math.max(24,base-12);render()});
 $('ntvi-oct-up').addEventListener('click',()=>{base=Math.min(84,base+12);render()});
 $('ntvi-preset').addEventListener('change',e=>{preset=e.target.value;status('Timbre selecionado: '+e.target.options[e.target.selectedIndex].text)});
 $('ntvi-volume').addEventListener('input',e=>{if(master)master.gain.setTargetAtTime(Number(e.target.value)/100,audio.currentTime,0.015)});
 $('ntvi-reverb').addEventListener('input',e=>{if(reverbWet)reverbWet.gain.setTargetAtTime(Number(e.target.value)/100*0.65,audio.currentTime,0.02)});
 $('ntvi-chorus').addEventListener('input',e=>{if(chorusWet)chorusWet.gain.setTargetAtTime(Number(e.target.value)/100*0.45,audio.currentTime,0.02)});
 $('ntvi-delay').addEventListener('input',e=>{if(delayWet)delayWet.gain.setTargetAtTime(Number(e.target.value)/100*0.4,audio.currentTime,0.02)});
 window.addEventListener('blur',releaseAll);
 if(navigator.mediaDevices&&navigator.mediaDevices.addEventListener)navigator.mediaDevices.addEventListener('devicechange',()=>{if(audio&&audio.state==='running')audio.suspend().then(()=>audio.resume()).catch(()=>{});});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseAll();else if(savedSession()){if(!signalSocket||signalSocket.readyState!==WebSocket.OPEN)resumeSavedSession();else if(sessionRole==='offer'&&peer&&peer.connectionState!=='connected')createReconnectOffer();else if(sessionRole==='answer'&&peer&&peer.connectionState!=='connected')signalSocket.send(JSON.stringify({type:'reconnect-request',code:sessionCode}))}});
 initSignalSetting();render();updateHarmony();setTimeout(resumeSavedSession,500);
})();
</script>
"""
qr_library = Path("app/qrcode.js").read_text(encoding="utf-8")
html = html.replace("</body>", "<script>\n" + qr_library + "\n</script>\n" + js + "\n</body>", 1)
target.write_text(html, encoding="utf-8")
print("Instrumento virtual integrado ao HTML gerado.")
