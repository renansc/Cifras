const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const html = fs.readFileSync(path.join(__dirname, '..', 'cifras.html'), 'utf8');
const site = 'http://localhost:7312/Cifras/';
const catalogue = { app: 'NanotechSoft-Cifras', version: 7, db: {version: 7, songs: [], reps: []} };

async function scenario(browser, permission='granted', network=false, bluetooth=false){
 const context=await browser.newContext({viewport:{width:390,height:820},hasTouch:true});
 await context.route('**/*',route=>{
  const url=new URL(route.request().url());
  if(url.href===site)return route.fulfill({contentType:'text/html; charset=utf-8',body:html});
  if(url.pathname.endsWith('Dados_App_Cifras.json'))return route.fulfill({json:catalogue});
  return route.fulfill({status:404});
 });
 await context.addInitScript(({permission,network,bluetooth})=>{
  document.addEventListener('DOMContentLoaded',()=>ntSetMode('normal'),{once:true});
  const midi={inputs:new Map(),outputs:new Map(),sent:[]};
  const input={id:'input',name:'Teclado USB',manufacturer:'Teste',type:'input',state:'connected',connection:'closed'};
  const port=(id,name)=>({
   id,name,manufacturer:'Teste',type:'output',state:'connected',connection:'closed',
   async open(){this.connection='open';return this},
   send(bytes){midi.sent.push({id,bytes:[...bytes],time:performance.now()});}
  });
  if(permission==='granted'){
   midi.inputs.set(input.id,input);
   midi.outputs.set('virtual',port('virtual','Synth de teste'));
   midi.outputs.set('usb',port('usb','Interface USB'));
  }
  Object.defineProperty(navigator,'requestMIDIAccess',{value:permission==='unavailable'?undefined:async options=>{
   if(options.sysex)throw new Error('SysEx foi solicitado');
   if(permission==='denied')throw new DOMException('Permissão recusada','NotAllowedError');
   return midi;
  }});
  Object.defineProperty(navigator,'clipboard',{value:{
   async writeText(text){window.midiCopied=text}
  }});
  if(network){
   window.midiNetwork=[];
   window.WebSocket=class {
    static OPEN=1;
    constructor(){this.readyState=1;queueMicrotask(()=>this.onopen?.())}
    close(){this.readyState=3;this.onclose?.()}
   };
   window.RTCPeerConnection=class {
    iceGatheringState='complete';
    async createOffer(){return {type:'offer',sdp:'v=0'}}
    async setLocalDescription(offer){this.localDescription=offer}
    createDataChannel(){
     const channel={
      readyState:'connecting',
      send(text){window.midiNetwork.push(JSON.parse(text).midi)},
      close(){this.readyState='closed';this.onclose?.()}
     };
     window.midiChannel=channel;
     setTimeout(()=>{channel.readyState='open';channel.onopen?.()},30);
     return channel;
    }
    close(){}
   };
  }
  if(bluetooth){
   const calls=[],packets=[];
   const characteristic=Object.assign(new EventTarget(),{
    properties:{read:true,notify:true,writeWithoutResponse:true},
    async readValue(){calls.push('read');return new DataView(new ArrayBuffer(0))},
    async startNotifications(){calls.push('notify')},
    async writeValueWithoutResponse(bytes){
     await new Promise(resolve=>setTimeout(resolve,5));
     packets.push(Array.from(bytes));
    }
   });
   const device=new EventTarget();
   device.id='iphone-ble';
   device.name='iPhone simulado';
   device.gatt={
    connected:false,
    async connect(){this.connected=true;return this},
    async getPrimaryService(uuid){
     calls.push(uuid);
     return {async getCharacteristic(uuid){calls.push(uuid);return characteristic}};
    },
    disconnect(){this.connected=false;device.dispatchEvent(new Event('gattserverdisconnected'));}
   };
   Object.defineProperty(navigator,'bluetooth',{value:{
    async requestDevice(options){calls.push(options);return device}
   }});
   window.bleFixture={device,calls,packets,notify(bytes){
    characteristic.value=new DataView(Uint8Array.from(bytes).buffer);
    characteristic.dispatchEvent(new Event('characteristicvaluechanged'));
   }};
  }
  window.midiFixture=midi;
  window.audioCalls={starts:0,stops:0};
  window.bassCalls={waves:0,frequencies:[],releases:0,levels:[]};
  const originalWave=AudioContext.prototype.createPeriodicWave;
  AudioContext.prototype.createPeriodicWave=function(...args){
   window.bassCalls.waves++;
   return originalWave.apply(this,args);
  };
  const originalGain=AudioContext.prototype.createGain;
  AudioContext.prototype.createGain=function(){
   const node=originalGain.call(this);
   const ramp=node.gain.exponentialRampToValueAtTime.bind(node.gain);
   node.gain.exponentialRampToValueAtTime=(value,time)=>{
    window.bassCalls.levels.push(value);
    return ramp(value,time);
   };
   return node;
  };
  const original=AudioContext.prototype.createOscillator;
  AudioContext.prototype.createOscillator=function(){
   const oscillator=original.call(this);
   let usesCustomWave=false;
   const applyWave=oscillator.setPeriodicWave.bind(oscillator);
   oscillator.setPeriodicWave=wave=>{usesCustomWave=true;return applyWave(wave)};
   const start=oscillator.start.bind(oscillator),stop=oscillator.stop.bind(oscillator);
   oscillator.start=(...args)=>{
    window.audioCalls.starts++;
    if(usesCustomWave)window.bassCalls.frequencies.push(oscillator.frequency.value);
    return start(...args);
   };
   oscillator.stop=(...args)=>{
    window.audioCalls.stops++;
    if(usesCustomWave)window.bassCalls.releases++;
    return stop(...args);
   };
   return oscillator;
  };
 },{permission,network,bluetooth});
 const page=await context.newPage();
 page.setDefaultTimeout(5000);
 const errors=[];
 page.on('pageerror',error=>errors.push(error.message));
 await page.goto(site);
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 return {context,page,errors};
}

const midiId=name=>'#ntvi-midi-'+name;
async function pointer(page,note,id,type){
 const key=page.locator('[data-note="'+note+'"]');
 await key.dispatchEvent(type,{pointerId:id,pointerType:'touch',bubbles:true,cancelable:true});
}
async function waitText(page,element,text){
 await page.waitForFunction(({element,text})=>document.querySelector(element)?.textContent.includes(text),{element,text});
}
async function messages(page){
 return page.evaluate(()=>midiFixture.sent.map(({id,bytes})=>[id,...bytes]));
}

