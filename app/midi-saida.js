/* NT_CIFRAS_MIDI_DESTINATION_V1 */
function ntCreateMidiDestination({stopPlaying, forwardInput, sendNetwork, networkReady, showNetwork, playTest, isPercussion}) {
 const $=id=>document.getElementById('ntvi-midi-'+id);
 const storageKey='cifras-midi-destination-v1';
 const physical=new Set(['app','usb','bluetooth']);
 const bleInputId='cifras-ble-direct';
 const publishedCifras=location.origin==='https://renansc.github.io'&&/^\/Cifras(?:\/|$)/i.test(location.pathname);
 const defaultRtpAddress=$('rtp-address').defaultValue;
 let saved={};
 try{saved=JSON.parse(localStorage.getItem(storageKey)||'{}')||{}}catch(_){}
 const oldOutput=localStorage.getItem('cifras-midi-output-id')||'';
 const oldInput=saved.input??localStorage.getItem('cifras-midi-input-id')??'';
 const savedRtpAddress=validRtpAddress(saved.rtpAddress)?.origin;
 const prefs={
  destination:saved.destination||(oldOutput?'app':localStorage.getItem('cifras-midi-session-v1')?'lan':'internal'),
  channel:Number.isInteger(saved.channel)&&saved.channel>=0&&saved.channel<16?saved.channel:0,
  monitor:saved.monitor!==false,
  input:oldInput,
  inputRoute:['synth','lan','both','observe'].includes(saved.inputRoute)?saved.inputRoute:oldInput?'lan':'synth',
  output:saved.output??oldOutput,
  rtpAddress:publishedCifras&&(!savedRtpAddress||savedRtpAddress===defaultRtpAddress)
   ?'wss://192.168.200.10:8765':savedRtpAddress||defaultRtpAddress,
  velocity:Number.isInteger(saved.velocity)&&saved.velocity>=1&&saved.velocity<=127?saved.velocity:100
 };
 const routes=['internal','app','usb','bluetooth','ble','lan','rtp'];
 if(!routes.includes(prefs.destination))prefs.destination='internal';
 let access=null,request=null,output=null,opening=null,openVersion=0,input=null,permission='não solicitada',lastError='',testTimer=null;
 let bleOutput=null,bleConnecting=false,bleError='';
 let rtpSocket=null,rtpOutput=null,rtpInvite=null,rtpMessage='';
 const log=[];
 let lastReceived='';
 const selectedBleInput=()=>prefs.input===bleInputId&&bleOutput?.receives;
 const destinations=new Map();
 const diagnostics=$('diagnostics');
 const hex=bytes=>bytes.map(b=>b.toString(16).padStart(2,'0').toUpperCase()).join(' ');
 const portName=port=>[port.name||'Dispositivo MIDI',port.manufacturer,port.id].filter(Boolean).join(' · ');
 const portInfo=port=>portName(port)+' · '+port.state+' / '+port.connection;
 const hasWebMidi=()=>typeof navigator.requestMIDIAccess==='function';
 const wantsPort=()=>physical.has(prefs.destination);
 const hasWebBluetooth=()=>typeof navigator.bluetooth?.requestDevice==='function';
 const monitor=()=>prefs.destination==='internal'||prefs.monitor;
 const channel=()=>isPercussion()?9:prefs.channel;
 const velocity=()=>prefs.velocity;
 function persist(){
  try{localStorage.setItem(storageKey,JSON.stringify(prefs))}
  catch(error){record('Preferência não salva: '+error.message)}
 }
 function record(message){
  log.push(new Date().toISOString()+' '+message);
  if(log.length>180)log.shift();
  if(diagnostics.open)$('log').value=log.join('\n');
 }
 function fail(message,error){
  lastError=message+(error?': '+error.name+' — '+error.message:'');
  record('Erro · '+lastError);
  refreshStatus();
 }
 function description(){
  if(prefs.destination==='internal')return 'Sintetizador interno selecionado.';
  if(prefs.destination==='lan')return networkReady()?'Canal MIDI da rede local aberto.':'Rede local: conecte os aparelhos pelo menu Wi-Fi.';
  if(prefs.destination==='rtp'){
   if(rtpOutput)return 'RTP conectado à sessão '+rtpOutput.name+(rtpOutput.https?' por HTTPS':'')+'. Confirme a entrada no REAPER.';
   if(rtpMessage)return rtpMessage;
   if(publishedCifras)return 'Conectar RTP abre a ponte local do REAPER.';
   return (
    rtpInvite?.origin===$('rtp-address').value
     ?'Convite carregado. Toque em Conectar RTP.'
     :'Abra o link do controlador para carregar o convite.'
   );
  }
  if(prefs.destination==='ble'){
   if(bleConnecting)return 'Aguardando a escolha ou o pareamento Bluetooth MIDI.';
   if(bleOutput)return portName(bleOutput)+' conectado · '+(bleOutput.receives?'envio e recepção MIDI.':'envio MIDI.');
   return bleError||'Anuncie o serviço MIDI no iPhone e toque em Conectar BLE direto.';
  }
  if(!hasWebMidi())return 'Web MIDI indisponível neste navegador ou contexto. Abra o site em HTTPS.';
  if(request)return 'Aguardando permissão MIDI.';
  if(!access)return lastError||'Autorize o MIDI para listar as saídas.';
  if(output)return 'Porta aberta: '+portName(output)+'. Confirme o som no sintetizador.';
  if(opening)return 'Abrindo '+portName(opening)+'…';
  if(prefs.output)return lastError||'A porta salva está indisponível. Escolha uma saída conectada.';
  return [...access.outputs.values()].some(p=>p.state==='connected')
   ?'Escolha a saída exposta ao navegador.'
   :'Nenhuma saída MIDI exposta ao navegador. Abra o sintetizador e atualize os dispositivos.';
 }
 function summary(){
  const platform=navigator.userAgentData?.platform||navigator.platform||'desconhecido';
  return [
   'Sistema: '+platform,
   'Navegador: '+navigator.userAgent,
   'Contexto seguro: '+(window.isSecureContext?'sim':'não'),
   'Web MIDI: '+(hasWebMidi()?'disponível':'indisponível'),
   'Permissão: '+permission,
   'Web Bluetooth: '+(hasWebBluetooth()?'disponível':'indisponível'),
   'Bluetooth direto: '+(bleOutput?portName(bleOutput):bleError||'sem conexão'),
   'Entradas: '+(access?[...access.inputs.values()].map(portInfo).join('\n  ')||'nenhuma':'não consultadas'),
   'Saídas: '+(access?[...access.outputs.values()].map(portInfo).join('\n  ')||'nenhuma':'não consultadas'),
   'Destino: '+$('destination').selectedOptions[0].textContent,
   'Dispositivo selecionado: '+(prefs.destination==='ble'?(bleOutput?portName(bleOutput):'nenhum'):(output?portInfo(output):prefs.output||'nenhum')),
   'Entrada selecionada: '+(selectedBleInput()?portName(bleOutput):input?portInfo(input):prefs.input||'nenhuma'),
   'Destino da entrada: '+$('input-route').selectedOptions[0].textContent,
   'Canal: '+(channel()+1)+(isPercussion()?' (bateria)':''),
   'Comunicação: '+description(),
   'Último erro: '+(lastError||'nenhum'),
   'Envio à porta ou ao canal não confirma recebimento nem produção de áudio.'
  ].join('\n');
 }
 function refreshStatus(){
  $('state').textContent=description();
  const drums=isPercussion();
  $('channel').value=channel();
  $('channel').disabled=drums;
  $('test').textContent=drums?'ENVIAR BUMBO':'ENVIAR C4';
  $('chord').textContent=drums?'TESTAR KIT':'TESTAR ACORDE';
  $('output-port').disabled=!access||!wantsPort();
  $('input-port').disabled=!access&&!bleOutput?.receives;
  $('received').textContent=lastReceived||'Aguardando uma mensagem na entrada selecionada.';
  $('open-network').hidden=prefs.destination!=='lan';
  $('rtp').hidden=prefs.destination!=='rtp';
  $('rtp-address').disabled=Boolean(rtpSocket);
  $('rtp-connect').textContent=rtpOutput?'DESCONECTAR RTP':rtpSocket?'CANCELAR CONEXÃO':'CONECTAR RTP';
  $('ble-connect').hidden=prefs.destination!=='ble';
  $('ble-connect').disabled=bleConnecting;
  $('ble-connect').textContent=bleOutput?'DESCONECTAR BLE':'CONECTAR BLE DIRETO';
  $('monitor').disabled=prefs.destination==='internal';
  $('monitor').checked=monitor();
  if(diagnostics.open)$('info').textContent=summary();
 }
 function populate(select,ports,selected,empty){
  select.replaceChildren(new Option(empty,''));
  for(const port of ports){
   const option=new Option(portInfo(port),port.id);
   option.disabled=port.state!=='connected';
   select.add(option);
  }
  if(selected&&![...select.options].some(option=>option.value===selected)){
   const unavailable=new Option((selected===bleInputId?'Bluetooth MIDI direto':selected)+' · indisponível',selected);
   unavailable.disabled=true;
   select.add(unavailable);
  }
  select.value=selected;
 }
 function bindInput(){
  const selected=access?.inputs.get(prefs.input);
  const next=selected?.state==='connected'?selected:null;
  if(next===input)return;
  if(input)input.onmidimessage=null;
  stopPlaying();
  input=next;
  if(input)input.onmidimessage=event=>receiveInput(Array.from(event.data),input);
 }
 function receiveInput(bytes,port){
  if(bytes[0]>=0x80&&bytes[0]<0xf0){
   lastReceived='Recebido de '+portName(port)+' · '+hex(bytes);
   record(lastReceived);
   if(diagnostics.open)$('received').textContent=lastReceived;
  }
  if(prefs.inputRoute!=='observe')forwardInput(bytes,prefs.inputRoute);
 }
 async function bindOutput(){
  const selected=wantsPort()?access?.outputs.get(prefs.output):null;
  const next=selected?.state==='connected'?selected:null;
  if(next&&(output===next||opening===next))return;
  if(!next&&!output&&!opening)return;
  // Stop against the old port before switching selection.
  if(output)stopPlaying();
  const version=++openVersion;
  output=null;
  opening=next;
  refreshStatus();
  if(!next)return;
  try{
   await next.open();
   if(version!==openVersion||next.state!=='connected')return;
   output=next;
   lastError='';
   record('Porta aberta · '+portInfo(next));
  }catch(error){
   if(version===openVersion)fail('Falha ao abrir '+portName(next),error);
  }finally{
   if(version===openVersion)opening=null;
   refreshStatus();
  }
 }
 function refreshPorts(){
  const inputs=[...(access?.inputs.values()||[])];
  if(bleOutput?.receives)inputs.push({id:bleInputId,name:bleOutput.name,manufacturer:bleOutput.manufacturer,state:bleOutput.state,connection:'open'});
  populate($('input-port'),inputs,prefs.input,'Sem entrada MIDI');
  bindInput();
  if(access){
   populate($('output-port'),access.outputs.values(),prefs.output,'Selecione uma saída MIDI');
   void bindOutput();
  }
  refreshStatus();
 }
 async function requestAccess(){
  if(!hasWebMidi()){
   permission='API indisponível';
   fail('Web MIDI indisponível. Verifique HTTPS e o suporte do navegador');
   return;
  }
  if(access){refreshPorts();return}
  if(request)return request;
  permission='aguardando resposta';
  request=(async()=>{
   try{
    access=await navigator.requestMIDIAccess({sysex:false});
    permission='concedida';
    lastError='';
    access.onstatechange=event=>{
     const port=event.port;
     if(port)record('Dispositivo MIDI · '+port.type+' · '+portInfo(port));
     refreshPorts();
    };
    record('Permissão concedida · '+access.inputs.size+' entrada(s), '+access.outputs.size+' saída(s)');
   }catch(error){
    permission=['NotAllowedError','SecurityError'].includes(error.name)?'negada ou bloqueada':'indisponível';
    fail('Falha ao solicitar acesso MIDI',error);
   }
  })();
  refreshStatus();
  await request;
  request=null;
  refreshPorts();
 }
 function route(){
  if(prefs.destination==='lan')return 'lan';
  if(prefs.destination==='ble')return bleOutput;
  if(prefs.destination==='rtp')return rtpOutput;
  if(wantsPort())return output;
  return null;
 }
 function transmit(target,bytes){
  try{
   const label=target==='lan'?'à rede local':'à porta '+portName(target);
   if(target==='lan'){
    if(!sendNetwork(bytes))throw new Error('canal de rede local fechado');
   }else{
    if(target.state!=='connected')throw new Error('porta desconectada');
    const pending=target.send(bytes);
    if(pending){
     pending.then(()=>record('Enviado '+label+' · '+hex(bytes)),
                  error=>fail('Falha no envio BLE MIDI '+hex(bytes),error));
     return true;
    }
   }
   record('Enviado '+label+' · '+hex(bytes));
   return true;
  }catch(error){
   fail('Falha no envio '+hex(bytes),error);
   return false;
  }
 }
 function sendTo(target,bytes){
  if(!target||!transmit(target,bytes))return false;
  const status=bytes[0]&0xf0;
  const key=bytes[0]&15;
  const state=destinations.get(target)||new Map();
  const held=state.get(key)||{notes:new Set(),sustain:false};
  if(status===0x90&&bytes[2]>0)held.notes.add(bytes[1]);
  if(status===0x80||(status===0x90&&bytes[2]===0))held.notes.delete(bytes[1]);
  if(status===0xb0&&bytes[1]===64)held.sustain=bytes[2]>=64;
  if(status===0xb0&&[120,123].includes(bytes[1]))held.notes.clear();
  if(held.notes.size||held.sustain)state.set(key,held);
  else state.delete(key);
  if(state.size)destinations.set(target,state);
  else destinations.delete(target);
  return true;
 }
 function send(status,...data){
  const target=route();
  if(!target&&wantsPort()&&!lastError)fail('Nenhuma porta MIDI aberta para envio');
  return sendTo(target,[status|channel(),...data]);
 }
 function stop(panic=false){
  if(testTimer){clearTimeout(testTimer);testTimer=null}
  const current=route();
  if(panic&&current&&(!destinations.has(current)||!destinations.get(current).has(channel()))){
   const state=destinations.get(current)||new Map();
   state.set(channel(),{notes:new Set(),sustain:false});
   destinations.set(current,state);
  }
  for(const [target,channels] of destinations){
   for(const [number,held] of channels){
    if(target==='lan'?!networkReady():target.state!=='connected'){
     record('Encerramento não entregue: '+(target==='lan'?'rede local fechada':portName(target)+' desconectada'));
     continue;
    }
    for(const note of held.notes)transmit(target,[0x80|number,note,0]);
    for(const control of [64,123,120])transmit(target,[0xb0|number,control,0]);
   }
  }
  destinations.clear();
  $('sustain').setAttribute('aria-pressed','false');
 }
 function changeDestination(value){
  if(!routes.includes(value))return;
  if(value!==prefs.destination){
   stopPlaying();
   if(bleOutput)void disconnectBle();
   if(rtpSocket)disconnectRtp();
   prefs.destination=value;
   $('destination').value=value;
   persist();
   record('Destino alterado · '+$('destination').selectedOptions[0].textContent);
  }
  refreshPorts();
  if(wantsPort())void requestAccess();
 }
 function disconnectRtp(){
  const socket=rtpSocket;
  rtpSocket=null;
  rtpOutput=null;
  rtpMessage='';
  socket.close();
  refreshStatus();
 }
 function validRtpAddress(value){
  try{
   const url=new URL(value);
   return (url.protocol==='wss:'&&!url.username&&!url.password&&!url.search&&!url.hash&&
           (url.pathname==='/'||/^\/rtp\/[A-Za-z0-9_-]{24,}$/.test(url.pathname)))?url:null;
  }catch{return null}
 }
 function rememberRtpAddress(url){
  $('rtp-address').value=url.origin;
  if(url.pathname!=='/'){
   rtpInvite=url;
   try{sessionStorage.setItem('cifras-rtp-invite',url.href)}catch{}
  }
  if(prefs.rtpAddress!==url.origin){
   prefs.rtpAddress=url.origin;
   persist();
  }
 }
 function isLocalRtpBridge(url){
  return location.protocol==='https:'&&url?.host===location.host;
 }
 async function connectRtpHttps(url){
  let id='',heartbeat=null,closed=false,sending=false;
  const queue=[];
  const headers={};
  if(rtpInvite?.origin===url.origin){
   headers['X-Cifras-RTP-Key']=rtpInvite.pathname.slice('/rtp/'.length);
  }
  const request=async(action,body,keepalive=false)=>{
   const abort=new AbortController();
   const deadline=setTimeout(()=>abort.abort(),action==='connect'?12000:5500);
   try{
    const response=await fetch('/rtp-http/'+action,{
     method:'POST',mode:'same-origin',credentials:'same-origin',
     headers,body:body?JSON.stringify(body):undefined,keepalive,signal:abort.signal
    });
    const data=await response.json();
    if(!response.ok)throw new Error(data.message||'Falha ao acessar a ponte HTTPS.');
    return data;
   }catch(error){
    if(error instanceof SyntaxError)throw new Error('A ponte não respondeu com a versão HTTPS esperada.');
    if(error.name==='AbortError'||error.name==='TypeError')throw new Error('Sem resposta da ponte HTTPS em '+url.host+'.');
    throw error;
   }finally{clearTimeout(deadline)}
  };
  const transport={
   close(){
    if(closed)return;
    closed=true;
    clearInterval(heartbeat);
    queue.length=0;
    if(id)void request(id+'/close',undefined,true).catch(()=>{});
   }
  };
  rtpSocket=transport;
  rtpMessage='Conectando à ponte por HTTPS…';
  refreshStatus();
  function failure(error){
   if(rtpSocket!==transport)return;
   if(rtpOutput)rtpOutput.state='disconnected';
   stopPlaying();
   disconnectRtp();
   rtpMessage=error.message;
   record('Erro RTP HTTPS · '+rtpMessage);
   refreshStatus();
  }
  async function flush(){
   try{
    while(!closed&&queue.length)await request(id+'/midi',queue.splice(0,32));
   }catch(error){failure(error)}
   finally{sending=false}
  }
  try{
   const reply=await request('connect');
   if(reply.type!=='ready'||typeof reply.name!=='string'||!(/^[\w-]+$/.test(reply.id||''))){
    throw new Error('A ponte não retornou uma sessão RTP válida.');
   }
   id=reply.id;
   if(closed||rtpSocket!==transport){
    void request(id+'/close',undefined,true).catch(()=>{});
    return;
   }
   rtpOutput={
    name:reply.name,state:'connected',https:true,
    send(bytes){
     if(queue.length>=128){failure(new Error('A conexão ficou lenta. Toque em Conectar RTP novamente.'));return}
     queue.push(bytes);
     if(!sending){
      sending=true;
      queueMicrotask(flush);
     }
    }
   };
   heartbeat=setInterval(()=>{void request(id+'/midi').catch(failure);},8000);
   rtpMessage='';
   record('RTP conectado por HTTPS · '+reply.name);
   refreshStatus();
  }catch(error){failure(error)}
 }
 function toggleRtp(){
  if(rtpSocket){
   stopPlaying();
   disconnectRtp();
   return;
  }
  const url=validRtpAddress($('rtp-address').value.trim());
  if(url)rememberRtpAddress(url);
  const local=isLocalRtpBridge(url);
  if(publishedCifras&&url){
   rtpMessage='Abrindo a ponte local do REAPER…';
   refreshStatus();
   const shortcut=rtpInvite?.origin===url.origin
    ?'/controlador/'+rtpInvite.pathname.slice('/rtp/'.length)
    :'/rtp/conexao';
   location.assign('https://'+url.host+shortcut+'?conectar=1');
   return;
  }
  if(!url||(!local&&rtpInvite?.origin!==url.origin)){
   rtpMessage=url
    ?'Abra o atalho /rtp/conexao da ponte ou cole o endereço completo do convite neste campo.'
    :'Informe um endereço válido, como wss://192.168.200.10:5004.';
   refreshStatus();
   return;
  }
  lastError='';
  if(local&&(location.pathname==='/rtp/conexao'||rtpInvite?.origin!==url.origin)){
   void connectRtpHttps(url);
   return;
  }
  rtpMessage='Abrindo a ponte em '+url.host+'…';
  refreshStatus();
  let socket;
  try{socket=new WebSocket(rtpInvite.href)}catch(error){
   if(local)void connectRtpHttps(url);
   else fail('O navegador não abriu o WebSocket da ponte',error);
   return;
  }
  rtpSocket=socket;
  let bridgeReached=false;
  let serverError='';
  const closeIfPending=()=>{if(rtpSocket===socket&&!rtpOutput)socket.close();};
  let timeout=setTimeout(closeIfPending,4000);
  refreshStatus();
  socket.onopen=()=>{
   if(rtpSocket!==socket)return;
   bridgeReached=true;
   clearTimeout(timeout);
   timeout=setTimeout(closeIfPending,12000);
   rtpMessage='Ponte aberta. Aguardando a sessão RTP do notebook…';
   refreshStatus();
  };
  socket.onmessage=event=>{
   if(rtpSocket!==socket||typeof event.data!=='string')return;
   let reply;
   try{reply=JSON.parse(event.data)}catch{return}
   if(reply?.type==='ready'&&typeof reply.name==='string'){
    clearTimeout(timeout);
    rtpOutput={
     name:reply.name,state:'connected',
     send(bytes){
      if(socket.readyState!==WebSocket.OPEN)throw new Error('Ponte RTP desconectada');
      socket.send(Uint8Array.from(bytes));
     }
    };
    rtpMessage='';
    record('RTP conectado · '+reply.name);
   }else if(reply?.type==='error'&&typeof reply.message==='string'){
    serverError=reply.message;
    rtpMessage=serverError;
    record('Erro RTP · '+serverError);
   }
   refreshStatus();
  };
  socket.onclose=()=>{
   clearTimeout(timeout);
   if(rtpSocket!==socket)return;
   const connected=Boolean(rtpOutput);
   if(rtpOutput)rtpOutput.state='disconnected';
   stopPlaying();
   rtpSocket=null;
   rtpOutput=null;
   if(local&&!bridgeReached&&!serverError){
    void connectRtpHttps(url);
    return;
   }
   if(serverError)rtpMessage=serverError;
   else if(connected)rtpMessage='Conexão RTP encerrada. Toque em Conectar RTP para retomar.';
   else if(bridgeReached)rtpMessage='A ponte respondeu, mas a sessão RTP do notebook não abriu.';
   else rtpMessage='A ponte em '+url.host+' não respondeu ao navegador. Abra o link do controlador no Chrome e confira a rede Wi-Fi e o certificado local.';
   record(rtpMessage);
   refreshStatus();
  };
 }
 function readRtpInvite(){
  const embedded=validRtpAddress(document.querySelector('meta[name="cifras-rtp-invite"]')?.content);
  const localInvite=embedded?.host===location.host&&location.protocol==='https:';
  if(publishedCifras&&location.hash==='#reaper'){
   changeDestination('rtp');
   try{history.replaceState(history.state,'',location.pathname+location.search)}catch{}
   return true;
  }
  const fragment=new URLSearchParams(location.hash.slice(1)).get('rtp');
  const url=localInvite?embedded:validRtpAddress(fragment);
  if(!url||url.pathname==='/')return false;
  rememberRtpAddress(url);
  if(prefs.destination!=='rtp'){
   prefs.monitor=false;
   changeDestination('rtp');
  }
  const autoConnect=localInvite&&document.querySelector('meta[name="cifras-rtp-autoconnect"]')?.content==='1';
  const parameters=new URLSearchParams(location.search);
  if(autoConnect){
   parameters.delete('conectar');
   parameters.delete('local');
  }
  const cleanPath=localInvite&&location.pathname.startsWith('/controlador/')?
   (autoConnect?'/rtp/conexao':'/cifras.html'):location.pathname;
  try{history.replaceState(history.state,'',cleanPath+(parameters.size?'?'+parameters:''))}catch{}
  if(autoConnect)queueMicrotask(toggleRtp);
  return true;
 }
 function bleDisconnected(target){
  if(bleOutput!==target)return;
  stopPlaying();
  bleOutput=null;
  bleError='Bluetooth MIDI desconectado.';
  record(bleError);
  refreshPorts();
 }
 async function disconnectBle(){
  const target=bleOutput;
  bleOutput=null;
  bleConnecting=true;
  refreshPorts();
  try{await target.disconnect();record('Bluetooth MIDI desconectado pelo Cifras.')}
  catch(error){fail('Falha ao desconectar BLE MIDI',error)}
  finally{bleConnecting=false;refreshStatus()}
 }
 async function toggleBle(){
  if(bleOutput){
   stopPlaying();
   await disconnectBle();
   return;
  }
  if(!hasWebBluetooth()){
   bleError='Web Bluetooth indisponível. Abra o Cifras por HTTPS no Chrome para Android ou use uma porta do sistema.';
   fail(bleError);
   return;
  }
  bleConnecting=true;
  bleError='';
  refreshStatus();
  try{
   const target=await ntConnectBleMidi(bleDisconnected,(bytes,source)=>{
    if(bleOutput===source&&selectedBleInput())receiveInput(bytes,source);
   });
   if(prefs.destination==='ble'){
    bleOutput=target;
    if(target.receives&&!prefs.input){prefs.input=bleInputId;persist()}
    refreshPorts();
    lastError='';
    record('Serviço BLE MIDI conectado · '+portName(target));
   }else await target.disconnect();
  }catch(error){
   bleError='Conexão BLE MIDI: '+error.name+' — '+error.message;
   fail('Falha ao conectar BLE MIDI',error);
  }finally{
   bleConnecting=false;
   refreshStatus();
  }
 }
 function test(notes){
  stopPlaying();
  const target=route();
  if(prefs.destination!=='internal'&&(!target||(target==='lan'&&!networkReady()))){
   fail('Selecione uma saída ou conecte a rede local antes do teste');
   return;
  }
  for(const note of notes)send(0x90,note,100);
  playTest(notes,true);
  testTimer=setTimeout(()=>{
   for(const note of notes)send(0x80,note,0);
   playTest(notes,false);
   testTimer=null;
  },500);
 }
 function controller(id,number){
  $(id).addEventListener('input',event=>send(0xb0,number,Number(event.target.value)));
 }
 function pitch(offset){
  const value=8192+offset;
  send(0xe0,value&127,value>>7);
 }
 for(let i=1;i<=16;i++)$('channel').add(new Option(i,i-1));
 $('channel').value=channel();
 $('destination').value=prefs.destination;
 $('velocity').value=velocity();
 $('input-route').value=prefs.inputRoute;
 populate($('input-port'),[],prefs.input,'Sem entrada MIDI');
 populate($('output-port'),[],prefs.output,'Selecione uma saída MIDI');
 $('destination').onchange=event=>changeDestination(event.target.value);
 $('channel').onchange=event=>{
  const selectedChannel=Number(event.target.value);
  stopPlaying();
  prefs.channel=selectedChannel;
  persist();
  record('Canal alterado · '+(channel()+1));
  refreshStatus();
 };
 $('monitor').onchange=event=>{
  stopPlaying();
  prefs.monitor=event.target.checked;
  persist();
 };
 $('velocity').onchange=event=>{
  prefs.velocity=Math.max(1,Math.min(127,Math.trunc(event.target.valueAsNumber||100)));
  event.target.value=velocity();
  persist();
 };
 $('input-port').onchange=event=>{
  if(input===null)stopPlaying();
  prefs.input=event.target.value;
  lastReceived='';
  persist();
  bindInput();
  refreshStatus();
 };
 $('input-route').onchange=event=>{
  stopPlaying();
  prefs.inputRoute=event.target.value;
  persist();
  refreshStatus();
 };
 $('ble-connect').onclick=toggleBle;
 $('rtp-address').value=prefs.rtpAddress;
 try{
  const invite=validRtpAddress(sessionStorage.getItem('cifras-rtp-invite'));
  if(invite&&invite.pathname!=='/')rtpInvite=invite;
 }catch{}
 $('rtp-address').onchange=()=>{
  const url=validRtpAddress($('rtp-address').value.trim());
  if(url)rememberRtpAddress(url);
  rtpMessage='';
  refreshStatus();
 };
 $('rtp-connect').onclick=toggleRtp;
 window.addEventListener('pagehide',()=>{if(rtpOutput?.https)disconnectRtp();});
 $('output-port').onchange=event=>{prefs.output=event.target.value;persist();lastError='';void bindOutput()};
 $('refresh').onclick=requestAccess;
 $('open-network').onclick=showNetwork;
 $('sustain').onclick=()=>{
  const on=$('sustain').getAttribute('aria-pressed')!=='true';
  if(send(0xb0,64,on?127:0))$('sustain').setAttribute('aria-pressed',String(on));
 };
 controller('modulation',1);
 controller('volume',7);
 controller('expression',11);
 $('bend').oninput=event=>pitch(Number(event.target.value));
 $('center').onclick=()=>{ $('bend').value=0;pitch(0) };
 $('program-send').onclick=()=>{
  const field=$('program'),program=Math.max(1,Math.min(128,Math.trunc(field.valueAsNumber||1)));
  field.value=program;
  send(0xc0,program-1);
 };
 $('test').onclick=()=>test(isPercussion()?[36]:[60]);
 $('chord').onclick=()=>test(isPercussion()?[36,38,42]:[60,64,67]);
 $('panic').onclick=()=>stopPlaying(true);
 $('log-clear').onclick=()=>{log.length=0;$('log').value='';$('log-status').textContent='Log limpo.'};
 $('log-copy').onclick=async()=>{
  const value=summary()+'\n\n'+log.join('\n');
  try{
   await navigator.clipboard.writeText(value);
   $('log-status').textContent='Diagnóstico e log copiados.';
  }catch(_){
   $('log').value=value;
   $('log').focus();
   $('log').select();
   $('log-status').textContent='Diagnóstico selecionado. Use a opção Copiar do navegador.';
  }
 };
 diagnostics.ontoggle=()=>{
  if(!diagnostics.open)return;
  $('log').value=log.join('\n');
  refreshStatus();
  if(!access&&!request&&hasWebMidi()&&navigator.permissions){
   navigator.permissions.query({name:'midi',sysex:false}).then(state=>{
    if(!access&&!request){
     permission={granted:'concedida; portas ainda não consultadas',denied:'negada',prompt:'aguardando solicitação'}[state.state]||permission;
     refreshStatus();
    }
   }).catch(()=>{});
  }
 };
 refreshStatus();
 return {readRtpInvite,
  send, stop, monitor, velocity,
  restore:()=>{if(wantsPort()||prefs.input)void requestAccess()},
  selectNetwork:()=>changeDestination('lan'),
  networkChanged:refreshStatus,
  instrumentChanged:refreshStatus,
  forwardNetwork:bytes=>{if(networkReady())sendTo('lan',bytes)},
  forwardOutput:bytes=>{
   const target=prefs.destination==='ble'?bleOutput:output;
   if(target)sendTo(target,bytes);
  }
 };
}
