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
  localStorage.setItem('nt_navigation_mode','normal');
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
   const characteristic={
    properties:{read:true,notify:true,writeWithoutResponse:true},
    async readValue(){calls.push('read');return new DataView(new ArrayBuffer(0))},
    async startNotifications(){calls.push('notify')},
    async writeValueWithoutResponse(bytes){
     await new Promise(resolve=>setTimeout(resolve,5));
     packets.push(Array.from(bytes));
    }
   };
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
   window.bleFixture={device,calls,packets};
  }
  window.midiFixture=midi;
  window.audioCalls={starts:0,stops:0};
  const original=AudioContext.prototype.createOscillator;
  AudioContext.prototype.createOscillator=function(){
   const oscillator=original.call(this);
   const start=oscillator.start.bind(oscillator),stop=oscillator.stop.bind(oscillator);
   oscillator.start=(...args)=>{window.audioCalls.starts++;return start(...args)};
   oscillator.stop=(...args)=>{window.audioCalls.stops++;return stop(...args)};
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
 await page.waitForFunction(({element,text})=>document.querySelector(element).textContent.includes(text),{element,text});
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
 await lan.page.locator(midiId('input-port')).selectOption('input');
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
 await ble.page.locator(midiId('chord')).click();
 await ble.page.waitForFunction(()=>bleFixture.packets.length>=5);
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
 console.log('MIDI: Web Audio, entrada do sintetizador, mensagens, diagnóstico, troca de porta, BLE e LAN simulados.');
}

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CIFRAS_CHROMIUM||undefined});
 try{await run(browser)}finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