async function run(browser){
 const {context,page,errors}=await scenario(browser);
 const height=(await page.locator('#nt-vi-panel').boundingBox()).height;
 assert.equal(height,410);
 assert.ok(await page.locator('#ntvi-network-toggle').isVisible());
 await page.locator('#ntvi-network-toggle').click();
 assert.ok(await page.locator('#ntvi-offer').isVisible());
 await page.locator('#ntvi-network-toggle').click();

 // Real Web Audio in Chromium, with oscillator starts and stops observed.
 await page.locator('[data-note="60"]').tap();
 assert.ok(await page.evaluate(()=>window.midiFixture),JSON.stringify(errors));
 const audio=await page.evaluate(()=>window.audioCalls);
 assert.ok(audio.starts>1&&audio.stops>0);
 assert.deepEqual(await messages(page),[]);

 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('destination')).selectOption('app');
 await page.locator(midiId('output-port')).selectOption('virtual');
 await waitText(page,midiId('state'),'Porta aberta');
 await page.locator(midiId('monitor')).uncheck();
 await page.locator(midiId('channel')).selectOption({label:'5'});
 const velocity=page.locator(midiId('velocity'));
 await velocity.fill('91');await velocity.press('Tab');
 await page.locator('#ntvi-midi-toggle').click();

 // Two fingers on one key are one MIDI note, with Note Off on the last release.
 await pointer(page,60,10,'pointerdown');
 await pointer(page,64,11,'pointerdown');
 await pointer(page,67,12,'pointerdown');
 await pointer(page,60,13,'pointerdown');
 assert.match(await page.locator('#ntvi-harmony-name').textContent(),/Dó maior/);
 await pointer(page,60,10,'pointerup');
 await pointer(page,64,11,'pointercancel');
 await pointer(page,60,13,'lostpointercapture');
 await pointer(page,67,12,'pointerup');
 assert.deepEqual(await messages(page),[
  ['virtual',0x94,60,91],['virtual',0x94,64,91],['virtual',0x94,67,91],
  ['virtual',0x84,64,0],['virtual',0x84,60,0],['virtual',0x84,67,0]
 ]);
 assert.deepEqual(await page.evaluate(()=>window.audioCalls),audio);

 // Change device while a note and sustain are active.
 await pointer(page,60,21,'pointerdown');
 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('sustain')).click();
 await page.locator(midiId('output-port')).selectOption('usb');
 await waitText(page,midiId('state'),'Interface USB');
 assert.deepEqual((await messages(page)).slice(-6),[
  ['virtual',0x94,60,91],['virtual',0xB4,64,127],['virtual',0x84,60,0],
  ['virtual',0xB4,64,0],['virtual',0xB4,123,0],['virtual',0xB4,120,0]
 ]);

 const setRange=(id,value)=>page.locator(midiId(id)).evaluate((element,value)=>{
  element.value=value;element.dispatchEvent(new Event('input',{bubbles:true}));
 },value);
 await setRange('modulation',40);
 await setRange('volume',90);
 await setRange('expression',81);
 await setRange('bend',8191);
 await page.locator(midiId('center')).click();
 await page.locator(midiId('program')).fill('128');
 await page.locator(midiId('program-send')).click();
 assert.deepEqual((await messages(page)).slice(-6),[
  ['usb',0xB4,1,40],['usb',0xB4,7,90],['usb',0xB4,11,81],
  ['usb',0xE4,127,127],['usb',0xE4,0,64],['usb',0xC4,127]
 ]);
 await page.getByText('Diagnóstico MIDI',{exact:true}).click();
 await waitText(page,midiId('info'),'Teclado USB');
 await page.locator(midiId('test')).click();
 await page.waitForFunction(()=>midiFixture.sent.at(-1)?.bytes[0]===0x84);
 assert.deepEqual((await messages(page)).slice(-2),[['usb',0x94,60,100],['usb',0x84,60,0]]);
 const timing=await page.evaluate(()=>midiFixture.sent.slice(-1)[0].time-midiFixture.sent.slice(-2)[0].time);
 assert.ok(timing>=480,'a nota de teste dura aproximadamente 500 ms');
 await page.locator(midiId('chord')).click();
 await page.waitForFunction(()=>midiFixture.sent.at(-1)?.bytes[1]===67&&midiFixture.sent.at(-1)?.bytes[0]===0x84);
 assert.deepEqual((await messages(page)).slice(-6),[
  ['usb',0x94,60,100],['usb',0x94,64,100],['usb',0x94,67,100],
  ['usb',0x84,60,0],['usb',0x84,64,0],['usb',0x84,67,0]
 ]);
 await page.locator(midiId('panic')).click();
 assert.deepEqual((await messages(page)).slice(-3),[['usb',0xB4,64,0],['usb',0xB4,123,0],['usb',0xB4,120,0]]);
 assert.match(await page.locator(midiId('log')).inputValue(),/Enviado à porta .*94 3C 64/);
 await page.locator(midiId('log-copy')).click();
 assert.match(await page.evaluate(()=>window.midiCopied),/Envio à porta ou ao canal não confirma recebimento/);

 await page.evaluate(()=>{
  const port=midiFixture.outputs.get('usb');
  port.state='disconnected';
  midiFixture.onstatechange({port});
 });
 await waitText(page,midiId('state'),'indisponível');
 await page.evaluate(()=>{
  const port=midiFixture.outputs.get('usb');
  port.state='connected';
  midiFixture.onstatechange({port});
 });
 await waitText(page,midiId('state'),'Porta aberta');
 await page.locator('#ntvi-midi-toggle').click();
 await pointer(page,60,4,'pointerdown');
 await page.locator('#ntvi-oct-up').click();
 assert.deepEqual((await messages(page)).slice(-5),[
  ['usb',0x94,60,91],['usb',0x84,60,0],['usb',0xB4,64,0],['usb',0xB4,123,0],['usb',0xB4,120,0]
 ]);
 await pointer(page,72,5,'pointerdown');
 await page.evaluate(()=>window.dispatchEvent(new Event('blur')));
 assert.deepEqual((await messages(page)).slice(-5),[
  ['usb',0x94,72,91],['usb',0x84,72,0],['usb',0xB4,64,0],['usb',0xB4,123,0],['usb',0xB4,120,0]
 ]);
 await pointer(page,72,6,'pointerdown');
 await page.locator('#ntvi-close').click();
 assert.equal((await messages(page)).at(-1)[2],120);
 assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('cifras-midi-destination-v1')).velocity),91);
 assert.deepEqual(errors,[]);
 await context.close();

 for(const [permission,expected] of [['denied','NotAllowedError'],['empty','Nenhuma saída MIDI'],['unavailable','Web MIDI indisponível']]){
  const screen=await scenario(browser,permission);
  await screen.page.locator('#ntvi-midi-toggle').click();
  await screen.page.locator(midiId('destination')).selectOption('app');
  await waitText(screen.page,midiId('state'),expected);
  await screen.page.getByText('Diagnóstico MIDI',{exact:true}).click();
  await screen.page.locator(midiId('test')).click();
  assert.deepEqual(await messages(screen.page),[]);
  assert.match(await screen.page.locator(midiId('log')).inputValue(),/Erro/);
  assert.deepEqual(screen.errors,[]);
  await screen.context.close();
 }
 const lan=await scenario(browser,'granted',true);
 await lan.page.locator('#ntvi-network-toggle').click();
 await lan.page.locator('#ntvi-offer').click();
 await lan.page.waitForFunction(()=>window.midiChannel?.readyState==='open');
 assert.match(await lan.page.locator('#ntvi-sdp').inputValue(),/"type":"offer"/);
 await lan.page.locator('#ntvi-network-toggle').click();
 await pointer(lan.page,60,9,'pointerdown');
 await pointer(lan.page,60,9,'pointerup');
 assert.deepEqual(await lan.page.evaluate(()=>window.midiNetwork),[[0x90,60,100],[0x80,60,0]]);
 await lan.page.locator('#ntvi-midi-toggle').click();
 await lan.page.locator(midiId('destination')).selectOption('app');
 await lan.page.locator(midiId('output-port')).selectOption('virtual');
 await waitText(lan.page,midiId('state'),'Porta aberta');
 const inputButton=lan.page.locator('#ntvi-midi-input-toggle');
 const outputButton=lan.page.locator('#ntvi-midi-toggle');
 assert.equal(await lan.page.locator(midiId('input-port')).isVisible(),false);
 await inputButton.click();
 assert.equal(await inputButton.getAttribute('aria-expanded'),'true');
 assert.equal(await outputButton.getAttribute('aria-expanded'),'false');
 assert.equal(await lan.page.locator(midiId('destination')).isVisible(),false);
 assert.equal(await lan.page.locator(midiId('refresh')).isVisible(),true);
 await lan.page.locator(midiId('input-port')).selectOption('input');
 await outputButton.click();
 assert.equal(await lan.page.locator(midiId('output-port')).inputValue(),'virtual');
 assert.equal(await lan.page.locator(midiId('input-port')).isVisible(),false);
 await inputButton.click();
 assert.equal(await lan.page.locator(midiId('input-port')).inputValue(),'input');
 await lan.page.locator(midiId('input-port')).press('Escape');
 assert.equal(await inputButton.getAttribute('aria-expanded'),'false');
 assert.equal(await inputButton.evaluate(el=>document.activeElement===el),true);
 await inputButton.click();
 await lan.page.getByText('Diagnóstico MIDI',{exact:true}).click();
 const beforeInput=await lan.page.evaluate(()=>window.audioCalls.starts);
 await lan.page.evaluate(()=>{
  const input=midiFixture.inputs.get('input');
  input.onmidimessage({data:new Uint8Array([0x91,62,84])});
 });
 assert.equal(await lan.page.locator('[data-note="62"]').evaluate(el=>el.classList.contains('active')),true);
 assert.ok(await lan.page.evaluate(()=>window.audioCalls.starts)>beforeInput);
 assert.match(await lan.page.locator(midiId('log')).inputValue(),/Recebido de Teclado USB .*91 3E 54/);
 await lan.page.evaluate(()=>midiFixture.inputs.get('input').onmidimessage({data:new Uint8Array([0x91,62,0])}));
 assert.equal(await lan.page.locator('[data-note="62"]').evaluate(el=>el.classList.contains('active')),false);
 assert.equal((await lan.page.evaluate(()=>window.midiNetwork)).length,2);
 await lan.page.locator(midiId('input-route')).selectOption('lan');
 await lan.page.evaluate(()=>{
  const input=midiFixture.inputs.get('input');
  input.onmidimessage({data:new Uint8Array([0x91,62,84])});
  input.onmidimessage({data:new Uint8Array([0x81,62,0])});
  midiChannel.onmessage({data:JSON.stringify({midi:[0x92,65,105]})});
  midiChannel.onmessage({data:JSON.stringify({midi:[0x82,65,0]})});
 });
 assert.deepEqual((await lan.page.evaluate(()=>window.midiNetwork)).slice(-2),[[0x91,62,84],[0x81,62,0]]);
 assert.deepEqual(await messages(lan.page),[['virtual',0x92,65,105],['virtual',0x82,65,0]]);
 assert.deepEqual(lan.errors,[]);
 await lan.context.close();
 const ble=await scenario(browser,'unavailable',false,true);
 await ble.page.locator('#ntvi-midi-toggle').click();
 await ble.page.locator(midiId('destination')).selectOption('ble');
 await ble.page.locator(midiId('ble-connect')).click();
 await waitText(ble.page,midiId('state'),'iPhone simulado');
 assert.deepEqual(await ble.page.evaluate(()=>bleFixture.calls),[
  {filters:[{services:['03b80e5a-ede8-4b33-a751-6ce34ec4c700']}]},
  '03b80e5a-ede8-4b33-a751-6ce34ec4c700','7772e5db-3868-4112-a1a9-f2669d106bf3',
  'read','notify'
 ]);
 await ble.page.locator(midiId('monitor')).uncheck();
 await ble.page.getByText('Diagnóstico MIDI',{exact:true}).click();
 await ble.page.locator(midiId('test')).click();
 await ble.page.waitForFunction(()=>bleFixture.packets.length===2);
 const packets=await ble.page.evaluate(()=>bleFixture.packets);
 assert.ok(packets.every(bytes=>(bytes[0]&0xc0)===0x80&&(bytes[1]&0x80)===0x80));
 assert.deepEqual(packets.map(bytes=>bytes.slice(2)),[[0x90,60,100],[0x80,60,0]]);
 await ble.page.locator('#ntvi-midi-input-toggle').click();
 assert.equal(await ble.page.locator(midiId('input-port')).inputValue(),'cifras-ble-direct');
 await ble.page.locator(midiId('input-route')).selectOption('observe');
 await ble.page.evaluate(()=>bleFixture.notify([0x80,0x81,0x90,60,100,64,90,0x82,67,80,0x83,0x80,60,0,64,0,67,0]));
 await waitText(ble.page,midiId('received'),'80 43 00');
 assert.match(await ble.page.locator(midiId('log')).inputValue(),/Recebido de iPhone simulado .*90 40 5A/);
 assert.equal(await ble.page.evaluate(()=>bleFixture.packets.length),2);
 await ble.page.locator(midiId('input-route')).selectOption('synth');
 await ble.page.locator('#ntvi-midi-input-toggle').click();
 await ble.page.locator('#ntvi-quick-edit').click();
 await ble.page.locator('#ntvi-quick-name').fill('Piano Bluetooth');
 await ble.page.locator('#ntvi-quick-save').click();
 await ble.page.locator('#ntvi-preset').selectOption('organ');
 await ble.page.locator('#ntvi-midi-input-toggle').click();
 await ble.page.evaluate(()=>bleFixture.notify([0x80,0x81,0xc0,0]));
 assert.equal(await ble.page.locator('#ntvi-preset').inputValue(),'piano');
 assert.equal(await ble.page.evaluate(()=>bleFixture.packets.length),2);

 await ble.page.evaluate(()=>bleFixture.notify([0x80,0x81,0x90,60,100,64,90,67,80]));
 assert.match(await ble.page.locator('#ntvi-harmony-name').textContent(),/Dó maior/);
 await ble.page.evaluate(()=>bleFixture.notify([0x80,0x82,0x80,60,0,64,0,67,0]));
 await ble.page.locator(midiId('chord')).click();
 await ble.page.waitForFunction(()=>bleFixture.packets.length>=5);
 await ble.page.locator('#ntvi-midi-toggle').click();
 await ble.page.locator(midiId('ble-connect')).click();
 await ble.page.waitForFunction(()=>!bleFixture.device.gatt.connected);
 const stopped=await ble.page.evaluate(()=>bleFixture.packets.slice(-3).map(bytes=>bytes.slice(2)));
 assert.deepEqual(stopped,[[0xB0,64,0],[0xB0,123,0],[0xB0,120,0]]);
 await ble.page.locator(midiId('ble-connect')).click();
 await waitText(ble.page,midiId('state'),'iPhone simulado');
 await ble.page.evaluate(()=>bleFixture.device.gatt.disconnect());
 await waitText(ble.page,midiId('state'),'Bluetooth MIDI desconectado');
 assert.deepEqual(ble.errors,[]);
 await ble.context.close();
 const bass=await scenario(browser);
 const timbre=bass.page.locator('#ntvi-preset');
 const range=bass.page.locator('#ntvi-oct-label');
 await bass.page.locator('#ntvi-oct-up').click();
 assert.equal(await range.textContent(),'C4–B5');
 await timbre.selectOption('bass');
 const neck=bass.page.getByRole('group',{name:'Braço do contrabaixo, cinco cordas e 20 casas'});
 const fret=(string,position)=>neck.locator('[data-string="'+string+'"][data-fret="'+position+'"]');
 assert.equal(await neck.getByRole('button').count(),105);
 assert.equal(await bass.page.locator('#ntvi-octave').isVisible(),false);
 for(const [string,note] of [[5,'23'],[4,'28'],[3,'33'],[2,'38'],[1,'43']]){
  assert.equal(await fret(string,0).getAttribute('data-note'),note);
 }
 assert.equal(await fret(5,5).getAttribute('data-note'),'28');
 assert.equal(await fret(4,5).getAttribute('data-note'),'33');
 assert.equal(await fret(4,12).getAttribute('data-note'),'40');
 assert.equal(await fret(1,20).getAttribute('data-note'),'63');
 await fret(5,0).tap();
 await fret(4,0).tap();
 const touch=await bass.page.evaluate(()=>window.bassCalls);
 assert.equal(touch.waves,1);
 assert.ok(Math.abs(touch.frequencies[0]-30.8677)<0.01);
 assert.ok(Math.abs(touch.frequencies[1]-41.2034)<0.01);
 assert.equal(touch.releases,2);
 await bass.page.getByRole('button',{name:'Próximas casas',exact:true}).click();
 await bass.page.waitForFunction(()=>document.querySelector('.ntvi-fretboard-viewport').scrollLeft>0);
 assert.ok(await neck.evaluate(board=>{
  const viewport=board.parentElement.getBoundingClientRect();
  const label=board.querySelector('.ntvi-string-label').getBoundingClientRect();
  return label.left>=viewport.left-1&&label.right<viewport.right;
 }));
 await bass.page.locator('#ntvi-midi-toggle').click();
 await bass.page.locator(midiId('destination')).selectOption('app');
 await bass.page.locator(midiId('output-port')).selectOption('virtual');
 await waitText(bass.page,midiId('state'),'Porta aberta');
 await bass.page.locator(midiId('monitor')).uncheck();
 await bass.page.locator('#ntvi-midi-toggle').click();

 // Duas posições diferentes podem produzir a mesma nota. O envio só
 // encerra quando os dois dedos soltam.
 await fret(5,5).dispatchEvent('pointerdown',{pointerId:40,pointerType:'touch',bubbles:true,cancelable:true});
 await fret(4,0).dispatchEvent('pointerdown',{pointerId:41,pointerType:'touch',bubbles:true,cancelable:true});
 await fret(5,5).dispatchEvent('pointerup',{pointerId:40,pointerType:'touch',bubbles:true,cancelable:true});
 assert.deepEqual(await messages(bass.page),[['virtual',0x90,28,100]]);
 await fret(4,0).dispatchEvent('pointercancel',{pointerId:41,pointerType:'touch',bubbles:true,cancelable:true});
 assert.deepEqual(await messages(bass.page),[['virtual',0x90,28,100],['virtual',0x80,28,0]]);
 await fret(4,0).focus();
 await bass.page.keyboard.press('ArrowRight');
 assert.equal(await bass.page.evaluate(()=>document.activeElement.dataset.fret),'1');
 await bass.page.keyboard.press('Enter');
 assert.deepEqual((await messages(bass.page)).slice(-2),[['virtual',0x90,29,100],['virtual',0x80,29,0]]);
 await bass.page.getByRole('button',{name:'Mostrar teclas',exact:true}).click();
 assert.equal(await range.textContent(),'C1–B2');
 await bass.page.locator('#ntvi-oct-up').click();
 await timbre.selectOption('piano');
 assert.equal(await range.textContent(),'C4–B5');
 await timbre.selectOption('bass');
 assert.equal(await range.textContent(),'C2–B3');
 await bass.page.locator('#ntvi-midi-toggle').click();
 await bass.page.locator(midiId('destination')).selectOption('internal');
 await bass.page.locator('#ntvi-midi-input-toggle').click();
 await bass.page.locator(midiId('input-port')).selectOption('input');
 async function playBassFromMidi(velocity){
  return bass.page.evaluate(velocity=>{
   const input=window.midiFixture.inputs.get('input');
   const offset=window.bassCalls.levels.length;
   input.onmidimessage({data:new Uint8Array([0x90,28,velocity])});
   const level=Math.max(...window.bassCalls.levels.slice(offset));
   input.onmidimessage({data:new Uint8Array([0x80,28,0])});
   return level;
  },velocity);
 }
 const soft=await playBassFromMidi(35);
 const strong=await playBassFromMidi(115);
 assert.ok(soft>0&&strong>soft*3);
 const fromMidi=await bass.page.evaluate(()=>window.bassCalls);
 assert.equal(fromMidi.waves,1,'a mesma forma de onda é reutilizada no contexto');
 assert.equal(fromMidi.frequencies.length,4);
 assert.ok(fromMidi.frequencies.slice(1).every(frequency=>Math.abs(frequency-41.2034)<0.01));
 assert.equal(fromMidi.releases,4);
 assert.deepEqual(bass.errors,[]);
 await bass.context.close();
 await checkQuickPresets(browser);
 await checkTranspose(browser);
 await checkInstruments(browser);
 await checkEditableSynth(browser);
 await checkSongSequencer(browser);
 await checkAudioRouting(browser);
 await checkRtp(browser);
 console.log('MIDI, RTP, instrumentos, editor de synth, presets e rotas de áudio verificados.');
}

