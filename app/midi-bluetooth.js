/* NT_CIFRAS_MIDI_BLE_V1 */
const ntBleMidiService='03b80e5a-ede8-4b33-a751-6ce34ec4c700';
const ntBleMidiCharacteristic='7772e5db-3868-4112-a1a9-f2669d106bf3';

async function ntConnectBleMidi(onDisconnect) {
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
  if(midi.properties.notify)await midi.startNotifications();
  if(!server.connected)throw new Error('O dispositivo desconectou durante o pareamento.');

  let queue=Promise.resolve();
  const target={
   id:device.id,name:device.name||'Dispositivo BLE MIDI',manufacturer:'Bluetooth LE',
   get state(){return server.connected?'connected':'disconnected'},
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
  device.addEventListener('gattserverdisconnected',()=>onDisconnect(target),{once:true});
  return target;
 }catch(error){
  server.disconnect();
  throw error;
 }
}
