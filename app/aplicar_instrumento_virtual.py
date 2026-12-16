from pathlib import Path
import re

target = Path("saida/NanotechSoft-Cifras.html")
html = target.read_text(encoding="utf-8")

MARK = "NT_CIFRAS_VIRTUAL_INSTRUMENT_V1"
if MARK in html and "NT_CIFRAS_SIGNAL_RESUME_V3" in html:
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
    midi_at=html.find("/* NT_CIFRAS_MIDI_DESTINATION_V1 */")
    if midi_at>=0:
        midi_start=html.rfind("<script",0,midi_at)
        midi_end=html.find("</script>",midi_at)+len("</script>")
        html=html[:midi_start]+html[midi_end:]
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
#nt-vi-panel .ntvi-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0;min-height:28px}
#ntvi-midi-panel input[type=number]{width:4.5em}
#ntvi-midi-output-port,#ntvi-midi-input-port{max-width:min(60vw,420px)}
#ntvi-midi-panel pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px}
#ntvi-midi-panel #ntvi-midi-log{display:block;margin:5px 0;height:100px}
#ntvi-midi-panel summary{cursor:pointer;padding:5px 0}
#ntvi-midi-panel [aria-pressed=true]{background:#b8ff56;color:#102013}
#nt-vi-panel .ntvi-title{font-weight:800;color:#c4ef9a;font-size:13px;flex:1;white-space:nowrap}
#nt-vi-panel button,#nt-vi-panel select{background:#263b2c;border:1px solid #66836b;color:#f4fff4;border-radius:7px;padding:6px 9px;font-size:11px;font-weight:700}
#nt-vi-panel button{cursor:pointer}
#nt-vi-panel button:active{background:#b8ff56;color:#102013}
#nt-vi-panel .ntvi-controls{display:flex;align-items:center;gap:7px;flex-wrap:nowrap;margin:0;min-height:30px}
#nt-vi-panel label{display:flex;align-items:center;gap:5px;color:#d7e6d8;font-size:10px;white-space:nowrap}
#nt-vi-panel input[type=range]{accent-color:#b8ff56;width:75px}
#nt-vi-panel .ntvi-effects input{width:58px}
#nt-vi-panel .ntvi-octave{display:flex;align-items:center;gap:4px}
#nt-vi-panel .ntvi-transpose{display:inline-flex;align-items:center;flex:none;gap:3px;white-space:nowrap}
#nt-vi-panel .ntvi-transpose[hidden]{display:none}
#nt-vi-panel .ntvi-transpose span{font-size:9px;color:#d7e6d8}
#nt-vi-panel .ntvi-transpose button{min-width:23px;padding-inline:5px}
#nt-vi-panel #ntvi-transpose-reset{font-variant-numeric:tabular-nums;color:#d4ff9d}
#nt-vi-panel .ntvi-transpose-status{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
#nt-vi-panel .ntvi-octave strong{min-width:36px;text-align:center;color:#c4ef9a;font-size:10px}
#nt-vi-panel .ntvi-harmony{flex:1;min-width:105px;color:#d4ff9d;font-size:11px;overflow-wrap:anywhere}
#nt-vi-panel .ntvi-effects{display:flex;align-items:center;gap:12px;min-height:22px}
#nt-vi-panel .ntvi-effects label{display:flex;align-items:center;gap:4px;color:#d7e6d8;font-size:9px;white-space:nowrap}
#nt-vi-panel .ntvi-effects input{accent-color:#b8ff56;width:65px}
#nt-vi-panel .ntvi-status{display:none}
#nt-vi-panel .ntvi-network{display:none;flex-direction:column;gap:5px;padding:6px;background:#0b1710;border:1px solid #55715b;border-radius:8px;max-height:34%;overflow:auto}
#nt-vi-panel .ntvi-network.open{display:flex;position:absolute;inset:var(--ntvi-menu-top,42px) 8px 14px;z-index:30;max-height:none;overflow:auto;background:#0b1710f7;box-shadow:0 8px 28px #000b;padding:10px}
#nt-vi-panel .ntvi-network-row{display:flex;gap:5px;align-items:center;flex-wrap:wrap}
#ntvi-midi-rtp[hidden],#ntvi-midi-panel [hidden]{display:none!important}
#nt-vi-panel .ntvi-midi-section{display:grid;gap:7px;min-width:0}
#nt-vi-panel .ntvi-midi-section h3{margin:0;color:#d4ff9d;font-size:14px}
#nt-vi-panel .ntvi-midi-section p{margin:0;color:#bed1c1;font-size:11px;line-height:1.35}
#nt-vi-panel .ntvi-midi-section label{white-space:normal;max-width:100%;flex-wrap:wrap}
#nt-vi-panel .ntvi-midi-section select{max-width:100%;min-width:0}
#nt-vi-panel .ntvi-midi-view-button[aria-expanded=true]{border-color:#b8ff56;color:#d4ff9d}
#nt-vi-panel .ntvi-network textarea{box-sizing:border-box;width:100%;height:62px;resize:vertical;background:#07100d;color:#dff5df;border:1px solid #66836b;border-radius:6px;padding:6px;font:10px monospace}
#nt-vi-panel .ntvi-network textarea{display:none}
#nt-vi-panel .ntvi-network.manual-mode textarea{display:block}
#nt-vi-panel .ntvi-network small{color:#b9cdbb;font-size:10px}
#ntvi-audio-panel{gap:10px;font-size:12px}
#ntvi-audio-panel small{font-size:12px;line-height:1.4}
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
@media(max-width:600px){#nt-vi-panel .ntvi-shell{padding:5px 5px 3px;gap:2px}#nt-vi-panel .ntvi-title{font-size:11px}#nt-vi-panel .ntvi-head{min-height:25px}#nt-vi-panel .ntvi-controls{gap:4px;min-height:28px;flex-wrap:wrap}#nt-vi-panel .ntvi-harmony{flex:1 1 125px}#nt-vi-panel .ntvi-effects{gap:7px;min-height:19px}#nt-vi-panel .ntvi-effects label{font-size:8px}#nt-vi-panel .ntvi-effects input{width:48px}#nt-vi-panel button,#nt-vi-panel select{padding:5px 6px;font-size:9px}#nt-vi-panel label{font-size:9px;gap:3px}#nt-vi-panel input[type=range]{width:48px}#nt-vi-panel .ntvi-foot{font-size:8px}}
@media(max-height:420px){#nt-vi-panel .ntvi-foot{display:none}#nt-vi-panel .ntvi-head{min-height:22px}#nt-vi-panel .ntvi-controls{min-height:24px}}
#ntvi-synth-panel[hidden],#ntvi-synth-toggle[hidden],#ntvi-seq-panel [hidden],#ntvi-seq-panel[hidden],#ntvi-seq-toggle[hidden]{display:none}
#ntvi-seq-panel{flex:0 1 auto;min-height:0;max-height:52%;overflow:auto;overscroll-behavior:contain;padding:7px 8px;background:#101f16;border:1px solid #55715b;border-radius:8px;display:grid;gap:6px}
#nt-vi-panel #ntvi-seq-panel:not([hidden]) ~ .ntvi-keyboard-wrap{min-height:56px}
#nt-vi-panel .ntvi-head,#nt-vi-panel .ntvi-controls,#nt-vi-panel .ntvi-effects,#ntvi-pads{flex-shrink:0}
#nt-vi-panel .ntvi-quick-strip{display:flex;flex:none;align-items:stretch;gap:4px;min-width:0}
#ntvi-quick-pads{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;flex:1;min-width:0}
#ntvi-quick-pads button{min-width:0;min-height:30px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#ntvi-quick-pads button[aria-pressed=true]{background:#b8ff56;color:#102013}
#ntvi-quick-pads button.ntvi-pad-empty{color:#b3c3b5;border-style:dashed}
#ntvi-quick-edit{flex:none}
#ntvi-quick-panel h3{margin:0;color:#d4ff9d;font-size:14px}
#ntvi-quick-panel p{margin:0;font-size:11px;color:#bed1c1;line-height:1.35}
#ntvi-quick-name{min-width:100px;max-width:100%;background:#172e1c;color:#f2f8f2;border:1px solid #66836b;border-radius:6px;padding:6px;font:inherit}
#ntvi-quick-live{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
#ntvi-pads:not([hidden]){display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}
#ntvi-pads button{min-height:34px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#ntvi-pads button:disabled{opacity:.55}
#ntvi-pads button[aria-pressed=true],#nt-vi-panel #ntvi-live-arp[aria-pressed=true]{background:#b8ff56;color:#102013}
#ntvi-pad-settings{display:grid;gap:4px}
#ntvi-pad-settings select{min-width:0}
#ntvi-seq-panel strong,#ntvi-seq-position{color:#c4ef9a}
#ntvi-seq-panel select{max-width:min(50vw,250px)}
#ntvi-seq-panel .ntvi-seq-options{display:grid;gap:5px}
#ntvi-seq-panel input[type=text],#ntvi-seq-panel input[type=number]{min-width:0;background:#07100d;color:#f4fff4;border:1px solid #66836b;border-radius:6px;padding:6px}
#ntvi-seq-panel input[type=number]{width:6.5ch}
#ntvi-seq-panel input[type=text]{flex:1;font-family:monospace}
#ntvi-seq-record[aria-pressed=true]{background:#b8ff56;color:#102013}
#ntvi-seq-status,#ntvi-seq-position{font-size:11px}
#ntvi-synth-panel{flex:0 1 auto;min-height:0;max-height:50%;overflow:auto;overscroll-behavior:contain;padding:6px 8px;background:#101f16;border:1px solid #55715b;border-radius:8px}
#nt-vi-panel #ntvi-synth-panel:not([hidden]) ~ .ntvi-keyboard-wrap{min-height:56px}
#ntvi-synth-panel form,#ntvi-synth-fields{display:grid;gap:6px}
#ntvi-synth-panel .ntvi-synth-actions{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
#ntvi-synth-presets,#ntvi-synth-name{max-width:100%}
#ntvi-synth-name{width:12ch;padding:5px;background:#07100d;color:#f4fff4;border:1px solid #66836b;border-radius:7px}
#ntvi-synth-fields{grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr))}
#ntvi-synth-fields fieldset{min-width:0;margin:0;padding:5px;border:1px solid #55715b;border-radius:6px}
#ntvi-synth-fields legend{padding:0 3px;color:#c4ef9a;font-size:11px}
#ntvi-synth-fields label{display:grid;grid-template-columns:auto minmax(18px,1fr) auto;min-height:24px;gap:5px}
#ntvi-synth-fields input[type=range]{width:100%;min-width:0;margin:0;touch-action:pan-y}
#ntvi-synth-fields select{grid-column:2/-1;min-width:0}
#ntvi-synth-fields output{text-align:right;min-width:3ch;font-variant-numeric:tabular-nums}
#ntvi-synth-status{color:#c4ef9a;font-size:11px}
@media(max-width:600px){#ntvi-synth-fields{grid-template-columns:repeat(auto-fit,minmax(min(100%,140px),1fr))}}
@media print{#nt-vi-panel{display:none!important}}
"""
if "</head>" not in html:
    raise SystemExit("ERRO: não encontrei </head>.")
fretboard_css = Path("app/contrabaixo.css").read_text(encoding="utf-8")
html = html.replace("</head>", "<style>\n" + css + "\n" + fretboard_css + "\n</style>\n</head>", 1)

panel = r"""
<div id="nt-vi-panel" aria-label="Instrumento virtual">
 <section class="ntvi-shell">
  <div class="ntvi-head"><span class="ntvi-title">♫ CONTROLADOR MIDI — CIFRAS</span><button type="button" id="ntvi-audio-enable">ATIVAR ÁUDIO</button><button type="button" id="ntvi-fullscreen">TELA CHEIA</button><button type="button" id="ntvi-audio-toggle" aria-controls="ntvi-audio-panel" aria-expanded="false">SAÍDA DE ÁUDIO</button><button type="button" id="ntvi-seq-toggle" aria-controls="ntvi-seq-panel" aria-expanded="false" hidden>Sequenciador</button><button type="button" id="ntvi-midi-input-toggle" class="ntvi-midi-view-button" aria-controls="ntvi-midi-panel" aria-expanded="false">ENTRADA MIDI</button><button type="button" id="ntvi-midi-toggle" class="ntvi-midi-view-button" aria-controls="ntvi-midi-panel" aria-expanded="false">SAÍDA MIDI</button><button type="button" id="ntvi-network-toggle">CONEXÃO WI-FI</button><button type="button" id="ntvi-close">FECHAR ✕</button></div>
  <div class="ntvi-controls">
   <label>TIMBRE
    <select id="ntvi-preset">
     <option value="piano">Piano suave</option>
     <option value="grand">Piano de cauda (modelado)</option>
     <option value="rhodes">Piano elétrico Rhodes</option>
     <option value="wurlitzer">Piano elétrico Wurlitzer</option>
     <option value="electric">Piano elétrico clássico</option>
     <option value="bass">Contrabaixo elétrico</option>
     <option value="guitar">Guitarra elétrica</option>
     <option value="drums">Bateria</option>
     <option value="organ">Órgão drawbar</option>
     <option value="strings">Cordas</option>
     <optgroup label="Sopros">
      <option value="flute">Flauta transversal</option>
      <option value="clarinet">Clarinete</option>
      <option value="alto-sax">Saxofone alto</option>
      <option value="trumpet">Trompete</option>
      <option value="trombone">Trombone</option>
     </optgroup>
     <option value="pad">Synth Pad</option>
     <option value="lead">Synth Lead</option>
     <option value="pluck">Pluck</option>
     <option value="synth">Sintetizador editável</option>
    </select>
   </label>
   <button type="button" id="ntvi-live-arp" aria-pressed="false">Arpejador</button>
   <button type="button" id="ntvi-synth-toggle" aria-controls="ntvi-synth-panel" aria-expanded="false" hidden>Editar synth</button>
   <button type="button" id="ntvi-instrument-view" hidden>Mostrar teclas</button>
   <div class="ntvi-neck-scroll" id="ntvi-neck-scroll" aria-label="Navegar pelo braço" hidden>
    <button type="button" id="ntvi-neck-back" aria-label="Casas anteriores">‹</button>
    <button type="button" id="ntvi-neck-next" aria-label="Próximas casas">›</button>
    <button type="button" id="ntvi-neck-invert" aria-label="Inverter cordas" aria-pressed="false" title="Trocar a posição das cordas graves e agudas">Inverter</button>
   </div>
   <div class="ntvi-octave" id="ntvi-octave"><button type="button" id="ntvi-oct-down">− OITAVA</button><strong id="ntvi-oct-label">C3–B4</strong><button type="button" id="ntvi-oct-up">+ OITAVA</button></div>
   <div class="ntvi-transpose" id="ntvi-transpose" role="group" aria-label="Transpor instrumento em semitons"><span>TRANSPOSE</span><button type="button" id="ntvi-transpose-down" aria-label="Descer um semitom">−</button><button type="button" id="ntvi-transpose-reset" aria-label="Zerar transposição" title="Toque para zerar">0</button><button type="button" id="ntvi-transpose-up" aria-label="Subir um semitom">+</button><output id="ntvi-transpose-status" class="ntvi-transpose-status" aria-live="polite"></output></div>
   <label>VOLUME <input type="range" id="ntvi-volume" min="0" max="100" value="70"></label>
   <strong class="ntvi-harmony" id="ntvi-harmony-name" role="status" aria-atomic="true"></strong>
  </div>
  <div id="ntvi-pads" role="group" aria-label="Pads de timbre da cifra" hidden></div>
  <div class="ntvi-effects">
   <label>REVERB <input type="range" id="ntvi-reverb" min="0" max="100" value="22"></label>
   <label>CHORUS <input type="range" id="ntvi-chorus" min="0" max="100" value="12"></label>
   <label>DELAY <input type="range" id="ntvi-delay" min="0" max="100" value="8"></label>
  </div>
  <div class="ntvi-quick-strip" role="group" aria-label="Pads de preset do controlador">
   <div id="ntvi-quick-pads"></div>
   <button type="button" id="ntvi-quick-edit" aria-controls="ntvi-quick-panel" aria-expanded="false">Editar pads</button>
   <output id="ntvi-quick-live" aria-live="polite"></output>
  </div>
  <section class="ntvi-network" id="ntvi-quick-panel" aria-label="Editar pads de preset">
   <h3>Presets do controlador</h3>
   <p>Ajuste o timbre e os efeitos no controlador e salve no pad. Esses presets ficam neste navegador e valem em qualquer música.</p>
   <div class="ntvi-network-row"><label>PAD <select id="ntvi-quick-slot"><option value="0">Pad 1 (programa 0)</option><option value="1">Pad 2 (programa 1)</option><option value="2">Pad 3 (programa 2)</option><option value="3">Pad 4 (programa 3)</option></select></label>
   <label>NOME <input id="ntvi-quick-name" maxlength="22" placeholder="Ex.: Piano com reverb" autocomplete="off"></label></div>
   <div class="ntvi-network-row"><button type="button" id="ntvi-quick-save">Salvar som atual</button><button type="button" id="ntvi-quick-close">Fechar</button></div>
   <small id="ntvi-quick-current"></small>
   <p>Para chamar pelo tablet, use os pads em MIDI externo com os programas 0, 1, 2 e 3.</p>
   <small id="ntvi-quick-edit-status" role="status"></small>
  </section>
  <div class="ntvi-network" id="ntvi-network"><div class="ntvi-net-state" id="ntvi-net-state">Sem conexão • Wi-Fi local ponto a ponto</div><div class="ntvi-network-row"><label>ENDEREÇO DO SERVIÇO LOCAL <input id="ntvi-signal-url" type="url" value="wss://192.168.200.10:8766" style="min-width:210px;width:260px"></label><button type="button" id="ntvi-save-signal">SALVAR ENDEREÇO</button><button type="button" id="ntvi-offer">GERAR QR DE CONEXÃO</button><button type="button" id="ntvi-disconnect">DESCONECTAR</button></div><small>O endereço salvo fica neste aparelho. A conexão tenta se recuperar ao voltar à página; use DESCONECTAR em qualquer aparelho para encerrar nos dois.</small><div class="ntvi-codebox"><span> CÓDIGO DA SESSÃO </span><strong id="ntvi-session-code">------</strong><small>Leia o QR no pareamento inicial. Depois, a sessão salva pode ser retomada sem ler outro QR.</small></div><div class="ntvi-qr-area"><div id="ntvi-qr" aria-label="QR Code de pareamento"></div><video id="ntvi-qr-video" playsinline muted></video></div><div class="ntvi-network-row"><button type="button" id="ntvi-scan">LER QR CODE</button><button type="button" id="ntvi-stop-scan">PARAR CÂMERA</button><button type="button" id="ntvi-manual-toggle">MOSTRAR CAMPO MANUAL</button><button type="button" id="ntvi-copy">COPIAR CÓDIGO COMPLETO</button></div><textarea id="ntvi-sdp" spellcheck="false" placeholder="Alternativa: cole aqui o código completo recebido..."></textarea></div>
  <section class="ntvi-network" id="ntvi-audio-panel" aria-label="Saída de áudio">
   <div class="ntvi-network-row">
    <label for="ntvi-audio-route">Rota do som</label>
    <select id="ntvi-audio-route"><option value="direct">Áudio direto</option><option value="media">Saída de mídia</option><option value="files">Compatibilidade com fone</option></select>
    <button type="button" id="ntvi-audio-test">TESTAR SOM</button>
    <button type="button" id="ntvi-audio-file-test">TESTAR ARQUIVO</button>
    <button type="button" id="ntvi-audio-reset">REINICIAR ÁUDIO</button>
   </div>
   <small>Conecte o fone e compare os testes. Testar som usa a rota escolhida para o instrumento. Testar arquivo toca três notas no player comum do navegador. O aparelho escolhe por onde o áudio sai.</small>
   <small id="ntvi-audio-files-help" hidden>Modo com até 12 notas simultâneas. Reverb, chorus e delay ficam disponíveis em Áudio direto e Saída de mídia.</small>
   <div class="ntvi-net-state" id="ntvi-audio-status" role="status"></div>
  </section>
  <section id="ntvi-synth-panel" aria-label="Editor de sintetizador" hidden>
   <form aria-label="Timbres do sintetizador">
    <div class="ntvi-synth-actions">
     <label>Timbre <select id="ntvi-synth-presets"></select></label>
     <label>Nome <input id="ntvi-synth-name" type="text" maxlength="48" autocomplete="off"></label>
     <button type="submit">Salvar timbre</button>
     <button type="button" id="ntvi-synth-delete" disabled>Excluir</button>
     <button type="button" id="ntvi-synth-preview">Ouvir Dó</button>
     <small id="ntvi-synth-status" role="status"></small>
    </div>
    <div id="ntvi-synth-fields"></div>
   </form>
  </section>
  <section id="ntvi-seq-panel" aria-label="Timbres da cifra e sequenciador" hidden>
   <strong id="ntvi-seq-song"></strong>
   <div id="ntvi-pad-settings"></div>
   <div class="ntvi-network-row">
    <label>Timbre ao abrir <select id="ntvi-seq-openingTone"></select></label>
   </div>
   <div class="ntvi-network-row">
    <label>BPM <input type="number" id="ntvi-seq-bpm" min="35" max="240" value="110"></label>
    <label>Divisão <select id="ntvi-seq-division"><option value="1">Semínimas</option><option value="2">Colcheias</option><option value="4">Semicolcheias</option></select></label>
    <label>Ordem <select id="ntvi-seq-direction"><option value="up">Crescente</option><option value="down">Decrescente</option><option value="bounce">Sobe e desce</option></select></label>
   </div>
   <details><summary>Sequência de notas</summary>
   <div class="ntvi-network-row">
    <label>Timbre da sequência <select id="ntvi-seq-sequenceTone"></select></label>
    <label>Modo <select id="ntvi-seq-mode"><option value="steps">Sequência</option><option value="arp">Arpejador</option></select></label>
    <button type="button" id="ntvi-seq-play">Tocar</button>
    <output id="ntvi-seq-position" aria-live="off"></output>
   </div>
   <div class="ntvi-seq-options" id="ntvi-seq-step-options">
    <label>Notas <input type="text" id="ntvi-seq-steps" placeholder="C4 E4 G4 -" maxlength="280" autocomplete="off" spellcheck="false"></label>
    <div class="ntvi-network-row">
     <button type="button" id="ntvi-seq-record" aria-pressed="false">Gravar pelas teclas</button>
     <button type="button" id="ntvi-seq-rest">Adicionar pausa</button>
     <label><input type="checkbox" id="ntvi-seq-repeat"> Repetir</label>
    </div>
   </div>
   </details>
   <small id="ntvi-seq-status" role="status"></small>
  </section>
  <!-- NT_CIFRAS_MIDI_PANEL -->
  <div class="ntvi-status" id="ntvi-status">Toque nas teclas para ouvir. Se usar fone Bluetooth, selecione-o como saída de mídia no Android.</div>
  <div class="ntvi-keyboard-wrap"><div class="ntvi-keyboard" id="ntvi-keyboard" role="group" aria-label="Teclado de duas oitavas"></div></div>
  <div class="ntvi-foot"><span>Teclado sensível ao toque • Polifonia</span><span id="ntvi-note">Nota: —</span></div>
 </section>
</div>
"""
panel = panel.replace("<!-- NT_CIFRAS_MIDI_PANEL -->",Path("app/midi-saida.html").read_text(encoding="utf-8"))
if 'id="nt-vi-panel"' not in html:
    html = html.replace("</body>", panel + "\n</body>", 1)

js = r"""
<script>
/* NT_CIFRAS_VIRTUAL_INSTRUMENT_V1 */
/* NT_CIFRAS_HARMONY_V2 — acordes ativos */
/* NT_CIFRAS_ELECTRIC_BASS_V1 */
/* NT_CIFRAS_BASS_FRETBOARD_V1 */
(function(){
 const $=id=>document.getElementById(id);
 const panel=$('nt-vi-panel'),open=$('ntp-instrument-open'),keyboard=$('ntvi-keyboard');
 if(!panel||!open||!keyboard)return;
 let audio=null,master=null,reverbWet=null,chorusWet=null,delayWet=null,base=48,transpose=0,active=new Map(),midiHeld=new Map(),preset='piano',pendingRelayAck=null;
 let voices=null;
 let audioOutput=null,mediaDestination=null,mediaPlayer=null,mediaPlayback=null,probe=null;
 let fileProbe=null,fileProbeUrl='',instrumentProbe=null,audioTestRun=0;
 const audioRouteKey='cifras-saida-de-audio';
 const audioRoute=$('ntvi-audio-route');
 const synthPanel=$('ntvi-synth-panel'), synthToggle=$('ntvi-synth-toggle');
 let synthWarmup=0, synthPreviewTimer=0;
 const seqPanel=$('ntvi-seq-panel'),seqToggle=$('ntvi-seq-toggle'),presetSelect=$('ntvi-preset');
 const instruments=[...presetSelect.options].filter(option=>option.value!=='synth');
 const quickStorage='cifras-pads-controlador-v1';
 const quickFx=['volume','reverb','chorus','delay'];
 const quickPanel=$('ntvi-quick-panel'),quickEdit=$('ntvi-quick-edit'),quickSlot=$('ntvi-quick-slot');
 let quickPresets=Array(4).fill(null),quickActive=-1,quickEverApplied=false;
 try{
  const saved=JSON.parse(localStorage.getItem(quickStorage)||'null');
  if(Array.isArray(saved))quickPresets=quickPresets.map((_,i)=>{
   const value=saved[i];
   if(!value||typeof value.name!=='string'||![...presetSelect.options].some(option=>option.value===value.tone))return null;
   if(!value.effects||!quickFx.every(k=>Number.isFinite(value.effects[k])&&value.effects[k]>=0&&value.effects[k]<=100))return null;
   return {name:value.name.trim().slice(0,22)||'Pad '+(i+1),tone:value.tone,
    effects:Object.fromEntries(quickFx.map(k=>[k,value.effects[k]])),
    patch:value.tone==='synth'?ntSynthPatch(value.patch):null};
  });
 }catch{}
 let controllerSong=null,standaloneTone='piano';
 try{
  const saved=localStorage.getItem('cifras-timbre-controlador-v1');
  if([...presetSelect.options].some(option=>option.value===saved))standaloneTone=saved;
 }catch{}
 const synth=ntCreateSynthEditor({
  panel:synthPanel,onPatch:applySynthPatch,preview:previewSynth,onPresets:()=>sequence.refreshTones()
 });
 const sequence=ntCreateSongSequencer({
  panel:seqPanel,padBar:$('ntvi-pads'),arpButton:$('ntvi-live-arp'),releaseKeys:releaseAll,
  playArpNote,tones:()=>[...instruments.map(option=>({id:'inst:'+option.value,name:option.textContent})),...synth.tones()],
  onTone:applySongTone,playNote:playSequenceNote,onStart:prepareSequence,highlight:drawNote,noteName
 });
 window.ntSongSynthBackup=sequence.backup;
 window.ntRestoreSongSynth=raw=>sequence.restore(raw);
 window.ntSynthBackup=synth.backup;
 window.ntRestoreSynth=synth.restore;
 const fileInstrument=ntCreateFileInstrument({
  volume:()=>Number($('ntvi-volume').value)/100,
  synthSettings:synth.patch,
  onError:error=>setAudioMessage(error.name==='NotAllowedError'
   ?'Toque em Testar som para liberar a reprodução neste navegador.'
   :'O navegador não conseguiu reproduzir o timbre por arquivos.')
 });
 audioRoute.querySelector('[value="files"]').disabled=!fileInstrument.supported;
 try{
  const saved=localStorage.getItem(audioRouteKey);
  if(saved==='media'||(saved==='files'&&fileInstrument.supported))audioRoute.value=saved;
 }catch{}
 let lastAudioRoute=audioRoute.value;
 const octaveBases={keyboard:48,bass:24,guitar:36,drums:36};
 const fretboards={
  bass:{title:'Braço do contrabaixo, cinco cordas e 20 casas',lastFret:20,strings:[
   {name:'Sol',note:43,width:1.5},
   {name:'Ré',note:38,width:2},
   {name:'Lá',note:33,width:2.6},
   {name:'Mi',note:28,width:3.2},
   {name:'Si',note:23,width:3.8}
  ]},
  guitar:{title:'Braço da guitarra, seis cordas e 22 casas',lastFret:22,strings:[
   {name:'Mi agudo',note:64,width:1.2},
   {name:'Si',note:59,width:1.5},
   {name:'Sol',note:55,width:1.8},
   {name:'Ré',note:50,width:2.2},
   {name:'Lá',note:45,width:2.7},
   {name:'Mi grave',note:40,width:3.2}
  ]}
 };
 const fretMarkers=new Set([3,5,7,9,12,15,17,19,21]);
 const keyboardWrap=keyboard.parentElement;
 const instrumentViews={bass:'surface',guitar:'surface',drums:'surface'};
 const orientationKey='cifras-ordem-das-cordas';
 let inverted=false;
 try{inverted=localStorage.getItem(orientationKey)==='grave-acima'}catch(_){}
 let peer=null,dataChannel=null,sessionCode="",qrStream=null,qrScanTimer=null,signalSocket=null,signalUrl="",sessionRole="",reconnectTimer=null,reconnectDelay=1000,renegotiating=false,intentionalDisconnect=false;
 const DEFAULT_SIGNAL_URL='wss://192.168.200.10:8766',SESSION_KEY='cifras-midi-session-v1',CLIENT_KEY='cifras-midi-client-v1',SIGNAL_KEY='cifras-midi-signal-url-v1';
 let clientId=localStorage.getItem(CLIENT_KEY);if(!clientId){clientId=crypto.randomUUID?crypto.randomUUID():String(Date.now())+Math.random().toString(36).slice(2);localStorage.setItem(CLIENT_KEY,clientId)}
 const white=[0,2,4,5,7,9,11,12,14,16,17,19,21,23];
 const black=[1,3,6,8,10,13,15,18,20,22];
 const names=['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'];
 function status(t){$('ntvi-status').textContent=t}
 function noteName(n){return names[(n%12+12)%12]+(Math.floor(n/12)-1)}
 function playPitch(note){return note+(preset==='drums'?0:transpose)}
 const transposeLimit=12;
 function changeTranspose(next){
  const value=Math.max(-transposeLimit,Math.min(transposeLimit,next));
  if(preset==='drums'||value===transpose)return;
  const scrollLeft=keyboardWrap.scrollLeft;
  transpose=value;
  render();
  keyboardWrap.scrollLeft=scrollLeft;
  $('ntvi-transpose-status').textContent='Transposição: '+(value>0?'+':'')+value+' semitons.';
 }
 const harmonyPitchNames=['Dó','Dó♯','Ré','Ré♯','Mi','Fá','Fá♯','Sol','Sol♯','Lá','Lá♯','Si'];
 const chordShapes=[
  {tones:[0,4,7],symbol:'maior'},{tones:[0,3,7],symbol:'menor'},
  {tones:[0,3,6],symbol:'dim'},{tones:[0,4,8],symbol:'aum'},
  {tones:[0,2,7],symbol:'sus2'},{tones:[0,5,7],symbol:'sus4'},
  {tones:[0,4,7,10],symbol:'7'},{tones:[0,4,7,11],symbol:'maj7'},
  {tones:[0,3,7,10],symbol:'m7'},{tones:[0,3,6,10],symbol:'m7♭5'},
  {tones:[0,3,6,9],symbol:'dim7'},{tones:[0,3,7,11],symbol:'m(maj7)'},
  {tones:[0,4,7,9],symbol:'6'},{tones:[0,3,7,9],symbol:'m6'},
  {tones:[0,2,4,7],symbol:'add9'},{tones:[0,2,4,7,10],symbol:'9'},
  {tones:[0,2,4,7,11],symbol:'maj9'},{tones:[0,2,3,7,10],symbol:'m9'},
  {tones:[0,2,4,5,7,10],symbol:'11'},
  {tones:[0,2,4,5,7,9,10],symbol:'13'},
  {tones:[0,2,4,5,7,9,11],symbol:'maj13'}
 ];
 function harmonyPitch(pc){return harmonyPitchNames[(pc+12)%12]}
 function chordMatches(pcs){
  const found=[];
  for(let root=0;root<12;root++){
   const offsets=pcs.map(pc=>(pc-root+12)%12).sort((a,b)=>a-b);
   for(const shape of chordShapes){
    const exact=offsets.length===shape.tones.length&&offsets.every((n,i)=>n===shape.tones[i]);
    const partial=!exact&&pcs.length>=3&&(offsets.includes(3)||offsets.includes(4))&&offsets.every(n=>shape.tones.includes(n));
    if(exact||partial)found.push({root,shape,exact});
   }
  }
  found.sort((a,b)=>Number(b.exact)-Number(a.exact)||a.shape.tones.length-b.shape.tones.length);return found;
 }
 function updateHarmony(){
  const display=$('ntvi-harmony-name');
  if(preset==='drums'){display.textContent='';return}
  const notes=[...active.keys(),...midiHeld.values()].sort((a,b)=>a-b);
  const pitches=[...new Set(notes.map(note=>note%12))];
  const [bass,second]=pitches;
  let chord='';
  if(pitches.length===2){
   const third=(second-bass+12)%12;
   if(third===3||third===4){
    chord=harmonyPitch(bass)+(third===4?' maior':' menor')+' (provável)';
   }
  }else if(pitches.length>=3){
   const matches=chordMatches(pitches);
   if(matches.length){
    const exact=matches[0].exact;
    const names=matches.filter(match=>match.exact===exact).slice(0,2).map(({root,shape})=>{
     const inversion=bass===root?'':'/'+harmonyPitch(bass);
     return harmonyPitch(root)+' '+shape.symbol+inversion;
    });
    chord=names.join(' / ')+(exact?'':' (incompleto)');
   }
  }
  if(display.textContent!==chord)display.textContent=chord;
 }
 function setAudioMessage(message){
  $('ntvi-audio-status').textContent=message;
 }
 function stopAudioProbe(){
  audioTestRun++;
  instrumentProbe?.stop();
  instrumentProbe=null;
  if(fileProbe){
   fileProbe.pause();
   fileProbe=null;
  }
  if(probe){
   probe.stop();
   probe.disconnect();
   probe=null;
  }
 }
 function clearMediaOutput(){
  if(!mediaDestination)return;
  audioOutput.disconnect(mediaDestination);
  mediaPlayer.pause();
  mediaPlayer.srcObject=null;
  mediaDestination.stream.getTracks().forEach(track=>track.stop());
  mediaDestination=null;
  mediaPlayer=null;
  mediaPlayback=null;
 }
 function saveAudioRoute(){
  try{localStorage.setItem(audioRouteKey,audioRoute.value);}catch{}
 }
 function useDirectAudio(){
  if(mediaDestination){
   clearMediaOutput();
   audioOutput.connect(audio.destination);
  }
 }
 function mediaUnavailable(message){
  useDirectAudio();
  audioRoute.value='direct';
  saveAudioRoute();
  setAudioMessage(message);
 }
 function useMediaAudio(){
  if(mediaDestination)return;
  if(!audio.createMediaStreamDestination||!('srcObject' in HTMLMediaElement.prototype)){
   mediaUnavailable('O navegador deste aparelho oferece áudio direto.');
   return;
  }
  mediaDestination=audio.createMediaStreamDestination();
  audioOutput.disconnect(audio.destination);
  audioOutput.connect(mediaDestination);
  const player=new Audio();
  mediaPlayer=player;
  player.srcObject=mediaDestination.stream;
  mediaPlayback=player.play().catch(()=>{
   if(mediaPlayer===player)mediaUnavailable('O navegador bloqueou a saída de mídia. Áudio direto retomado.');
  });
 }
 function resetAudio(){
  stopAudioProbe();
  releaseAll();
  if(!audio)return;
  clearMediaOutput();
  audio.close().catch(()=>{});
  audio=master=reverbWet=chorusWet=delayWet=audioOutput=voices=null;
 }
 function createAudioTestFile(){
  const sampleRate=24000;
  const baseTime=0.18,noteTime=0.25,step=0.31;
  const frequencies=[392,523.25,659.25];
  const sampleCount=Math.ceil((baseTime+step*frequencies.length)*sampleRate);
  const samples=new Float32Array(sampleCount);
  frequencies.forEach((frequency,note)=>{
   const start=Math.round((baseTime+note*step)*sampleRate);
   for(let i=0;i<noteTime*sampleRate;i++){
    const time=i/sampleRate;
    const envelope=Math.min(1,time/.02,(noteTime-time)/.045);
    const wave=Math.sin(2*Math.PI*frequency*time);
    samples[start+i]=wave*envelope*0.14;
   }
  });
  return URL.createObjectURL(ntWavFile(samples,sampleRate));
 }
 function testAudioFile(){
  resetAudio();
  if(!fileProbeUrl)fileProbeUrl=createAudioTestFile();
  const player=new Audio(fileProbeUrl);
  fileProbe=player;
  setAudioMessage('Iniciando teste de arquivo…');
  player.onended=()=>{if(fileProbe===player)fileProbe=null;};
  player.play().then(()=>{
   if(fileProbe===player)setAudioMessage('Teste de arquivo · três notas. Confira se o som saiu pelo fone.');
  }).catch(()=>{
   if(fileProbe!==player)return;
   fileProbe=null;
   setAudioMessage('O navegador não conseguiu reproduzir o arquivo de teste.');
  });
 }
 async function testAudio(){
  stopAudioProbe();
  const run=audioTestRun;
  setAudioMessage('');
  if(audioRoute.value==='files'){
   const notes=preset==='drums'?[36,38]:preset==='bass'?[28,33]:preset==='guitar'?[40,45]:[60,64];
   for(const note of notes){
    const voice=fileInstrument.play(preset,note,90);
    instrumentProbe=voice;
    if(!await voice.ready||run!==audioTestRun)return;
    setAudioMessage('Teste de som · Compatibilidade com fone');
    await new Promise(resolve=>setTimeout(resolve,245));
    if(run!==audioTestRun)return;
    voice.stop();
   }
   instrumentProbe=null;
   return;
  }
  if(!ensureAudio())return;
  if(mediaPlayback)await mediaPlayback;
  if(run!==audioTestRun)return;
  const time=audio.currentTime;
  const tone=audio.createOscillator(),level=audio.createGain();
  const volume=Number($('ntvi-volume').value)/100*0.14;
  const route=audioRoute.selectedOptions[0].textContent;
  tone.frequency.setValueAtTime(523.25,time);
  tone.frequency.setValueAtTime(659.25,time+0.22);
  level.gain.setValueAtTime(0,time);
  level.gain.linearRampToValueAtTime(volume,time+0.02);
  level.gain.linearRampToValueAtTime(0,time+0.18);
  level.gain.setValueAtTime(0,time+0.22);
  level.gain.linearRampToValueAtTime(volume,time+0.24);
  level.gain.linearRampToValueAtTime(0,time+0.42);
  tone.connect(level);
  level.connect(audioOutput);
  tone.onended=()=>{
   tone.disconnect();
   level.disconnect();
   if(probe===tone)probe=null;
  };
  probe=tone;
  tone.start(time);
  tone.stop(time+0.43);
  if(!$('ntvi-audio-status').textContent)setAudioMessage(volume>0?'Teste de som · '+route:'Aumente o volume do instrumento para ouvir o teste.');
 }
 function ensureAudio(){
  if(fileProbe||audioRoute.value==='files')return false;
  if(!audio){
   const AC=window.AudioContext||window.webkitAudioContext;
   if(!AC){setAudioMessage('Este navegador não oferece suporte ao áudio Web Audio.');return false}
   audio=new AC();master=audio.createGain();master.gain.value=Number($('ntvi-volume').value)/100;
   voices=ntCreateInstrumentVoices(audio,master);
   audioOutput=audio.createGain();
   audioOutput.connect(audio.destination);
   if(audioRoute.value==='media')useMediaAudio();
   const dry=audio.createGain();dry.gain.value=1;master.connect(dry);dry.connect(audioOutput);
   const convolver=audio.createConvolver(),irLength=Math.floor(audio.sampleRate*2.1),ir=audio.createBuffer(2,irLength,audio.sampleRate);
   for(let ch=0;ch<2;ch++){const data=ir.getChannelData(ch);for(let i=0;i<irLength;i++){const fade=Math.pow(1-i/irLength,2.7);data[i]=(Math.random()*2-1)*fade;}}
   convolver.buffer=ir;reverbWet=audio.createGain();reverbWet.gain.value=0.22;master.connect(convolver);convolver.connect(reverbWet);reverbWet.connect(audioOutput);
   const chorusDelay=audio.createDelay(0.06);chorusDelay.delayTime.value=0.018;chorusWet=audio.createGain();chorusWet.gain.value=0.12;
   const lfo=audio.createOscillator(),depth=audio.createGain();lfo.frequency.value=0.75;depth.gain.value=0.006;lfo.connect(depth);depth.connect(chorusDelay.delayTime);lfo.start();master.connect(chorusDelay);chorusDelay.connect(chorusWet);chorusWet.connect(audioOutput);
   const echo=audio.createDelay(1);echo.delayTime.value=0.28;const feedback=audio.createGain();feedback.gain.value=0.22;delayWet=audio.createGain();delayWet.gain.value=0.08;master.connect(echo);echo.connect(feedback);feedback.connect(echo);echo.connect(delayWet);delayWet.connect(audioOutput);
   if(quickEverApplied)quickFx.forEach(key=>$('ntvi-'+key).dispatchEvent(new Event('input')));
  }
  if(audio.state!=='running'){
   const context=audio;
   context.resume().catch(()=>{if(audio===context)setAudioMessage('Toque em Testar som para ativar a reprodução neste navegador.');});
  }
  return true;
 }
 const midi=ntCreateMidiDestination({
  stopPlaying:releaseAll, forwardInput:forwardInputMidi, sendNetwork,
  isPercussion:()=>preset==='drums',
  networkReady:()=>dataChannel?.readyState==='open', showNetwork:()=>showNetworkPanel(true),
  playTest:(notes,playing)=>notes.forEach(note=>{
   if(playing)down(note,'test',100);
   else up(note,'test');
  })
 });
 function drawNote(note,on){
  for(const key of keyboard.querySelectorAll('[data-note="'+note+'"]'))key.classList.toggle('active',on);
  updateHarmony();
 }
 function isManual(source){return typeof source==='number'||typeof source==='symbol'}
 function isSequenceInput(source){return isManual(source)||/^(entrada|lan):/.test(source)}
 function makeVoice(tone,note,velocity,patch){
  try{
   if(audioRoute.value==='files')return fileProbe?null:fileInstrument.play(tone,note,velocity,patch);
   if(ensureAudio())return voices.play(tone,note,velocity,patch);
  }catch(error){status('Áudio interno: '+error.message)}
  return null;
 }
 function sequenceVoice(key){
  if(!key)return {tone:preset,patch:preset==='synth'?synth.patch():undefined};
  const patch=synth.patchFor(key);
  if(patch)return {tone:'synth',patch};
  const option=instruments.find(option=>'inst:'+option.value===key);
  return {tone:option?.value||'piano',patch:undefined};
 }
 function prepareSequence(key,notes){
  releaseAll();
  stopAudioProbe();
  const {tone,patch}=sequenceVoice(key);
  if(audioRoute.value==='files')void fileInstrument.prepare(tone,notes,patch);
  else ensureAudio();
 }
 function playSequenceNote(note,key,velocity=92){
  const {tone,patch}=sequenceVoice(key);
  const voice=makeVoice(tone,note,velocity,patch);
  return immediate=>{
   if(voice?.releaseTimed)voice.releaseTimed(immediate);
   else releaseAudioVoice(voice);
  };
 }
 function playArpNote(note,inputs){
  const velocity=Math.max(...inputs.map(input=>input.velocity));
  const send=inputs.some(input=>isManual(input.source));
  const release=inputs.some(input=>input.sound)?playSequenceNote(note,'',velocity):null;
  if(send)midi.send(0x90,note,velocity);
  return immediate=>{
   if(send)midi.send(0x80,note,0);
   release?.(immediate);
  };
 }
 function down(note,source,velocity,sound=midi.monitor()){
  if(!Number.isInteger(note)||note<0||note>127)return;
  if(isSequenceInput(source)&&sequence.key(note,source,true,velocity,sound))return;
  const pad=preset==='drums'?ntDrumPads.get(note):null;
  if(preset==='drums'&&!pad)return;
  let held=active.get(note);
  if(!held){
   held={voice:null,sources:new Set()};
   active.set(note,held);
  }
  if(held.sources.has(source))return;
  if(sound&&!held.voice)held.voice=makeVoice(preset,note,velocity,preset==='synth'?synth.patch():undefined);
  if(isManual(source)&&![...held.sources].some(isManual)){
   midi.send(0x90,note,velocity);
  }
  held.sources.add(source);
  drawNote(note,true);
  $('ntvi-note').textContent=pad?'Peça: '+pad.name:'Nota: '+noteName(note);
 }
 function up(note,source){
  if(isSequenceInput(source)&&sequence.key(note,source,false))return;
  const held=active.get(note);
  if(!held||!held.sources.delete(source))return;
  if(isManual(source)&&![...held.sources].some(isManual)){
   midi.send(0x80,note,0);
  }
  if(!held.sources.size)releaseVoice(note,held.voice);
 }
 function releaseVoice(note,voice){
  active.delete(note);
  drawNote(note,false);
  releaseAudioVoice(voice);
 }
 function releaseAudioVoice(voice){
  if(!voice||voice.oneShot)return;
  if(voice.releaseFile){voice.releaseFile();return}
  if(voice.releaseSynth){voice.releaseSynth();return}
  const now=audio.currentTime,g=voice.gain.gain,release=voice.release;
  g.cancelScheduledValues(now);
  g.setValueAtTime(Math.max(g.value,0.0001),now);
  g.exponentialRampToValueAtTime(0.0001,now+release);
  voice.oscillators.forEach(o=>{try{o.stop(now+release+0.02)}catch(e){}});
 }
 function releaseAll(panic=false){
  sequence.stop();
  midi.stop(panic===true);
  voices?.stopPercussion();
  fileInstrument.stopAll();
  midiHeld.clear();
  for(const [note,held] of active)releaseVoice(note,held.voice);
  updateHarmony();
 }
 function renderFretboard(board){
  const {strings,lastFret}=board;
  const order=strings.map((string,index)=>({...string,number:index+1}));
  if(inverted)order.reverse();
  keyboard.style.setProperty('--fret-count',lastFret+1);
  keyboard.style.setProperty('--string-count',strings.length);
  const heading=document.createElement('span');
  heading.className='ntvi-fret-label ntvi-string-label';
  heading.textContent='Corda';
  keyboard.appendChild(heading);
  for(let fret=0;fret<=lastFret;fret++){
   const label=document.createElement('span');
   label.className='ntvi-fret-label';
   label.textContent=fret===0?'Solta':String(fret);
   if(fretMarkers.has(fret))label.dataset.marker='';
   keyboard.appendChild(label);
  }
  order.forEach((string,row)=>{
   const label=document.createElement('span');
   label.className='ntvi-string-label';
   label.textContent=noteName(playPitch(string.note));
   keyboard.appendChild(label);
   for(let fret=0;fret<=lastFret;fret++){
    const note=playPitch(string.note+fret);
    const button=document.createElement('button');
    const description='Corda '+string.name+', '+(fret===0?'solta':'casa '+fret)+', '+noteName(note);
    button.type='button';
    button.className='ntvi-fret';
    button.dataset.string=string.number;
    button.dataset.row=row+1;
    button.dataset.fret=fret;
    button.dataset.note=note;
    button.tabIndex=string.number===strings.length&&fret===0?0:-1;
    button.style.setProperty('--string-width',string.width+'px');
    button.setAttribute('aria-label',description);
    button.title=description;
    keyboard.appendChild(button);
    wire(button,note);
   }
  });
 }
 function renderDrumPads(){
  for(const [note,pad] of ntDrumPads){
   const button=document.createElement('button');
   const label=document.createElement('span');
   const midiNumber=document.createElement('small');
   button.type='button';
   button.className='ntvi-drum-pad';
   button.dataset.note=note;
   button.dataset.kind=pad.kind;
   label.textContent=pad.name;
   midiNumber.textContent='MIDI '+note;
   button.append(label,midiNumber);
   keyboard.appendChild(button);
   wire(button,note);
  }
 }
 function applySynthPatch(patch){
  if(preset!=='synth')return;
  for(const held of active.values())held.voice?.updateSynth?.(patch);
  clearTimeout(synthWarmup);
  if(audioRoute.value==='files')synthWarmup=setTimeout(prepareFileInstrument,160);
 }
 function previewSynth(){
  const note=60,source='synth-preview';
  clearTimeout(synthPreviewTimer);
  up(note,source);
  stopAudioProbe();
  down(note,source,100,true);
  synthPreviewTimer=setTimeout(()=>up(note,source),680);
 }
 function prepareFileInstrument(){
  if(audioRoute.value!=='files')return;
  const pads=preset==='drums';
  const notes=pads?[...ntDrumPads.keys()]:[...keyboard.querySelectorAll('[data-note]')].map(key=>Number(key.dataset.note));
  void fileInstrument.prepare(preset,notes);
 }
 function updateAudioControls(){
  const files=audioRoute.value==='files';
  $('ntvi-audio-files-help').hidden=!files;
  for(const id of ['ntvi-reverb','ntvi-chorus','ntvi-delay'])$(id).disabled=files;
 }
 function render(){
  releaseAll();
  const board=fretboards[preset];
  const isDrums=preset==='drums';
  const showSurface=instrumentViews[preset]==='surface';
  const neck=Boolean(board)&&showSurface;
  const pads=isDrums&&showSurface;
  keyboard.replaceChildren();
  keyboard.classList.toggle('ntvi-fretboard',neck);
  keyboard.classList.toggle('ntvi-drum-pads',pads);
  keyboardWrap.classList.toggle('ntvi-fretboard-viewport',neck||pads);
  keyboardWrap.scrollLeft=0;
  panel.classList.toggle('ntvi-bass-neck',neck||pads);
  keyboard.setAttribute('aria-label',neck?board.title:pads?'Peças da bateria':'Teclado de duas oitavas');
  $('ntvi-octave').hidden=neck||isDrums;
  $('ntvi-transpose').hidden=isDrums;
  $('ntvi-transpose-down').disabled=transpose===-transposeLimit;
  $('ntvi-transpose-up').disabled=transpose===transposeLimit;
  $('ntvi-transpose-reset').textContent=(transpose>0?'+':'')+transpose;
  $('ntvi-harmony-name').hidden=isDrums;
  $('ntvi-neck-scroll').hidden=!neck;
  $('ntvi-neck-invert').setAttribute('aria-pressed',String(inverted));
  $('ntvi-note').textContent=isDrums?'Peça: —':'Nota: —';
  const switcher=$('ntvi-instrument-view');
  switcher.hidden=!board&&!isDrums;
  switcher.textContent=showSurface?'Mostrar teclas':isDrums?'Mostrar pads':'Mostrar braço';
  midi.instrumentChanged();
  if(neck){renderFretboard(board);prepareFileInstrument();return}
  if(pads){renderDrumPads();prepareFileInstrument();return}
  white.forEach(semi=>{
   const note=playPitch(base+semi),el=document.createElement('div');el.className='ntvi-white';el.dataset.note=note;
   if(semi%12===0||board?.strings.some(string=>playPitch(string.note)===note))el.textContent=noteName(note);
   keyboard.appendChild(el);wire(el,note);
  });
  black.forEach(semi=>{
   const note=playPitch(base+semi),before=white.filter(x=>x<semi).length,el=document.createElement('div');
   el.className='ntvi-black';el.dataset.note=note;el.style.left=(before/14*100)+'%';
   keyboard.appendChild(el);wire(el,note);
  });
  $('ntvi-oct-label').textContent=noteName(playPitch(base))+'–'+noteName(playPitch(base+23));
  prepareFileInstrument();
 }
 function wire(el,note){
  el.addEventListener('pointerdown',event=>{
   if(event.button!==0)return;
   event.preventDefault();
   if(el.tagName==='BUTTON')el.focus({preventScroll:true});
   try{el.setPointerCapture(event.pointerId)}catch(_){}
   down(note,event.pointerId,midi.velocity());
  });
  const release=event=>{
   event.preventDefault();
   up(note,event.pointerId);
  };
  el.addEventListener('pointerup',release);
  el.addEventListener('pointercancel',release);
  el.addEventListener('lostpointercapture',release);
  if(el.tagName!=='BUTTON')return;
  const keys=new Map([['Enter',Symbol()],[' ',Symbol()]]);
  el.addEventListener('keydown',event=>{
   if(!keys.has(event.key))return;
   event.preventDefault();
   if(!event.repeat)down(note,keys.get(event.key),midi.velocity());
  });
  el.addEventListener('keyup',event=>{
   if(!keys.has(event.key))return;
   event.preventDefault();
   up(note,keys.get(event.key));
  });
  el.addEventListener('blur',()=>keys.forEach(source=>up(note,source)));
  el.addEventListener('click',event=>{
   if(event.detail!==0)return;
   const source=Symbol();
   down(note,source,midi.velocity());
   setTimeout(()=>up(note,source),180);
  });
 }
 keyboard.addEventListener('focusin',event=>{
  if(!event.target.matches('.ntvi-fret'))return;
  const focused=keyboard.querySelector('.ntvi-fret[tabindex="0"]');
  if(focused)focused.tabIndex=-1;
  event.target.tabIndex=0;
 });
 keyboard.addEventListener('keydown',event=>{
  if(!event.target.matches('.ntvi-fret'))return;
  const step={ArrowUp:[-1,0],ArrowDown:[1,0],ArrowLeft:[0,-1],ArrowRight:[0,1]}[event.key];
  if(!step)return;
  event.preventDefault();
  const row=Number(event.target.dataset.row)+step[0];
  const fret=Number(event.target.dataset.fret)+step[1];
  keyboard.querySelector('[data-row="'+row+'"][data-fret="'+fret+'"]')?.focus();
 });
 /* NT_CIFRAS_SIGNAL_RESUME_V3 */
 let socketOpening=null, channelDeadline=0, offerTimer=0;
 let bothPresent=false, qrOfferPending=false;
 function waitForHostOffer(ws,attempt=0){
  clearTimeout(offerTimer);
  offerTimer=setTimeout(()=>{
   if(ws!==signalSocket||ws.readyState!==WebSocket.OPEN||!bothPresent||sessionRole!=='answer'||dataChannel?.readyState==='open')return;
   if(attempt===3){
    netState('O notebook entrou na sessão, mas ainda não enviou uma oferta. Abra o Cifras no notebook e confira a conexão Wi-Fi.');
    return;
   }
   ws.send(JSON.stringify({type:'reconnect-request',code:sessionCode}));
   netState('Notebook presente • solicitando nova oferta de conexão.');
   waitForHostOffer(ws,attempt+1);
  },3000);
 }

 function netState(t){$('ntvi-net-state').textContent=t}
 function newSessionCode(){return String(Math.floor(100000+Math.random()*900000))}
 function sessionPayload(desc){return JSON.stringify({app:"cifras-midi",code:sessionCode,description:desc,signalUrl:signalUrl})}
 function parsePayload(raw){const v=JSON.parse(raw);if(v&&v.app==="cifras-midi"&&v.description)return v;return {app:"cifras-midi",code:"",description:v}}
 function showSessionCode(code){sessionCode=code;$("ntvi-session-code").textContent=code||"------"}
 function savedSession(){try{return JSON.parse(localStorage.getItem(SESSION_KEY)||"null")}catch(_){return null}}
 function storeSession(connected){localStorage.setItem(SESSION_KEY,JSON.stringify({role:sessionRole,code:sessionCode,signalUrl,connected:!!connected}))}
 function signalWsUrl(url){const u=new URL(url);u.searchParams.set("client",clientId);return u.toString()}
 function clearPeer(){clearTimeout(channelDeadline);if(dataChannel){releaseAll();try{dataChannel.close()}catch(_){}dataChannel=null;midi.networkChanged()}if(peer){try{peer.close()}catch(_){}peer=null}}
 function stopLocalSession(notify=false){clearTimeout(offerTimer);qrOfferPending=false;bothPresent=false;intentionalDisconnect=true;if(reconnectTimer){clearTimeout(reconnectTimer);reconnectTimer=null}if(notify&&signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.send(JSON.stringify({type:"disconnect",code:sessionCode}))}catch(_){}}clearPeer();if(signalSocket){try{signalSocket.close()}catch(_){}signalSocket=null}localStorage.removeItem(SESSION_KEY);sessionRole="";sessionCode="";signalUrl="";showSessionCode("");netState("Desconectado por solicitação.")}
 function scheduleResume(){if(intentionalDisconnect||reconnectTimer||!savedSession())return;const wait=reconnectDelay;reconnectDelay=Math.min(10000,reconnectDelay*2);reconnectTimer=setTimeout(()=>{reconnectTimer=null;resumeSavedSession()},wait)}
 async function resumeSavedSession(){
  const saved=savedSession();
  if(!saved||intentionalDisconnect)return;
  if(dataChannel?.readyState==='open'&&peer?.connectionState==='connected'&&signalSocket?.readyState===WebSocket.OPEN)return;
  sessionRole=saved.role;sessionCode=saved.code;signalUrl=saved.signalUrl;
  showSessionCode(sessionCode);
  try{
   if(signalSocket?.readyState===WebSocket.OPEN){
    if(bothPresent&&!qrOfferPending&&(!peer||['failed','disconnected','closed'].includes(peer.connectionState)||['failed','disconnected'].includes(peer.iceConnectionState))){
     if(sessionRole==='offer')await createReconnectOffer();
     else signalSocket.send(JSON.stringify({type:'reconnect-request',code:sessionCode}));
    }
    return;
   }
   netState('Retomando conexão MIDI salva...');
   await connectSignal(signalUrl,true);
   reconnectDelay=1000;
  }catch(e){if(!intentionalDisconnect){netState('Reconexão pendente: '+e.message);scheduleResume()}}
 }
 function initSignalSetting(){$('ntvi-signal-url').value=localStorage.getItem(SIGNAL_KEY)||DEFAULT_SIGNAL_URL}
 function disconnectSession(){if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.send(JSON.stringify({type:'disconnect',code:sessionCode}))}catch(_){}}setTimeout(()=>stopLocalSession(false),250)}
 function saveSignalSetting(){const value=$("ntvi-signal-url").value.trim().replace(/\/$/,"");if(!/^wss:\/\//i.test(value)){netState("Endereço inválido. Use wss://IP:8766");return false}try{new URL(value)}catch(_){netState("Endereço WSS inválido.");return false}localStorage.setItem(SIGNAL_KEY,value);$("ntvi-signal-url").value=value;netState("Endereço WSS salvo neste aparelho.");return true}
 function signalAddress(){return (localStorage.getItem(SIGNAL_KEY)||DEFAULT_SIGNAL_URL).replace(/\/$/,"")}
 function cancelRelay(ws,reason){
  const ack=pendingRelayAck;
  if(!ack||ack.ws!==ws)return;
  clearTimeout(ack.timer);
  pendingRelayAck=null;
  ack.reject(new Error(reason));
 }
 function sendWithAck(ws,message){
  return new Promise((resolve,reject)=>{
   if(pendingRelayAck)cancelRelay(pendingRelayAck.ws,'Negociação substituída.');
   const timer=setTimeout(()=>cancelRelay(ws,'O servidor não confirmou '+message.type+' em 8 segundos.'),8000);
   pendingRelayAck={ws,resolve,reject,timer,expectedType:message.type};
   try{ws.send(JSON.stringify(message))}catch(e){cancelRelay(ws,e.message)}
  });
 }
 function awaitingChannel(pc,text){
  if(peer!==pc||dataChannel?.readyState==='open')return;
  netState(text);
  clearTimeout(channelDeadline);
  channelDeadline=setTimeout(()=>{
   if(peer===pc&&dataChannel?.readyState!=='open'){
    netState('Servidor confirmou a entrega, mas o canal MIDI direto ainda não abriu. Confira se os dois aparelhos estão na mesma rede e permitem comunicação entre si.');
   }
  },12000);
 }
  function renderQr(){const target=$("ntvi-qr");target.innerHTML="";target.style.display="block";try{const payload=$("ntvi-sdp").value;if(!payload)throw new Error("Os dados do convite ainda não foram gerados.");if(typeof QRCode!=="function")throw new Error("O gerador QR local não foi incorporado nesta versão.");new QRCode(target,{text:payload,width:340,height:340,colorDark:"#000000",colorLight:"#ffffff",correctLevel:QRCode.CorrectLevel.L});netState("QR Code gerado localmente • mostre esta tela ao outro aparelho");}catch(e){target.textContent="Falha ao gerar QR Code: "+String(e.message);target.style.cssText="padding:14px;color:#111;background:#fff;font:12px Arial;overflow-wrap:anywhere";netState("Falha ao gerar QR Code: "+e.message)}}
 async function stopQrScan(){if(qrScanTimer){clearInterval(qrScanTimer);qrScanTimer=null}if(qrStream){qrStream.getTracks().forEach(t=>t.stop());qrStream=null}$("ntvi-qr-video").srcObject=null;$("ntvi-qr-video").classList.remove("scanning")}
 async function startQrScan(){try{if(!("BarcodeDetector" in window))throw new Error("Este navegador não oferece leitura de QR pela câmera integrada. Atualize o Chrome/Edge.");const detector=new BarcodeDetector({formats:["qr_code"]});qrStream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});const video=$("ntvi-qr-video");video.srcObject=qrStream;video.classList.add("scanning");await video.play();netState("Aponte a câmera para o QR Code do computador");qrScanTimer=setInterval(async()=>{try{const codes=await detector.detect(video);if(codes.length){$("ntvi-sdp").value=codes[0].rawValue;await stopQrScan();const p=parsePayload($("ntvi-sdp").value);if(p.code)showSessionCode(p.code);if(p.signalUrl&&p.description&&p.description.type==="offer"){netState("QR lido • iniciando resposta automática...");await makeAnswer()}else netState("QR inválido: convite não reconhecido");}}catch(_){}},350)}catch(e){netState("Leitura indisponível: "+e.message)}}
 function connectSignal(url,resuming=false){
  const address=signalWsUrl(url);
  if(signalSocket?.url===address){
   if(signalSocket.readyState===WebSocket.OPEN)return Promise.resolve(signalSocket);
   if(signalSocket.readyState===WebSocket.CONNECTING)return socketOpening;
  }
  if(signalSocket)signalSocket.close();
  const ws=new WebSocket(address);
  signalSocket=ws;
  bothPresent=false;
  socketOpening=new Promise((resolve,reject)=>{
   const timeout=setTimeout(()=>{ws.close();reject(new Error('Tempo esgotado ao conectar ao serviço local.'))},10000);
   ws.onopen=()=>{clearTimeout(timeout);resolve(ws)};
   ws.onerror=()=>{clearTimeout(timeout);reject(new Error('Falha no canal seguro com o serviço local.'))};
   ws.onmessage=async e=>{
    if(ws!==signalSocket)return;
    try{
     const msg=JSON.parse(e.data);
     if(msg.type==='ready'){
      bothPresent=msg.count===2;
      clearTimeout(offerTimer);
      if(!bothPresent)netState('Aguardando o outro aparelho...');
      else if(sessionRole==='offer'&&!qrOfferPending)await createReconnectOffer();
      else if(sessionRole==='answer'&&(resuming||peer?.connectionState==='failed')){
       if(dataChannel?.readyState!=='open'){
        netState('Notebook presente • aguardando oferta de conexão.');
        waitForHostOffer(ws);
       }
      }
     }else if(msg.type==='answer'&&sessionRole==='offer'&&peer&&msg.description){
      if(msg.code!==sessionCode)throw new Error('Código de sessão diferente.');
      await peer.setRemoteDescription(msg.description);
      qrOfferPending=false;
     }else if(msg.type==='offer'&&sessionRole==='answer'&&msg.description){
      if(msg.code!==sessionCode)throw new Error('Código de sessão diferente.');
      clearTimeout(offerTimer);
      await answerIncomingOffer(msg.description);
     }else if(msg.type==='disconnect')stopLocalSession(false);
     else if(msg.type==='reconnect-request'&&sessionRole==='offer'&&msg.code===sessionCode){
      qrOfferPending=false;
      await createReconnectOffer();
     }else if(msg.type==='relayed'){
     const ack=pendingRelayAck;
     if(ack?.ws===ws&&msg.message_type===ack.expectedType){
      pendingRelayAck=null;
      clearTimeout(ack.timer);
      if(msg.recipients===1)ack.resolve();
      else ack.reject(new Error('O outro aparelho ainda não está na sessão.'));
     }
    }else if(msg.type==='error')netState('Serviço local: '+msg.message)
    }catch(err){if(ws===signalSocket)netState('Erro na sinalização: '+err.message)}
   };
   ws.onclose=()=>{
    clearTimeout(timeout);
    reject(new Error('Canal WebSocket fechado.'));
    cancelRelay(ws,'Canal WebSocket fechou antes da confirmação.');
    if(signalSocket!==ws)return;
    bothPresent=false;clearTimeout(offerTimer);
    signalSocket=null;
    if(!intentionalDisconnect){netState('Canal de sinalização interrompido • tentando retomar...');scheduleResume()}
   };
  });
  return socketOpening;
 }
 function sendNetwork(bytes){
  if(dataChannel?.readyState!=='open')return false;
  dataChannel.send(JSON.stringify({midi:Array.from(bytes)}));
  return true;
 }
 function forwardInputMidi(bytes,route){
  if(!bytes.length)return;
  if(route!=='lan'&&panel.classList.contains('open'))playIncomingMidi(bytes,'entrada',true);
  if(route==='synth')return;
  const status=bytes[0]&0xf0,channel=bytes[0]&15,note=bytes[1],velocity=bytes[2]||0;
  const key=channel*128+note;
  if(status===0x90&&velocity>0)midiHeld.set(key,note);
  else if(status===0x80||(status===0x90&&velocity===0))midiHeld.delete(key);
  else if(status===0xb0&&[120,123].includes(note)){
   for(const held of midiHeld.keys())if(Math.floor(held/128)===channel)midiHeld.delete(held);
  }
  updateHarmony();
  midi.forwardNetwork(Array.from(bytes));
 }
 function receiveMidi(bytes){
  if(!Array.isArray(bytes)||!bytes.length)return;
  midi.forwardOutput(bytes);
  playIncomingMidi(bytes,'lan',midi.monitor());
 }
 function playIncomingMidi(bytes,origin,sound){
  const status=bytes[0]&0xf0,source=origin+':'+(bytes[0]&15),note=bytes[1],velocity=bytes[2]||0;
  if(status===0xc0&&bytes.length===2&&sound&&panel.classList.contains('open')){
   if(Number.isInteger(note)&&note>=0&&note<quickPresets.length&&quickPresets[note])activateQuickPad(note);
   return;
  }
  if(status===0x90&&velocity>0)down(note,source,velocity,sound);
  else if(status===0x80||(status===0x90&&velocity===0))up(note,source);
  else if(status===0xb0&&[120,123].includes(note)){
   sequence.releaseSource(source);
   for(const held of active.keys())up(held,source);
  }
 }
 function setupChannel(ch){
  dataChannel=ch;
  ch.onopen=()=>{
   if(ch!==dataChannel)return;
   clearTimeout(offerTimer);
   clearTimeout(channelDeadline);
   storeSession(true);
   reconnectDelay=1000;
   netState('Canal MIDI da rede local aberto • sessão salva');
   midi.networkChanged();
  };
  ch.onclose=()=>{
   if(dataChannel===ch){
    releaseAll();
    midi.networkChanged();
    if(!intentionalDisconnect)netState('Canal MIDI interrompido • retomando...');
   }
  };
  ch.onerror=()=>netState('Erro no canal MIDI');
  ch.onmessage=event=>{
   try{
    const message=JSON.parse(event.data);
    if(message.midi)receiveMidi(message.midi);
   }catch(_){}
  };
 }
 function waitIce(pc){
  if(pc.iceGatheringState==='complete')return Promise.resolve();
  return new Promise(resolve=>{
   function done(){clearTimeout(timer);pc.removeEventListener('icegatheringstatechange',changed);resolve()}
   function changed(){if(pc.iceGatheringState==='complete')done()}
   const timer=setTimeout(done,12000);
   pc.addEventListener('icegatheringstatechange',changed);
  });
 }
 function createPeer(role){clearPeer();peer=new RTCPeerConnection({iceServers:[]});monitorPeer(peer);if(role==='offer')setupChannel(peer.createDataChannel('cifras-midi',{ordered:true}));else peer.ondatachannel=e=>setupChannel(e.channel);return peer}
 async function createReconnectOffer(){
  const ws=signalSocket;
  if(renegotiating||ws?.readyState!==WebSocket.OPEN||sessionRole!=='offer')return;
  renegotiating=true;
  const pc=createPeer('offer');
  try{
   await pc.setLocalDescription(await pc.createOffer());
   await waitIce(pc);
   if(peer!==pc||signalSocket!==ws)return;
   await sendWithAck(ws,{type:'offer',code:sessionCode,description:pc.localDescription});
   awaitingChannel(pc,'Oferta entregue pelo servidor • aguardando canal MIDI direto.');
  }catch(e){
   if(peer===pc){netState('Retomando conexão: '+e.message);scheduleResume()}
  }finally{renegotiating=false}
 }
 async function answerIncomingOffer(offer){
  const ws=signalSocket;
  if(ws?.readyState!==WebSocket.OPEN)throw new Error('Canal de sinalização fechado.');
  const pc=createPeer('answer');
  try{
   await pc.setRemoteDescription(offer);
   await pc.setLocalDescription(await pc.createAnswer());
   await waitIce(pc);
   if(peer!==pc||signalSocket!==ws)return;
   netState('Resposta enviada • aguardando confirmação do servidor...');
   await sendWithAck(ws,{type:'answer',code:sessionCode,description:pc.localDescription});
   awaitingChannel(pc,'Resposta entregue ao outro aparelho pelo servidor • aguardando canal MIDI direto.');
  }catch(e){if(peer===pc&&ws===signalSocket)throw e}
 }
 function monitorPeer(pc){
  const retry=()=>{
   if(peer!==pc)return;
   const failed=pc.iceConnectionState==='failed'||pc.connectionState==='failed';
   const disconnected=pc.iceConnectionState==='disconnected'||pc.connectionState==='disconnected';
   if(!failed&&!disconnected)return;
   netState('Canal MIDI direto interrompido • tentando restabelecer a conexão entre os aparelhos.');
   scheduleResume();
  };
  pc.oniceconnectionstatechange=retry;
  pc.onconnectionstatechange=retry;
  pc.onicegatheringstatechange=()=>{
   if(pc===peer&&pc.iceGatheringState==='complete')netState('Candidatos de rede local preparados');
  };
 }
 async function makeOffer(){try{const existing=savedSession();if(existing&&existing.connected){await resumeSavedSession();if(dataChannel?.readyState==='open')netState('Canal MIDI da rede local aberto • sessão salva');return}if(signalSocket&&signalSocket.readyState===WebSocket.OPEN){try{signalSocket.close()}catch(_){}signalSocket=null}intentionalDisconnect=false;qrOfferPending=true;sessionRole='offer';sessionCode=newSessionCode();const base=signalAddress();if(!/^wss:\/\//i.test(base))throw new Error('Endereço WSS inválido. Salve o endereço antes de conectar.');signalUrl=base+'/signal/'+(crypto.randomUUID?crypto.randomUUID().replace(/-/g,''):sessionCode+Date.now());storeSession(false);await connectSignal(signalUrl);createPeer('offer');const offer=await peer.createOffer();await peer.setLocalDescription(offer);netState('Preparando convite pela rede local...');await waitIce(peer);$('ntvi-sdp').value=sessionPayload(peer.localDescription);await renderQr();netState('QR pronto • leia no outro aparelho apenas no pareamento inicial')}catch(e){netState('Erro ao gerar convite: '+e.message)}}
 async function makeAnswer(){try{const payload=parsePayload($('ntvi-sdp').value.trim()),offer=payload.description;if(!offer||offer.type!=='offer'||!payload.signalUrl)throw new Error('Convite inválido ou sem endereço do serviço local.');midi.selectNetwork();intentionalDisconnect=false;sessionRole='answer';sessionCode=payload.code;signalUrl=payload.signalUrl;showSessionCode(sessionCode);storeSession(false);await connectSignal(signalUrl);await answerIncomingOffer(offer);}catch(e){netState('Falha ao responder: '+e.message)}}
 async function finishConnection(){stopLocalSession(true)}
 const controllerHead=panel.querySelector('.ntvi-head');
 function positionControllerMenus(){
  const top=controllerHead.offsetTop+controllerHead.offsetHeight+5;
  panel.style.setProperty('--ntvi-menu-top',top+'px');
 }
 if(window.ResizeObserver)new ResizeObserver(positionControllerMenus).observe(controllerHead);
 function paintQuickPads(){
  const bar=$('ntvi-quick-pads');
  if(!bar.childElementCount)for(let index=0;index<4;index++){
   const button=document.createElement('button');button.type='button';button.id='ntvi-quick-pad-'+(index+1);
   button.addEventListener('click',()=>{
    if(!activateQuickPad(index)){showQuickPanel(true,index);$('ntvi-quick-name').focus();}
   });
   bar.append(button);
  }
  Array.from(bar.children).forEach((button,index)=>{
   const value=quickPresets[index];
   button.textContent=value?.name||'Pad '+(index+1);
   button.classList.toggle('ntvi-pad-empty',!value);
   button.setAttribute('aria-pressed',String(index===quickActive));
   button.setAttribute('aria-label','Pad '+(index+1)+(value?': '+value.name:', sem preset salvo'));
  });
 }
 function loadQuickEditor(){
  const index=Number(quickSlot.value);
  $('ntvi-quick-name').value=quickPresets[index]?.name||'';
  $('ntvi-quick-current').textContent='Som atual: '+presetSelect.selectedOptions[0].textContent+' • presets salvos só neste navegador.';
  $('ntvi-quick-edit-status').textContent='';
 }
 function showQuickPanel(visible,index){
  quickPanel.classList.toggle('open',visible);
  quickEdit.setAttribute('aria-expanded',String(visible));
  if(!visible)return;
  positionControllerMenus();
  showMidiPanel(false);
  showNetworkPanel(false);
  showAudioPanel(false);
  showSequencePanel(false);
  showSynthPanel(false);
  if(Number.isInteger(index))quickSlot.value=String(index);
  quickPanel.scrollTop=0;
  loadQuickEditor();
 }
 function activateQuickPad(index){
  const value=quickPresets[index];
  if(!value)return false;
  releaseAll();
  sequence.clearPad();
  const updatePatch=value.tone==='synth';
  if(updatePatch)synth.setPadPatch(value.patch);
  quickActive=index;quickEverApplied=true;
  selectInstrument(value.tone,false);
  for(const key of quickFx){
   const input=$('ntvi-'+key);
   input.value=String(value.effects[key]);
   input.dispatchEvent(new Event('input'));
  }
  paintQuickPads();
  $('ntvi-quick-live').textContent='Pad '+(index+1)+' ativado: '+value.name;
  return true;
 }
 quickEdit.addEventListener('click',()=>showQuickPanel(!quickPanel.classList.contains('open')));
 quickSlot.addEventListener('change',loadQuickEditor);
 $('ntvi-quick-close').addEventListener('click',()=>{showQuickPanel(false);quickEdit.focus()});
 $('ntvi-quick-save').addEventListener('click',()=>{
  const index=Number(quickSlot.value);
  if(!Number.isInteger(index)||index<0||index>=quickPresets.length)return;
  const name=$('ntvi-quick-name').value.trim().slice(0,22)||presetSelect.selectedOptions[0].textContent.trim().slice(0,22);
  const value={name,tone:preset,effects:Object.fromEntries(quickFx.map(key=>[key,Number($('ntvi-'+key).value)])),
   patch:preset==='synth'?ntSynthPatch(synth.patch()):null};
  const next=quickPresets.map((previous,i)=>i===index?value:previous);
  try{localStorage.setItem(quickStorage,JSON.stringify(next))}
  catch{$('ntvi-quick-edit-status').textContent='O navegador não permitiu salvar o pad.';return}
  quickPresets=next;quickActive=index;paintQuickPads();
  showQuickPanel(false);
  $('ntvi-quick-live').textContent='Pad '+(index+1)+' salvo: '+name;
  $('ntvi-quick-pad-'+(index+1)).focus();
 });
 paintQuickPads();
 function showSequencePanel(visible){
  seqPanel.hidden=!visible;
  seqToggle.setAttribute('aria-expanded',String(visible));
  if(visible){
   showQuickPanel(false);
   if(window.innerHeight<=440&&!panel.classList.contains('controller-full'))openController(true);
   sequence.refreshTones();
   showSynthPanel(false);
   showMidiPanel(false);
   showNetworkPanel(false);
   showAudioPanel(false);
  }else sequence.stopRecording();
 }
 function showSynthPanel(visible){
  synthPanel.hidden=!visible;
  synthToggle.setAttribute('aria-expanded',String(visible));
  if(visible){
   showQuickPanel(false);
   if(window.innerHeight<=440&&!panel.classList.contains('controller-full'))openController(true);
   showSequencePanel(false);
   showMidiPanel(false);
   showNetworkPanel(false);
   showAudioPanel(false);
  }
 }
 let midiView='';
 function showMidiPanel(mode){
  midiView=mode||'';
  const midiPanel=$('ntvi-midi-panel');
  midiPanel.classList.toggle('open',Boolean(midiView));
  $('ntvi-midi-input-settings').hidden=midiView!=='input';
  $('ntvi-midi-output-settings').hidden=midiView!=='output';
  $('ntvi-midi-input-toggle').setAttribute('aria-expanded',String(midiView==='input'));
  $('ntvi-midi-toggle').setAttribute('aria-expanded',String(midiView==='output'));
  if(midiView){
   showQuickPanel(false);
   midiPanel.scrollTop=0;
   positionControllerMenus();
   showNetworkPanel(false);
   showAudioPanel(false);
   showSynthPanel(false);
   showSequencePanel(false);
   midi.restore();
  }
 }
 function showNetworkPanel(visible){
  $('ntvi-network').classList.toggle('open',visible);
  if(visible){showQuickPanel(false);positionControllerMenus();showMidiPanel(false);showAudioPanel(false);showSynthPanel(false);showSequencePanel(false);}
 }
 function showAudioPanel(visible){
  $('ntvi-audio-panel').classList.toggle('open',visible);
  $('ntvi-audio-toggle').setAttribute('aria-expanded',String(visible));
  if(visible){
   showQuickPanel(false);
   positionControllerMenus();
   showMidiPanel(false);
   showNetworkPanel(false);
   showSynthPanel(false);
   showSequencePanel(false);
   setAudioMessage('');
  }else stopAudioProbe();
 }
 function openController(full=false){
  window.ntCloseStagePanel?.();
  panel.classList.add('open');
  document.body.classList.add('ntvi-open');
  panel.classList.toggle('controller-full',!!full);
  positionControllerMenus();
  $('ntvi-fullscreen').textContent=full?'SAIR DA TELA CHEIA':'TELA CHEIA';
  midi.restore();
 }
 function applySongTone(key){
  const tone=key?sequenceVoice(key).tone:'piano';
  releaseAll();
  synth.setSongPreset(key);
  selectInstrument(tone,false);
 }
 function useSong(id){
  if(controllerSong===id)return;
  controllerSong=id;
  seqToggle.hidden=!id;
  const favorite=sequence.setSong(id,id?song(id)?.title:'');
  if(id)applySongTone(favorite);
  else{
   showSequencePanel(false);
   synth.setSongPreset(null);
   selectInstrument(standaloneTone,false);
  }
 }
 function openStandalone(){
  useSong(null);
  openController();
 }
 window.NTopenController=openStandalone;
 window.ntControllerSongChanged=id=>{
  if(controllerSong!==null&&panel.classList.contains('open'))useSong(id);
 };
 window.ntCloseSongController=()=>{
  if(controllerSong!==null)closeController();
 };
 open.addEventListener('click',()=>{
  useSong(sid);
  openController();
 });
 seqToggle.addEventListener('click',()=>showSequencePanel(seqPanel.hidden));
 for(const [button,view] of [['ntvi-midi-input-toggle','input'],['ntvi-midi-toggle','output']]){
  $(button).addEventListener('click',()=>showMidiPanel(midiView===view?'':view));
 }
 $('ntvi-midi-panel').addEventListener('keydown',event=>{
  if(event.key!=='Escape'||!midiView)return;
  const trigger=$(midiView==='input'?'ntvi-midi-input-toggle':'ntvi-midi-toggle');
  event.stopPropagation();
  showMidiPanel(false);
  trigger.focus();
 });
 $('ntvi-network-toggle').addEventListener('click',()=>showNetworkPanel(!$('ntvi-network').classList.contains('open')));
 $('ntvi-offer').addEventListener('click',()=>{midi.selectNetwork();makeOffer()});$('ntvi-disconnect').addEventListener('click',disconnectSession);$('ntvi-save-signal').addEventListener('click',saveSignalSetting);
 $('ntvi-copy').addEventListener('click',()=>{const t=$('ntvi-sdp');t.select();if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t.value).then(()=>netState('Código completo copiado')).catch(()=>netState('Selecione e copie o código manualmente'));else netState('Selecione e copie o código manualmente')});
 $('ntvi-scan').addEventListener('click',startQrScan);$('ntvi-stop-scan').addEventListener('click',stopQrScan);
 $('ntvi-manual-toggle').addEventListener('click',()=>{const box=$('ntvi-network');const on=box.classList.toggle('manual-mode');$('ntvi-manual-toggle').textContent=on?'OCULTAR CAMPO MANUAL':'MOSTRAR CAMPO MANUAL'});
 $('ntvi-audio-enable').addEventListener('click',()=>{
  if(audioRoute.value==='files'){
   stopAudioProbe();
   prepareFileInstrument();
  }else if(ensureAudio())status('Áudio ativado neste aparelho. Agora ele pode receber notas MIDI do tablet.');
 });
 $('ntvi-fullscreen').addEventListener('click',()=>openController(!panel.classList.contains('controller-full')));
 $('ntvi-audio-toggle').addEventListener('click',()=>showAudioPanel(!$('ntvi-audio-panel').classList.contains('open')));
 audioRoute.addEventListener('change',()=>{
  stopAudioProbe();
  setAudioMessage('');
  if(audioRoute.value==='files'||lastAudioRoute==='files')resetAudio();
  else if(audio){
   if(audioRoute.value==='media')useMediaAudio();
   else useDirectAudio();
  }
  lastAudioRoute=audioRoute.value;
  saveAudioRoute();
  updateAudioControls();
  prepareFileInstrument();
 });
 $('ntvi-audio-test').addEventListener('click',testAudio);
 $('ntvi-audio-file-test').addEventListener('click',testAudioFile);
 $('ntvi-audio-reset').addEventListener('click',()=>{
  resetAudio();
  setAudioMessage('Saída de áudio reiniciada.');
  if(audioRoute.value==='files')prepareFileInstrument();
  else ensureAudio();
 });
 synthToggle.addEventListener('click',()=>showSynthPanel(synthPanel.hidden));
 function closeController(){
  showQuickPanel(false);
  releaseAll();
  stopQrScan();
  showSynthPanel(false);
  showSequencePanel(false);
  showMidiPanel(false);
  showNetworkPanel(false);
  showAudioPanel(false);
  panel.classList.remove('open','controller-full');
  document.body.classList.remove('ntvi-open');
  useSong(null);
 }
 $('ntvi-close').addEventListener('click',closeController);
 $('ntvi-instrument-view').addEventListener('click',()=>{
  instrumentViews[preset]=instrumentViews[preset]==='surface'?'keys':'surface';
  render();
 });
 $('ntvi-neck-invert').addEventListener('click',()=>{
  const scrollLeft=keyboardWrap.scrollLeft;
  inverted=!inverted;
  try{localStorage.setItem(orientationKey,inverted?'grave-acima':'aguda-acima')}catch(_){}
  render();
  keyboardWrap.scrollLeft=scrollLeft;
 });
 $('ntvi-neck-back').addEventListener('click',()=>keyboardWrap.scrollBy({left:-keyboardWrap.clientWidth*.75}));
 $('ntvi-neck-next').addEventListener('click',()=>keyboardWrap.scrollBy({left:keyboardWrap.clientWidth*.75}));
 $('ntvi-transpose-down').addEventListener('click',()=>changeTranspose(transpose-1));
 $('ntvi-transpose-up').addEventListener('click',()=>changeTranspose(transpose+1));
 $('ntvi-transpose-reset').addEventListener('click',()=>changeTranspose(0));
 $('ntvi-oct-down').addEventListener('click',()=>{base=Math.max(preset==='bass'?12:24,base-12);render()});
 $('ntvi-oct-up').addEventListener('click',()=>{base=Math.min(84,base+12);render()});
 function selectInstrument(tone,edit){
  const previousTone=preset;
  const previous=preset in instrumentViews?preset:'keyboard';
  preset=tone;
  presetSelect.value=tone;
  const next=preset in instrumentViews?preset:'keyboard';
  if(next!==previous){
   octaveBases[previous]=base;
   base=octaveBases[next];
   render();
  }else if(audioRoute.value==='files'||preset==='synth'||previousTone==='synth'){
   releaseAll();
   prepareFileInstrument();
  }
  synthToggle.hidden=preset!=='synth';
  showSynthPanel(edit&&preset==='synth');
  status('Timbre selecionado: '+presetSelect.selectedOptions[0].textContent);
 }
 presetSelect.addEventListener('change',event=>{
  if(controllerSong===null){
   standaloneTone=event.target.value;
   try{localStorage.setItem('cifras-timbre-controlador-v1',standaloneTone)}catch{}
  }
  sequence.clearPad();
  selectInstrument(event.target.value,true);
 });
 $('ntvi-volume').addEventListener('input',e=>{fileInstrument.updateVolume();if(master)master.gain.setTargetAtTime(Number(e.target.value)/100,audio.currentTime,0.015)});
 $('ntvi-reverb').addEventListener('input',e=>{if(reverbWet)reverbWet.gain.setTargetAtTime(Number(e.target.value)/100*0.65,audio.currentTime,0.02)});
 $('ntvi-chorus').addEventListener('input',e=>{if(chorusWet)chorusWet.gain.setTargetAtTime(Number(e.target.value)/100*0.45,audio.currentTime,0.02)});
 $('ntvi-delay').addEventListener('input',e=>{if(delayWet)delayWet.gain.setTargetAtTime(Number(e.target.value)/100*0.4,audio.currentTime,0.02)});
 window.addEventListener('blur',releaseAll);
 window.addEventListener('pagehide',()=>{stopAudioProbe();releaseAll();});
 navigator.mediaDevices?.addEventListener('devicechange',()=>{
  const context=audio;
  if(context?.state==='running'&&!mediaDestination){
   context.suspend().then(()=>context.resume()).catch(()=>{});
  }
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseAll();else if(savedSession())resumeSavedSession()});
 updateAudioControls();initSignalSetting();selectInstrument(standaloneTone,false);render();updateHarmony();
 if(midi.readRtpInvite()){openController();showMidiPanel('output')}
 setTimeout(resumeSavedSession,500);
})();
</script>
"""
qr_library = Path("app/qrcode.js").read_text(encoding="utf-8")
midi_bluetooth = Path("app/midi-bluetooth.js").read_text(encoding="utf-8")
midi_destination = Path("app/midi-saida.js").read_text(encoding="utf-8")
synth_editor = Path("app/synth-editavel.js").read_text(encoding="utf-8")
song_sequence = Path("app/sequenciador.js").read_text(encoding="utf-8")
voices = Path("app/vozes-instrumento.js").read_text(encoding="utf-8")
audio_files = Path("app/saida-audio-arquivos.js").read_text(encoding="utf-8")
html = html.replace("</body>", "<script>\n" + qr_library + "\n</script>\n<script>\n" + midi_bluetooth + "\n" + midi_destination + "\n" + synth_editor + "\n" + song_sequence + "\n" + voices + "\n" + audio_files + "\n</script>\n" + js + "\n</body>", 1)
target.write_text(html, encoding="utf-8")
print("Instrumento virtual integrado ao HTML gerado.")