async function checkQuickPresets(browser){
 const {page,context,errors}=await scenario(browser);
 const timbre=page.locator('#ntvi-preset');
 const effects=['volume','reverb','chorus','delay'];
 const names=()=>page.locator('#ntvi-quick-pads button').allTextContents();
 assert.deepEqual(await names(),['Pad 1','Pad 2','Pad 3','Pad 4']);
 const save=async(index,name,tone,values,patch)=>{
  await timbre.selectOption(tone);
  await page.evaluate(({effects,values,patch})=>{
   effects.forEach((key,i)=>{const el=document.getElementById('ntvi-'+key);el.value=String(values[i]);el.dispatchEvent(new Event('input'))});
   if(patch){const field=document.querySelector('#ntvi-synth-cutoff');field.value=String(patch);field.dispatchEvent(new Event('input'))}
  },{effects,values,patch});
  if(tone==='synth')await page.locator('#ntvi-synth-toggle').click();
  await page.locator('#ntvi-quick-edit').click();
  await page.locator('#ntvi-quick-slot').selectOption(String(index));
  await page.locator('#ntvi-quick-name').fill(name);
  await page.locator('#ntvi-quick-save').click();
 };
 await save(0,'Piano limpo','piano',[74,12,8,0]);
 await save(1,'Synth solo','synth',[61,57,22,30],1350);
 assert.deepEqual(await names(),['Piano limpo','Synth solo','Pad 3','Pad 4']);
 assert.equal(await page.locator('#ntvi-quick-panel').isVisible(),false);
 await page.locator('#ntvi-quick-pad-1').click();
 assert.equal(await timbre.inputValue(),'piano');
 await page.locator('#ntvi-midi-input-toggle').click();
 await page.locator(midiId('refresh')).click();
 await page.locator(midiId('input-port')).selectOption('input');
 await page.locator(midiId('input-route')).selectOption('synth');
 const program=number=>page.evaluate(number=>midiFixture.inputs.get('input').onmidimessage({data:new Uint8Array([0xc0,number])}),number);
 await program(1);
 assert.equal(await timbre.inputValue(),'synth');
 assert.equal(await page.locator('#ntvi-quick-pad-2').getAttribute('aria-pressed'),'true');
 for(const [i,key] of effects.entries())assert.equal(await page.locator('#ntvi-'+key).inputValue(),String([61,57,22,30][i]));
 assert.equal(await page.locator('#ntvi-synth-cutoff').inputValue(),'1350');
 assert.equal(await page.locator('#ntvi-midi-input-toggle').getAttribute('aria-expanded'),'true');
 await program(4);assert.equal(await timbre.inputValue(),'synth');
 await page.locator(midiId('input-route')).selectOption('observe');
 await program(0);assert.equal(await timbre.inputValue(),'synth');
 await page.locator(midiId('input-route')).selectOption('synth');
 await program(0);assert.equal(await timbre.inputValue(),'piano');
 assert.deepEqual(await messages(page),[]);
 await page.reload();
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 assert.deepEqual(await names(),['Piano limpo','Synth solo','Pad 3','Pad 4']);
 await page.locator('#ntvi-quick-pad-2').click();
 assert.equal(await timbre.inputValue(),'synth');
 assert.equal(await page.locator('#ntvi-synth-cutoff').inputValue(),'1350');
 assert.deepEqual(errors,[]);
 await context.close();
}

