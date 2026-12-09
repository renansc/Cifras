from pathlib import Path

target = Path("saida/NanotechSoft-Cifras.html")
html = target.read_text(encoding="utf-8")

MARK = "NT_CIFRAS_VIRTUAL_INSTRUMENT_V1"
if MARK in html:
    print("Instrumento virtual já aplicado.")
    raise SystemExit(0)

button_anchor = '<button type="button" id="ntp-midi-open" title="Reproduzir arquivo MIDI">♫ MIDI</button>'
if button_anchor not in html:
    raise SystemExit("ERRO: não encontrei o botão do player MIDI.")
html = html.replace(button_anchor, button_anchor + '\\n  <button type="button" id="ntp-instrument-open" title="Abrir instrumento virtual">♫ INSTRUMENTO</button>', 1)

css = r"""
/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 */
#nt-vi-panel{display:none;position:fixed;inset:0;z-index:1200;background:#07100df2;color:#f2f8f2;font:14px Arial,sans-serif;padding:clamp(10px,3vw,24px);overflow:auto;touch-action:pan-y}
#nt-vi-panel.open{display:flex;align-items:center;justify-content:center}
#nt-vi-panel .ntvi-shell{width:min(100%,1050px);background:linear-gradient(145deg,#1a3023,#0c1711);border:1px solid #62836b;border-radius:16px;padding:clamp(12px,2.5vw,22px);box-shadow:0 20px 70px #000b}
#nt-vi-panel .ntvi-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px}
#nt-vi-panel .ntvi-title{font-weight:800;color:#c4ef9a;font-size:16px;flex:1}
#nt-vi-panel button,#nt-vi-panel select{background:#263b2c;border:1px solid #66836b;color:#f4fff4;border-radius:8px;padding:9px 12px;font-size:12px;font-weight:700}
#nt-vi-panel button{cursor:pointer}
#nt-vi-panel button:active{background:#b8ff56;color:#102013}
#nt-vi-panel .ntvi-controls{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0 16px}
#nt-vi-panel label{display:flex;align-items:center;gap:7px;color:#d7e6d8;font-size:12px}
#nt-vi-panel input[type=range]{accent-color:#b8ff56;width:115px}
#nt-vi-panel .ntvi-octave{display:flex;align-items:center;gap:6px}
#nt-vi-panel .ntvi-octave strong{min-width:42px;text-align:center;color:#c4ef9a}
#nt-vi-panel .ntvi-status{font-size:12px;color:#c5d5c8;min-height:18px;margin:8px 0}
#nt-vi-panel .ntvi-keyboard-wrap{width:100%;overflow-x:auto;padding:8px 2px 12px;touch-action:pan-x}
#nt-vi-panel .ntvi-keyboard{position:relative;display:flex;width:100%;min-width:560px;height:clamp(170px,30vw,245px);user-select:none;-webkit-user-select:none}
#nt-vi-panel .ntvi-white{position:relative;flex:1;background:linear-gradient(180deg,#fff,#dfe6df);border:1px solid #66756a;border-radius:0 0 7px 7px;z-index:1;display:flex;align-items:flex-end;justify-content:center;padding-bottom:9px;color:#26342a;font-size:10px;font-weight:700;touch-action:none}
#nt-vi-panel .ntvi-white.active{background:linear-gradient(180deg,#caff8b,#82c94a)}
#nt-vi-panel .ntvi-black{position:absolute;top:0;height:62%;width:4.45%;margin-left:-2.225%;background:linear-gradient(110deg,#354039,#080d0a 65%);border:1px solid #000;border-radius:0 0 5px 5px;z-index:3;box-shadow:0 4px 5px #0008;touch-action:none}
#nt-vi-panel .ntvi-black.active{background:linear-gradient(110deg,#b8e88c,#527b38)}
#nt-vi-panel .ntvi-black:after{content:"";position:absolute;bottom:5px;left:20%;right:20%;height:3px;border-radius:3px;background:#ffffff35}
#nt-vi-panel .ntvi-foot{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;color:#aebfb1;font-size:11px}
@media(max-width:600px){#nt-vi-panel{padding:7px}#nt-vi-panel .ntvi-shell{padding:10px;border-radius:12px}#nt-vi-panel .ntvi-title{font-size:14px}#nt-vi-panel .ntvi-keyboard{min-width:520px;height:190px}#nt-vi-panel button,#nt-vi-panel select{padding:8px 9px}#nt-vi-panel input[type=range]{width:85px}}
@media print{#nt-vi-panel{display:none!important}}
"""
if "</head>" not in html:
    raise SystemExit("ERRO: não encontrei </head>.")
html = html.replace("</head>", "<style>\\n" + css + "\\n</style>\\n</head>", 1)

