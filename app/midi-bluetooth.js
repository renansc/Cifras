/* NT_CIFRAS_MIDI_BLE_V1 */
const ntBleMidiService='03b80e5a-ede8-4b33-a751-6ce34ec4c700';
const ntBleMidiCharacteristic='7772e5db-3868-4112-a1a9-f2669d106bf3';

function ntReadBleMidi(value,onMessage) {
 const bytes=new Uint8Array(value.buffer,value.byteOffset,value.byteLength);
 if(bytes.length<3||(bytes[0]&0xc0)!==0x80||bytes[1]<0x80)return;
 let status=0;
 for(let i=1;i<bytes.length;){
  // Each full message has a timestamp. A repeated channel status may omit it.
  if(bytes[i]>=0x80){
   i++;
   if(i>=bytes.length)return;
   const event=bytes[i];
   if(event>=0xf8){i++;continue}
   if(event>=0xf0)return; // This instrument uses channel messages.
   if(event>=0x80){status=event;i++}
  }
  if(!status)return;
  const length=(status&0xe0)===0xc0?1:2;
  const data=bytes.subarray(i,i+length);
  if(data.length!==length||data.some(byte=>byte>=0x80))return;
  onMessage([status,...data]);
  i+=length;
 }
}

async function ntConnectBleMidi(onDisconnect,onMessage) {
 const device=await navigator.bluetooth.requestDevice({filters:[{services:[ntBleMidiService]}]});
 const server=await device.gatt.connect();
 try{
  const service=await server.getPrimaryService(ntBleMidiService);
  const midi=await service.getCharacteristic(ntBleMidiCharacteristic);
  if(!midi.properties.writeWithoutResponse&&!midi.properties.write){
   throw new Error('A característica MIDI do dispositivo não aceita escrita.');
  }
  // A leitura inicial é o handshake BLE MIDI. O sistema pode pedir pareamento.
  if(midi.properties.read)await midi.readValue();
  if(!server.connected)throw new Error('O dispositivo desconectou durante o pareamento.');

  let queue=Promise.resolve();
  const target={
   id:device.id,name:device.name||'Dispositivo BLE MIDI',manufacturer:'Bluetooth LE',
   get state(){return server.connected?'connected':'disconnected'},
   receives:midi.properties.notify,
   send(bytes){
    // Um pacote por mensagem, com os 13 bits do timestamp em milissegundos.
    const time=Math.floor(performance.now())&0x1fff;
    const packet=Uint8Array.of(0x80|(time>>7),0x80|(time&0x7f),...bytes);
    const task=queue.then(()=>{
     if(!server.connected)throw new Error('Dispositivo BLE MIDI desconectado.');
     return midi.properties.writeWithoutResponse
      ?midi.writeValueWithoutResponse(packet)
      :midi.writeValueWithResponse(packet);
    });
    queue=task.catch(()=>{});
    return task;
   },
   async disconnect(){
    await queue;
    server.disconnect();
   }
  };
  const receive=event=>ntReadBleMidi(event.target.value,bytes=>onMessage(bytes,target));
  if(target.receives){
   midi.addEventListener('characteristicvaluechanged',receive);
   try{await midi.startNotifications()}
   catch(error){midi.removeEventListener('characteristicvaluechanged',receive);throw error}
   if(!server.connected){
    midi.removeEventListener('characteristicvaluechanged',receive);
    throw new Error('O dispositivo desconectou durante o pareamento.');
   }
  }
  device.addEventListener('gattserverdisconnected',()=>{
   if(target.receives)midi.removeEventListener('characteristicvaluechanged',receive);
   onDisconnect(target);
  },{once:true});
  return target;
 }catch(error){
  server.disconnect();
  throw error;
 }
}