async function checkTranspose(browser){
 const {page,context,errors}=await scenario(browser);
 const up=page.locator('#ntvi-transpose-up'), down=page.locator('#ntvi-transpose-down'), reset=page.locator('#ntvi-transpose-reset');
 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('destination')).selectOption('app');
 await page.locator(midiId('output-port')).selectOption('virtual');
 await waitText(page,midiId('state'),'Porta aberta');
 await page.locator(midiId('monitor')).uncheck();
 await page.locator('#ntvi-midi-toggle').click();
 await pointer(page,60,313,'pointerdown');
 await up.click();
 assert.equal(await reset.textContent(),'+1');
 assert.deepEqual((await messages(page)).slice(0,2),[['virtual',0x90,60,100],['virtual',0x80,60,0]]);
 for(const note of [61,65,68])await pointer(page,note,note+300,'pointerdown');
 assert.match(await page.locator('#ntvi-harmony-name').textContent(),/Dó♯ maior|Dó# maior/);
 for(const note of [61,65,68])await pointer(page,note,note+300,'pointerup');
 assert.deepEqual((await messages(page)).slice(-6).map(x=>x.slice(1)),[[0x90,61,100],[0x90,65,100],[0x90,68,100],[0x80,61,0],[0x80,65,0],[0x80,68,0]]);
 for(let i=0;i<11;i++)await up.click();
 assert.equal(await reset.textContent(),'+12');assert.equal(await up.isDisabled(),true);
 await page.locator('#ntvi-preset').selectOption('drums');
 assert.equal(await up.isVisible(),false);
 assert.equal(await page.locator('.ntvi-drum-pad[data-note="36"]').count(),1);
 await page.locator('#ntvi-preset').selectOption('guitar');
 assert.equal(await up.isVisible(),true);
 assert.equal(await page.locator('.ntvi-fret[data-string="1"][data-fret="0"]').getAttribute('data-note'),'76');
 await reset.click();await down.click();
 assert.equal(await reset.textContent(),'-1');
 assert.equal(await page.locator('.ntvi-fret[data-string="1"][data-fret="0"]').getAttribute('data-note'),'63');
 assert.deepEqual(errors,[]);
 await context.close();
}