panel = r"""
<div id="nt-vi-panel" aria-label="Instrumento virtual">
 <section class="ntvi-shell">
  <div class="ntvi-head"><span class="ntvi-title">♫ INSTRUMENTO VIRTUAL — CIFRAS</span><button type="button" id="ntvi-close">FECHAR ✕</button></div>
  <div class="ntvi-controls">
   <label>TIMBRE
    <select id="ntvi-preset">
     <option value="piano">Piano suave</option>
     <option value="electric">Piano elétrico</option>
     <option value="organ">Órgão</option>
     <option value="synth">Synth</option>
    </select>
   </label>
   <div class="ntvi-octave"><button type="button" id="ntvi-oct-down">− OITAVA</button><strong id="ntvi-oct-label">C3–B4</strong><button type="button" id="ntvi-oct-up">+ OITAVA</button></div>
   <label>VOLUME <input type="range" id="ntvi-volume" min="0" max="100" value="70"></label>
  </div>
  <div class="ntvi-status" id="ntvi-status">Toque nas teclas para ouvir. O áudio é gerado no próprio navegador.</div>
  <div class="ntvi-keyboard-wrap"><div class="ntvi-keyboard" id="ntvi-keyboard" role="group" aria-label="Teclado de duas oitavas"></div></div>
  <div class="ntvi-foot"><span>Teclado sensível ao toque • Polifonia • Sem instalação de sintetizador externo</span><span id="ntvi-note">Nota: —</span></div>
 </section>
</div>
"""
if 'id="nt-vi-panel"' not in html:
    html = html.replace("</body>", panel + "\\n</body>", 1)

js = r"""
<script>
/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 */
(function(){
 const $=id=>document.getElementById(id);
 const panel=$('nt-vi-panel'),open=$('ntp-instrument-open'),keyboard=$('ntvi-keyboard');
 if(!panel||!open||!keyboard)return;
 let audio=null,master=null,base=48,active=new Map(),preset='piano';
 const white=[0,2,4,5,7,9,11,12,14,16,17,19,21,23];
 const black=[1,3,6,8,10,13,15,18,20,22];
 const names=['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'];
 function status(t){$('ntvi-status').textContent=t}
 function noteName(n){return names[n%12]+(Math.floor(n/12)-1)}
 function ensureAudio(){
  if(!audio){
   const AC=window.AudioContext||window.webkitAudioContext;
   if(!AC){status('Este navegador não oferece suporte ao áudio Web Audio.');return false}
   audio=new AC();master=audio.createGain();master.gain.value=Number($('ntvi-volume').value)/100;master.connect(audio.destination);
  }
  if(audio.state==='suspended')audio.resume();
  return true;
 }
 function makeVoice(note){
  const freq=440*Math.pow(2,(note-69)/12),now=audio.currentTime;
  const gain=audio.createGain(),filter=audio.createBiquadFilter();
  filter.type='lowpass';filter.frequency.value=preset==='piano'?5200:preset==='electric'?3800:9000;
  gain.gain.setValueAtTime(0.0001,now);
  const attack=preset==='organ'?0.025:0.012;
  gain.gain.exponentialRampToValueAtTime(preset==='organ'?0.24:0.2,now+attack);
  if(preset==='piano'||preset==='electric')gain.gain.exponentialRampToValueAtTime(0.105,now+0.22);
  filter.connect(gain);gain.connect(master);
  const oscillators=[];
  function osc(type,f,level){
   const o=audio.createOscillator(),g=audio.createGain();o.type=type;o.frequency.value=f;g.gain.value=level;o.connect(g);g.connect(filter);o.start();oscillators.push(o);
  }
  if(preset==='piano'){osc('triangle',freq,0.78);osc('sine',freq*2,0.16);osc('sine',freq*3,0.035)}
  else if(preset==='electric'){osc('sine',freq,0.75);osc('triangle',freq*2,0.22)}
  else if(preset==='organ'){osc('sine',freq,0.65);osc('sine',freq*2,0.24);osc('sine',freq*3,0.11)}
  else{osc('sawtooth',freq,0.65);osc('triangle',freq*0.5,0.2)}
  return {gain,filter,oscillators};
 }
 function down(note,el){
  if(active.has(note))return;
  if(!ensureAudio())return;
  const voice=makeVoice(note);active.set(note,voice);
  if(el)el.classList.add('active');
  $('ntvi-note').textContent='Nota: '+noteName(note);
 }
 function up(note,el){
  const voice=active.get(note);if(!voice)return;
  active.delete(note);if(el)el.classList.remove('active');
  const now=audio.currentTime,g=voice.gain.gain;
  g.cancelScheduledValues(now);g.setValueAtTime(Math.max(g.value,0.0001),now);g.exponentialRampToValueAtTime(0.0001,now+0.16);
  voice.oscillators.forEach(o=>{try{o.stop(now+0.18)}catch(e){}});
 }
 function releaseAll(){for(const [note,voice] of active){up(note,keyboard.querySelector('[data-note="'+note+'"]'))}}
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
 open.addEventListener('click',()=>{panel.classList.add('open');});
 $('ntvi-close').addEventListener('click',()=>{releaseAll();panel.classList.remove('open')});
 $('ntvi-oct-down').addEventListener('click',()=>{base=Math.max(24,base-12);render()});
 $('ntvi-oct-up').addEventListener('click',()=>{base=Math.min(84,base+12);render()});
 $('ntvi-preset').addEventListener('change',e=>{preset=e.target.value;status('Timbre selecionado: '+e.target.options[e.target.selectedIndex].text)});
 $('ntvi-volume').addEventListener('input',e=>{if(master)master.gain.setTargetAtTime(Number(e.target.value)/100,audio.currentTime,0.015)});
 window.addEventListener('blur',releaseAll);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseAll()});
 render();
})();
</script>
"""
html = html.replace("</body>", js + "\\n</body>", 1)
target.write_text(html, encoding="utf-8")
print("Instrumento virtual integrado ao HTML gerado.")
