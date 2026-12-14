// Usa duas sessões isoladas do Chromium e o serviço de sinalização local.
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const service = new URL(process.env.CIFRAS_LAN_TEST_URL || 'https://127.0.0.1:8766');
const pageUrl = service.origin + '/teste-cifras/';
const signalUrl = 'wss://' + service.host;
const html = fs.readFileSync(path.join(__dirname, '..', 'cifras.html'), 'utf8');

async function device(browser) {
 const context = await browser.newContext({ignoreHTTPSErrors:true, permissions:['camera','local-network-access'],serviceWorkers:'block'});
 await context.route(pageUrl, route=>route.fulfill({contentType:'text/html; charset=utf-8', body:html}));
 await context.route('**/Dados_App_Cifras.json*', route=>route.fulfill({status:404}));
 await context.addInitScript(()=>{
  localStorage.setItem('nt_navigation_mode','normal');
  window.BarcodeDetector=class { async detect(){return window.testQr?[{rawValue:window.testQr}]:[]} };
 });
 const page=await context.newPage();
 page.setDefaultTimeout(10000);
 await page.goto(pageUrl);
 await page.getByRole('button',{name:'Instrumento MIDI',exact:true}).click();
 await page.locator('#ntvi-network-toggle').click();
 await page.locator('#ntvi-signal-url').fill(signalUrl);
 await page.locator('#ntvi-save-signal').click();
 return page;
}

async function connected(page){
 await page.waitForFunction(()=>document.querySelector('#ntvi-net-state').textContent.includes('Canal MIDI da rede local aberto'),{},{timeout:25000});
}

async function sendNote(from,to,note){
 await from.locator('[data-note="'+note+'"]').first().dispatchEvent('pointerdown',{pointerId:42,button:0});
 try{await to.waitForFunction(n=>!!document.querySelector('#ntvi-keyboard [data-note="'+n+'"].active'),note)}
 finally{await from.locator('[data-note="'+note+'"]').first().dispatchEvent('pointerup',{pointerId:42,button:0})}
 await to.waitForFunction(n=>!document.querySelector('#ntvi-keyboard [data-note="'+n+'"].active'),note);
}

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CIFRAS_CHROMIUM||undefined,
  args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']});
 try{
  const host=await device(browser),tablet=await device(browser);
  await host.locator('#ntvi-offer').click();
  await host.waitForFunction(()=>document.querySelector('#ntvi-sdp').value.length>0);
  const invite=await host.locator('#ntvi-sdp').inputValue();
  // Segura a aplicação da resposta no anfitrião para verificar o ACK antes do canal abrir.
  await host.evaluate(()=>{
   const original=RTCPeerConnection.prototype.setRemoteDescription;
   RTCPeerConnection.prototype.setRemoteDescription=async function(description){
    if(description.type==='answer'){
     RTCPeerConnection.prototype.setRemoteDescription=original;
     await new Promise(resolve=>{window.continueAnswer=resolve});
    }
    return original.call(this,description);
   };
  });
  await tablet.evaluate(qr=>{window.testQr=qr},invite);
  await tablet.locator('#ntvi-scan').click();
  await tablet.waitForFunction(()=>document.querySelector('#ntvi-net-state').textContent.includes('Resposta entregue ao outro aparelho'));
  await host.waitForFunction(()=>typeof window.continueAnswer==='function');
  await host.evaluate(()=>window.continueAnswer());
  await Promise.all([connected(host),connected(tablet)]);
  await sendNote(tablet,host,60);
  await tablet.reload();
  await Promise.all([connected(host),connected(tablet)]);
  await sendNote(host,tablet,64);
  // Reabre um convite existente que ainda não concluiu a primeira conexão.
  for(const page of [host,tablet]){
   await page.evaluate(()=>{
    const key='cifras-midi-session-v1';
    const saved=JSON.parse(localStorage.getItem(key));
    localStorage.setItem(key,JSON.stringify({...saved,connected:false}));
   });
   await page.goto('about:blank');
  }
  await tablet.goto(pageUrl);
  await tablet.waitForFunction(()=>document.querySelector('#ntvi-net-state').textContent.includes('Aguardando o outro aparelho'));
  await host.goto(pageUrl);
  await Promise.all([connected(host),connected(tablet)]);
  await sendNote(tablet,host,67);
  console.log('QR, canal WebRTC, notas MIDI e retomada após recarregar e recuperação de convite incompleto verificados.');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