async function checkInstruments(browser){
 const instruments=await scenario(browser);
 const page=instruments.page;
 const preset=page.locator('#ntvi-preset');
 await preset.selectOption('guitar');
 const guitar=page.getByRole('group',{name:'Braço da guitarra, seis cordas e 22 casas'});
 const strings=board=>board.locator('[data-fret="0"]').evaluateAll(frets=>frets.map(fret=>Number(fret.dataset.note)));
 const invert=page.getByRole('button',{name:'Inverter cordas'});
 assert.equal(await guitar.getByRole('button').count(),138);
 assert.deepEqual(await strings(guitar),[64,59,55,50,45,40]);
 const lowE=guitar.locator('[data-string="6"][data-fret="0"]');
 await lowE.tap();
 assert.ok(Math.abs(await page.evaluate(()=>bassCalls.frequencies.at(-1))-82.4069)<0.01);
 await invert.click();
 assert.equal(await invert.getAttribute('aria-pressed'),'true');
 assert.deepEqual(await strings(guitar),[40,45,50,55,59,64]);
 assert.equal(await lowE.getAttribute('data-note'),'40');
 await lowE.focus();
 await page.keyboard.press('ArrowDown');
 assert.equal(await page.evaluate(()=>document.activeElement.dataset.note),'45');
 await preset.selectOption('bass');
 const bassBoard=page.getByRole('group',{name:'Braço do contrabaixo, cinco cordas e 20 casas'});
 assert.deepEqual(await strings(bassBoard),[23,28,33,38,43]);
 await page.reload();
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 await preset.selectOption('guitar');
 assert.deepEqual(await strings(guitar),[40,45,50,55,59,64]);
 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('destination')).selectOption('app');
 await page.locator(midiId('output-port')).selectOption('virtual');
 await waitText(page,midiId('state'),'Porta aberta');
 await page.locator(midiId('channel')).selectOption({value:'4'});
 await page.locator(midiId('monitor')).check();
 await page.locator('#ntvi-midi-toggle').click();
 await lowE.tap();
 assert.deepEqual((await messages(page)).slice(-2),[['virtual',0x94,40,100],['virtual',0x84,40,0]]);
 await preset.selectOption('drums');
 assert.equal(await invert.isVisible(),false);
 const kit=page.getByRole('group',{name:'Peças da bateria'});
 assert.equal(await kit.getByRole('button').count(),10);
 assert.ok(await kit.evaluate(board=>board.scrollWidth<=board.parentElement.clientWidth));
 await page.locator('#ntvi-midi-toggle').click();
 assert.equal(await page.locator(midiId('channel')).inputValue(),'9');
 assert.equal(await page.locator(midiId('channel')).isDisabled(),true);
 await page.locator('#ntvi-midi-toggle').click();
 await page.evaluate(()=>{
  window.noiseStarts=0;
  const create=AudioContext.prototype.createBufferSource;
  AudioContext.prototype.createBufferSource=function(){
   const source=create.call(this);
   const start=source.start.bind(source);
   source.start=(...args)=>{window.noiseStarts++;return start(...args)};
   return source;
  };
 });
 const beforeKick=await page.evaluate(()=>audioCalls.starts);
 await kit.getByRole('button',{name:/Bumbo/}).tap();
 assert.deepEqual((await messages(page)).slice(-2),[['virtual',0x99,36,100],['virtual',0x89,36,0]]);
 assert.equal(await page.evaluate(()=>audioCalls.starts),beforeKick+1);
 await kit.getByRole('button',{name:/Chimbal aberto/}).tap();
 await kit.getByRole('button',{name:/Chimbal fechado/}).tap();
 assert.equal(await page.evaluate(()=>noiseStarts),3);
 assert.match(await page.locator('#ntvi-note').textContent(),/Chimbal fechado/);
 await preset.selectOption('guitar');
 assert.equal(await page.locator(midiId('channel')).inputValue(),'4');
 assert.equal(await page.locator(midiId('channel')).isDisabled(),false);
 assert.deepEqual(instruments.errors,[]);
 await instruments.context.close();
}

async function checkRtp(browser){
 const {page,context,errors}=await scenario(browser,'unavailable');
 const prefix='wss://192.168.200.10:8765/rtp/';
 const invite=prefix+'ponte-exemplo-com-24-caracteres';
 const address=page.locator(midiId('rtp-address'));
 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('destination')).selectOption('rtp');
 assert.equal(await address.getAttribute('type'),'url');
 assert.equal(await address.inputValue(),'wss://192.168.200.10:5004');
 await address.fill('wss://192.168.200.11:5004');
 await address.press('Tab');
 await page.reload();
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 await page.locator('#ntvi-midi-toggle').click();
 assert.equal(await address.inputValue(),'wss://192.168.200.11:5004');
 await page.locator(midiId('destination')).selectOption('internal');
 await context.addInitScript(()=>{
  window.rtpMessages=[];
  window.rtpClosed=false;
  window.WebSocket=class {
   static OPEN=1;
   readyState=0;
   constructor(url){
    window.rtpUrl=url;
    queueMicrotask(()=>{
     this.readyState=1;
     this.onopen?.();
    });
    window.finishRtpHandshake=()=>{
     this.onmessage({data:JSON.stringify({type:'ready',name:'Sessão de teste'})});
    };
    window.rejectRtpInvite=()=>{
     this.onmessage({data:JSON.stringify({type:'error',message:'Convite expirado.'})});
     this.close();
    };
   }
   send(bytes){window.rtpMessages.push([...bytes]);}
   close(){this.readyState=3;window.rtpClosed=true;this.onclose?.();}
  };
 });
 await page.goto(site+'#rtp='+encodeURIComponent(invite));
 await page.reload();
 assert.equal(await page.locator(midiId('destination')).inputValue(),'rtp');
 assert.equal(await page.locator(midiId('monitor')).isChecked(),false);
 assert.equal(await address.inputValue(),new URL(invite).origin);
 assert.equal(new URL(page.url()).hash,'');
 await address.fill('wss://192.168.200.11:5004');
 await page.locator(midiId('rtp-connect')).click();
 await waitText(page,midiId('state'),'Abra o atalho /rtp/conexao');
 assert.equal(await page.evaluate(()=>window.rtpUrl),undefined);
 await address.fill(new URL(invite).origin);
 await page.locator(midiId('rtp-connect')).click();
 await waitText(page,midiId('state'),'Ponte aberta.');
 await page.evaluate(()=>finishRtpHandshake());
 await waitText(page,midiId('state'),'RTP conectado à sessão');
 assert.equal(await page.evaluate(()=>rtpUrl),invite);
 await page.getByText('Diagnóstico MIDI',{exact:true}).click();
 await page.locator(midiId('test')).click();
 await page.waitForFunction(()=>rtpMessages.length===2);
 assert.deepEqual(await page.evaluate(()=>rtpMessages),[[0x90,60,100],[0x80,60,0]]);
 await page.locator('#ntvi-midi-toggle').click();
 await pointer(page,62,110,'pointerdown');
 await page.locator('#ntvi-midi-toggle').click();
 await page.locator(midiId('rtp-connect')).click();
 const sent=await page.evaluate(()=>rtpMessages);
 assert.deepEqual(sent.slice(2),[[0x90,62,100],[0x80,62,0],[0xb0,64,0],[0xb0,123,0],[0xb0,120,0]]);
 assert.equal(await page.evaluate(()=>rtpClosed),true);
 await page.locator(midiId('rtp-connect')).click();
 await waitText(page,midiId('state'),'Ponte aberta.');
 await page.evaluate(()=>rejectRtpInvite());
 await waitText(page,midiId('state'),'Convite expirado.');
 const embeddedOrigin='https://cifras-ponte.test:8765';
 const embeddedInvite='wss://cifras-ponte.test:8765/rtp/chave-do-convite-inserido-na-pagina';
 const embeddedPage=embeddedOrigin+'/controlador/chave-do-convite-inserido-na-pagina';
 await page.route(embeddedPage,route=>route.fulfill({contentType:'text/html; charset=utf-8',
  body:html.replace('<head>', '<head><base href="/"><meta name="cifras-rtp-invite" content="'+embeddedInvite+'">')
 }));
 await page.goto(embeddedPage);
 await waitText(page,midiId('state'),'Convite carregado.');
 assert.equal(await address.inputValue(),'wss://cifras-ponte.test:8765');
 assert.equal(page.url(),embeddedOrigin+'/cifras.html');
 await page.locator(midiId('rtp-connect')).click();
 await waitText(page,midiId('state'),'Ponte aberta.');
 assert.equal(await page.evaluate(()=>rtpUrl),embeddedInvite);
 await page.evaluate(()=>finishRtpHandshake());
 await waitText(page,midiId('state'),'RTP conectado à sessão');
 const shortcut=embeddedOrigin+'/rtp/conexao';
 const sentHttps=[];
 await page.route(shortcut,route=>route.fulfill({contentType:'text/html; charset=utf-8',
  body:html.replace('<head>', '<head><base href="/"><meta name="cifras-rtp-invite" content="'+embeddedInvite+'">')
 }));
 await page.route(embeddedOrigin+'/rtp-http/**',route=>{
  const request=route.request();
  const path=new URL(request.url()).pathname;
  if(path.endsWith('/connect'))return route.fulfill({json:{type:'ready',id:'sessao-https',name:'Renan-Note'}});
  if(path.endsWith('/midi')&&request.postData())sentHttps.push(...request.postDataJSON());
  return route.fulfill({json:{type:'ok'}});
 });
 await page.goto(shortcut);
 await waitText(page,midiId('state'),'Convite carregado.');
 assert.equal(page.url(),shortcut);
 await page.locator(midiId('rtp-connect')).tap();
 await waitText(page,midiId('state'),'Renan-Note por HTTPS');
 await page.getByText('Diagnóstico MIDI',{exact:true}).click();
 await page.locator(midiId('test')).click();
 await page.waitForFunction(()=>document.querySelector('#ntvi-midi-log').value.includes('80 3C 00'));
 await Promise.all([page.waitForRequest(request=>request.url().endsWith('/rtp-http/sessao-https/close')),page.locator(midiId('rtp-connect')).click()]);
 assert.deepEqual(sentHttps.slice(0,2),[[0x90,60,100],[0x80,60,0]]);

 const publicCifras='https://renansc.github.io/Cifras/cifras.html';
 await page.route(publicCifras,route=>route.fulfill({contentType:'text/html; charset=utf-8',body:html}));
 await page.goto(publicCifras+'#reaper');
 await waitText(page,midiId('state'),'parear com a ponte neste painel');
 assert.equal(await address.inputValue(),'wss://192.168.200.10:8765');
 await page.locator(midiId('rtp-connect')).click();
 await waitText(page,midiId('state'),'Ponte aberta.');
 assert.equal(await page.evaluate(()=>rtpUrl),'wss://192.168.200.10:8765/rtp/parear');
 await page.evaluate(()=>finishRtpHandshake());
 await waitText(page,midiId('state'),'Sessão de teste');
 assert.equal(page.url(),publicCifras);
 await page.locator(midiId('rtp-connect')).click();
 assert.deepEqual(errors,[]);
 await context.close();
}

async function checkEditableSynth(browser){
 const {context,page,errors}=await scenario(browser);
 const editor=page.getByRole('region',{name:'Editor de sintetizador'});
 const preset=page.locator('#ntvi-preset');
 await preset.selectOption('synth');
 assert.equal(await editor.isVisible(),true);
 assert.ok((await page.locator('#ntvi-keyboard').boundingBox()).height>=45);
 await editor.locator('#ntvi-synth-wave1').selectOption('square');
 const editNumber=(field,value)=>editor.locator('#ntvi-synth-'+field).evaluate((input,value)=>{
  input.value=value;
  input.dispatchEvent(new Event('input',{bubbles:true}));
  input.dispatchEvent(new Event('change',{bubbles:true}));
 },value);
 await editNumber('cutoff',1200);
 await editNumber('attack',250);
 await page.evaluate(()=>{
  window.synthOscillators=[];
  const make=AudioContext.prototype.createOscillator;
  AudioContext.prototype.createOscillator=function(){
   const node=make.call(this);
   const start=node.start.bind(node);
   node.start=(...args)=>{synthOscillators.push(node);start(...args)};
   return node;
  };
 });
 await editor.getByRole('button',{name:'Ouvir Dó'}).click();
 assert.deepEqual(await page.evaluate(()=>synthOscillators.slice(-2).map(osc=>osc.type)),['square','triangle']);
 await editor.locator('#ntvi-synth-wave1').selectOption('sine');
 assert.equal(await page.evaluate(()=>synthOscillators.at(-2).type),'sine');

 await editor.locator('#ntvi-synth-name').fill('Meu primeiro timbre');
 await editor.getByRole('button',{name:'Salvar timbre'}).click();
 await waitText(page,'#ntvi-synth-status','Timbre salvo');
 await editor.locator('#ntvi-synth-presets').selectOption('factory:3');
 assert.equal(await editor.locator('#ntvi-synth-attack').inputValue(),'720');
 await editor.locator('#ntvi-synth-presets').selectOption('saved:Meu primeiro timbre');
 assert.equal(await editor.locator('#ntvi-synth-wave1').inputValue(),'sine');
 assert.equal(await editor.locator('#ntvi-synth-cutoff').inputValue(),'1200');

 const download=page.waitForEvent('download');
 await page.evaluate(()=>backup());
 const exported=JSON.parse(fs.readFileSync(await (await download).path(),'utf8'));
 assert.equal(exported.settings.synth.presets[0].name,'Meu primeiro timbre');
 assert.equal(exported.settings.synth.presets[0].patch.attack,250);

 await page.reload();
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 await preset.selectOption('synth');
 assert.equal(await editor.locator('#ntvi-synth-presets').inputValue(),'saved:Meu primeiro timbre');
 assert.equal(await editor.locator('#ntvi-synth-cutoff').inputValue(),'1200');
 await page.evaluate(()=>{
  window.synthOffline=[];
  const make=OfflineAudioContext.prototype.createOscillator;
  OfflineAudioContext.prototype.createOscillator=function(){
   const node=make.call(this);
   const start=node.start.bind(node);
   node.start=(...args)=>{synthOffline.push(node.type);start(...args)};
   return node;
  };
  HTMLMediaElement.prototype.play=function(){return Promise.resolve()};
 });
 await page.locator('#ntvi-audio-toggle').click();
 await page.locator('#ntvi-audio-route').selectOption('files');
 await page.locator('#ntvi-audio-toggle').click();
 await page.locator('#ntvi-synth-toggle').click();
 await editor.getByRole('button',{name:'Ouvir Dó'}).click();
 await page.waitForFunction(()=>synthOffline.includes('sine'));
 await editor.locator('#ntvi-synth-wave1').selectOption('square');
 await editor.getByRole('button',{name:'Ouvir Dó'}).click();
 await page.waitForFunction(()=>synthOffline.includes('square'));
 assert.deepEqual(errors,[]);
 await context.close();
}

async function checkSongSequencer(browser){
 const {context,page,errors}=await scenario(browser);
 const preset=page.locator('#ntvi-preset');
 await preset.selectOption('organ');
 await page.locator('#ntvi-close').click();
 await page.evaluate(()=>{
  const ids=['seq-test-a','seq-test-b'];
  db.songs.push(...ids.map((id,index)=>({id,title:'Sequência '+index,artist:'Teste',key:'C',text:'@ C'})));
  db.reps.push({id:'seq-test',name:'Sequenciador',songs:ids});
  window.ntRestoreSynth({presets:[
   {name:'Baixo para cifra',patch:{wave1:'triangle'}},
   {name:'Solo para cifra',patch:{wave1:'square',wave2:'sine'}}
  ]});
  stage(ids[0],'seq-test');
 });
 await page.getByRole('button',{name:'Áudio',exact:true}).click();
 await page.locator('#ntp-instrument-open').click();
 assert.equal(await preset.inputValue(),'piano');
 await page.locator('#ntvi-seq-toggle').click();
 const toolbar=page.getByRole('region',{name:'Timbres da cifra e sequenciador'});
 const buttons=page.getByRole('group',{name:'Pads de timbre da cifra'}).getByRole('button');
 const arp=page.locator('#ntvi-live-arp');
 assert.equal(await buttons.count(),4);
 assert.ok(await buttons.nth(3).isDisabled());
 const winds=['flute','clarinet','alto-sax','trumpet','trombone'];
 assert.deepEqual(await preset.locator('optgroup[label="Sopros"] option').evaluateAll(options=>options.map(o=>o.value)),winds);
 for(const wind of winds){
  await toolbar.getByLabel('Pad 1',{exact:true}).selectOption('inst:'+wind);
  await buttons.first().click();
  assert.equal(await preset.inputValue(),wind);
  const before=await page.evaluate(()=>bassCalls.releases);
  await pointer(page,60,68,'pointerdown');
  await pointer(page,60,68,'pointerup');
  assert.equal(await page.evaluate(()=>bassCalls.releases),before+1);
 }
 const assignments=['saved:Baixo para cifra','inst:strings','factory:2','saved:Solo para cifra'];
 for(const [index,value] of assignments.entries()){
  await toolbar.getByLabel('Pad '+(index+1),{exact:true}).selectOption(value);
 }
 await toolbar.getByLabel('Arpejador do Pad 4').check();
 await page.locator('#ntvi-seq-toggle').click();
 for(const [index,tone] of ['synth','strings','synth','synth'].entries()){
  await buttons.nth(index).click();
  assert.equal(await preset.inputValue(),tone);
  assert.equal(await buttons.nth(index).getAttribute('aria-pressed'),'true');
  assert.equal(await arp.getAttribute('aria-pressed'),String(index===3));
 }
 assert.equal(await page.locator('#ntvi-synth-presets').inputValue(),assignments[3]);
 await pointer(page,60,68,'pointerdown');
 await pointer(page,64,69,'pointerdown');
 await page.waitForFunction(()=>document.querySelector('#ntvi-seq-position').textContent==='E4');
 await buttons.first().click();
 await pointer(page,60,68,'pointerup');
 await pointer(page,64,69,'pointerup');
 assert.equal(await arp.getAttribute('aria-pressed'),'false');
 assert.equal(await page.locator('#ntvi-seq-position').textContent(),'');
 await page.locator('#ntvi-seq-toggle').click();
 await toolbar.getByLabel('Timbre ao abrir').selectOption('saved:Baixo para cifra');
 await toolbar.getByText('Sequência de notas',{exact:true}).click();
 await toolbar.getByLabel('Timbre da sequência').selectOption('saved:Solo para cifra');
 assert.equal(await preset.inputValue(),'synth');
 assert.equal(await page.locator('#ntvi-synth-presets').inputValue(),'saved:Baixo para cifra');
 await toolbar.getByRole('button',{name:'Gravar pelas teclas'}).click();
 await pointer(page,60,70,'pointerdown');
 await pointer(page,60,70,'pointerup');
 await toolbar.getByRole('button',{name:'Adicionar pausa'}).click();
 await pointer(page,64,71,'pointerdown');
 await pointer(page,64,71,'pointerup');
 await toolbar.getByRole('button',{name:'Encerrar gravação'}).click();
 assert.equal(await toolbar.getByLabel('Notas').inputValue(),'C4 - E4');
 await toolbar.getByLabel('BPM').fill('220');
 await toolbar.getByLabel('BPM').press('Tab');
 await toolbar.getByLabel('Divisão').selectOption('4');
 await toolbar.getByLabel('Repetir').uncheck();

 await page.evaluate(()=>{
  window.sequenceWaves=[];
  const make=AudioContext.prototype.createOscillator;
  AudioContext.prototype.createOscillator=function(){
   const osc=make.call(this);
   const start=osc.start.bind(osc);
   osc.start=(...args)=>{sequenceWaves.push(osc.type);start(...args)};
   return osc;
  };
 });
 await toolbar.getByRole('button',{name:'Tocar',exact:true}).click();
 await page.waitForFunction(()=>sequenceWaves.length>=4);
 await toolbar.getByRole('button',{name:'Tocar',exact:true}).waitFor();
 assert.deepEqual(await page.evaluate(()=>sequenceWaves),['square','sine','square','sine']);
 assert.equal(await toolbar.locator('#ntvi-seq-position').textContent(),'');
 await toolbar.getByLabel('Modo').selectOption('arp');
 await toolbar.getByRole('button',{name:'Tocar',exact:true}).click();
 await pointer(page,60,72,'pointerdown');
 await pointer(page,64,73,'pointerdown');
 await page.waitForFunction(()=>sequenceWaves.length>=8);
 await pointer(page,60,72,'pointerup');
 await pointer(page,64,73,'pointerup');
 assert.equal(await toolbar.locator('#ntvi-seq-position').textContent(),'');
 await toolbar.getByRole('button',{name:'Parar',exact:true}).click();

 await page.getByRole('button',{name:'Próxima',exact:true}).click();
 assert.equal(await preset.inputValue(),'piano');
 assert.equal(await page.locator('#ntvi-seq-song').textContent(),'Sequência 1');
 assert.equal(await page.locator('#ntvi-pads button:enabled').count(),0);
 await page.getByRole('button',{name:'Anterior',exact:true}).click();
 assert.equal(await preset.inputValue(),'synth');
 assert.equal(await page.locator('#ntvi-synth-presets').inputValue(),'saved:Baixo para cifra');
 assert.equal(await toolbar.getByLabel('Notas').inputValue(),'C4 - E4');
 const patch=await page.evaluate(()=>window.ntSongSynthBackup()['seq-test-a']);
 assert.equal(patch.openingTone,'saved:Baixo para cifra');
 assert.equal(patch.sequenceTone,'saved:Solo para cifra');
 assert.equal(patch.mode,'arp');
 assert.deepEqual(patch.pads,assignments.map((tone,index)=>({tone,arp:index===3})));
 await page.evaluate(()=>window.ntRestoreSongSynth({'seq-test-a':{pads:[
  {tone:'inst:pluck',arp:true},{tone:'saved:Ausente',arp:true}
 ]}}));
 assert.equal(await preset.inputValue(),'pluck');
 assert.equal(await arp.getAttribute('aria-pressed'),'true');
 assert.ok(await buttons.nth(1).isDisabled());
 await arp.click();
 assert.equal(await page.evaluate(()=>window.ntSongSynthBackup()['seq-test-a'].pads[0].arp),false);
 await page.evaluate(()=>window.ntRestoreSongSynth({'seq-test-a':{openingTone:'inst:grand',steps:'C4'}}));
 assert.equal(await preset.inputValue(),'grand');
 assert.ok(await buttons.first().isDisabled());

 await page.locator('#ntvi-close').click();
 await page.getByRole('button',{name:'Voltar',exact:true}).click();
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 assert.equal(await preset.inputValue(),'organ');
 assert.equal(await page.locator('#ntvi-seq-toggle').isVisible(),false);
 await arp.click();
 await pointer(page,60,80,'pointerdown');
 await pointer(page,64,81,'pointerdown');
 await page.waitForFunction(()=>document.querySelector('#ntvi-seq-position').textContent==='E4');
 await pointer(page,60,80,'pointerup');
 await pointer(page,64,81,'pointerup');
 assert.equal(await page.locator('#ntvi-seq-position').textContent(),'');
 assert.deepEqual(errors,[]);
 await context.close();
}

async function checkAudioRouting(browser){
 const routing=await scenario(browser);
 const audioPage=routing.page;
 await audioPage.evaluate(()=>{
  window.routes=[];
  window.mediaPlayers=[];
  const connect=AudioNode.prototype.connect;
  const disconnect=AudioNode.prototype.disconnect;
  AudioNode.prototype.connect=function(destination,...args){
   if(destination instanceof AudioDestinationNode)routes.push('connect-direct');
   if(destination instanceof MediaStreamAudioDestinationNode)routes.push('connect-media');
   return connect.call(this,destination,...args);
  };
  AudioNode.prototype.disconnect=function(...args){
   if(args[0] instanceof AudioDestinationNode)routes.push('disconnect-direct');
   if(args[0] instanceof MediaStreamAudioDestinationNode)routes.push('disconnect-media');
   return disconnect.apply(this,args);
  };
  const play=HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play=function(){
   if(this.srcObject instanceof MediaStream)mediaPlayers.push(this);
   return play.call(this);
  };
 });
 const route=audioPage.locator('#ntvi-audio-route');
 const testSound=audioPage.locator('#ntvi-audio-test');
 const audioStatus='#ntvi-audio-status';
 await audioPage.locator('#ntvi-audio-toggle').click();
 await testSound.click();
 await waitText(audioPage,audioStatus,'Teste de som · Áudio direto');
 assert.deepEqual(await audioPage.evaluate(()=>routes),['connect-direct']);
 await route.selectOption('media');
 await testSound.click();
 await waitText(audioPage,audioStatus,'Teste de som · Saída de mídia');
 await audioPage.waitForFunction(()=>mediaPlayers[0]&&!mediaPlayers[0].paused&&mediaPlayers[0].srcObject.active);
 assert.deepEqual(await audioPage.evaluate(()=>routes.slice(-2)),['disconnect-direct','connect-media']);
 await audioPage.locator('#ntvi-audio-reset').click();
 await audioPage.waitForFunction(()=>mediaPlayers.length===2&&mediaPlayers[0].srcObject===null&&mediaPlayers[1].srcObject.active);
 await audioPage.locator('#ntvi-midi-toggle').click();
 assert.equal(await testSound.isVisible(),false);
 await audioPage.locator('#ntvi-audio-toggle').click();
 await route.selectOption('direct');
 assert.deepEqual(await audioPage.evaluate(()=>routes.slice(-2)),['disconnect-media','connect-direct']);
 await audioPage.evaluate(()=>{
  HTMLMediaElement.prototype.play=()=>Promise.reject(new DOMException('Bloqueado','NotAllowedError'));
 });
 await route.selectOption('media');
 await waitText(audioPage,audioStatus,'Áudio direto retomado.');
 assert.equal(await route.inputValue(),'direct');
 assert.equal(await audioPage.evaluate(()=>localStorage.getItem('cifras-saida-de-audio')),'direct');
 await audioPage.reload();
 await audioPage.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 await audioPage.locator('#ntvi-audio-toggle').click();
 await audioPage.evaluate(()=>{
  window.filePlayers=[];
  window.audioContextCloses=0;
  const play=HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play=function(){
   if(this.src.startsWith('blob:'))filePlayers.push(this);
   return play.call(this);
  };
  const close=AudioContext.prototype.close;
  AudioContext.prototype.close=function(){
   window.audioContextCloses++;
   return close.call(this);
  };
 });
 await testSound.click();
 await waitText(audioPage,audioStatus,'Teste de som · Áudio direto');
 const oscillatorStarts=await audioPage.evaluate(()=>audioCalls.starts);
 await audioPage.locator('#ntvi-audio-file-test').click();
 await waitText(audioPage,audioStatus,'Teste de arquivo · três notas.');
 const fileTest=await audioPage.evaluate(async()=>{
  const player=filePlayers[0];
  const buffer=await fetch(player.src).then(response=>response.arrayBuffer());
  const header=new TextDecoder().decode(buffer.slice(0,4));
  const wave=new DataView(buffer);
  return {
   header,frequency:wave.getUint32(24,true),duration:player.duration,stream:player.srcObject,
   decodedBytes:wave.getUint32(40,true),closes:audioContextCloses,starts:audioCalls.starts
  };
 });
 assert.equal(fileTest.header,'RIFF');
 assert.equal(fileTest.frequency,24000);
 assert.ok(fileTest.duration>1&&fileTest.duration<2);
 assert.equal(fileTest.decodedBytes,Math.round(fileTest.frequency*fileTest.duration)*2);
 assert.equal(fileTest.stream,null);
 assert.equal(fileTest.closes,1);
 assert.equal(fileTest.starts,oscillatorStarts);
 await testSound.click();
 await waitText(audioPage,audioStatus,'Teste de som · Áudio direto');
 assert.equal(await audioPage.evaluate(()=>filePlayers[0].paused),true);
 const liveStarts=await audioPage.evaluate(()=>audioCalls.starts);
 await route.selectOption({value:'files'});
 assert.equal(await audioPage.locator('#ntvi-reverb').isDisabled(),true);
 assert.equal(await audioPage.locator('#ntvi-audio-files-help').isVisible(),true);
 await testSound.click();
 await waitText(audioPage,audioStatus,'Teste de som · Compatibilidade com fone');
 await audioPage.waitForFunction(()=>filePlayers.length>=3);
 assert.ok(await audioPage.evaluate(()=>filePlayers.slice(1).every(player=>player.srcObject===null)));
 assert.equal(await audioPage.evaluate(()=>audioCalls.starts),liveStarts);

 await audioPage.locator('#ntvi-audio-toggle').click();
 const preset=audioPage.locator('#ntvi-preset');
 await preset.selectOption('guitar');
 const string=audioPage.locator('[data-string="6"][data-fret="1"]');
 await audioPage.evaluate(()=>{filePlayers.length=0;});
 await string.focus();
 await audioPage.keyboard.down('Enter');
 await audioPage.waitForFunction(()=>filePlayers[0]?.currentTime>0);
 const pitch=await audioPage.evaluate(()=>filePlayers[0].playbackRate);
 assert.ok(Math.abs(pitch-2**(-1/12))<0.001);
 await audioPage.keyboard.up('Enter');
 await audioPage.waitForFunction(()=>filePlayers[0].paused&&filePlayers[0].getAttribute('src')===null);

 await preset.selectOption('drums');
 await audioPage.locator('.ntvi-drum-pad[data-note="46"]').tap();
 await audioPage.waitForFunction(()=>filePlayers[1]?.currentTime>0);
 await audioPage.locator('.ntvi-drum-pad[data-note="42"]').tap();
 await audioPage.waitForFunction(()=>filePlayers.length===3&&filePlayers[1].paused);
 assert.equal(await audioPage.evaluate(()=>audioCalls.starts),liveStarts);
 await preset.selectOption('bass');
 await audioPage.locator('#ntvi-midi-input-toggle').click();
 await audioPage.locator(midiId('refresh')).click();
 await audioPage.locator(midiId('input-port')).selectOption({value:'input'});
 await audioPage.locator('#ntvi-midi-input-toggle').click();
 await audioPage.evaluate(()=>{
  const input=midiFixture.inputs.get('input');
  input.onmidimessage({data:new Uint8Array([0x90,28,64])});
 });
 await audioPage.waitForFunction(()=>filePlayers.length===4&&filePlayers[3].currentTime>0);
 assert.ok(await audioPage.evaluate(()=>filePlayers[3].volume<0.51));
 await audioPage.evaluate(()=>{
  const input=midiFixture.inputs.get('input');
  input.onmidimessage({data:new Uint8Array([0x80,28,0])});
 });
 await audioPage.waitForFunction(()=>filePlayers[3].paused);
 await audioPage.locator('#ntvi-audio-toggle').click();
 assert.equal(await route.inputValue(),'files');
 await route.selectOption({value:'direct'});
 assert.equal(await audioPage.locator('#ntvi-reverb').isDisabled(),false);
 assert.equal(await audioPage.evaluate(()=>filePlayers.every(player=>player.paused)),true);
 assert.deepEqual(routing.errors,[]);
 await routing.context.close();
}

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CIFRAS_CHROMIUM||undefined});
 try{await run(browser)}finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
