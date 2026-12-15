# NanotechSoft-Cifras v8.2

Gerador de repertório offline para palco.

Entrada: `repertorio.txt`

Formato:
`Numero|Musica|Artista|Tom|URL|Semitons`

Exemplo:
`34|Jeito Carinhoso|Aviões do Forró|Em|URL_DA_CIFRA|-3`

## Instalar
```bash
sudo apt update
sudo apt install python3 python3-bs4
```

## Gerar
```bash
chmod +x gerar.sh compactar_saida.sh
./gerar.sh
xdg-open saida/NanotechSoft-Cifras.html
```

O arquivo `cifras.html` da raiz e uma copia pronta da mesma aplicacao. Depois de
gerar novamente, use sempre `saida/NanotechSoft-Cifras.html` como resultado
principal.

Ao abrir ou recarregar o Cifras, o menu principal aparece em 3D. Escolha
**Repertórios** ou **Todas as cifras** para abrir uma música.

## Menu 2D

| Entrada | Ações |
| --- | --- |
| Modo | Alternar entre 2D e 3D. A escolha vale enquanto a página estiver aberta. |
| Instrumento MIDI | Abrir o teclado virtual e acessar as conexões MIDI. |
| Novos | Nova cifra e Novo repertório. |
| Gerir | Repertórios e Todas as cifras. |
| Manutenção | Atualizar, Backup, Restaurar e Importar TXT. |

O menu pertence à aplicação estática Cifras. No site e no arquivo offline,
as ações rodam no navegador com o armazenamento local e os seletores de arquivo.

## Controles durante a leitura

Ao abrir uma cifra, **Cifra**, **Áudio** e **Menu** ficam na barra superior,
à esquerda. **Voltar**, **Anterior** e **Próxima** ficam na mesma linha, à
direita. Os ajustes de tom, leitura, colunas e navegação usam o espaço central
quando há largura. Em telas estreitas, os ajustes se expandem logo abaixo
dos botões. O painel **Áudio** abre no cabeçalho com o player, os arquivos
MIDI e o instrumento virtual. Toque de novo na seção para fechar o painel.

Ao alternar para outro aplicativo e voltar com a página ainda aberta, a
cifra continua na posição de leitura. A sincronização da biblioteca em
segundo plano também mantém a tela atual.

A cifra rola numa área própria até a última linha. A barra, os controles
expandidos e o teclado virtual reservam sua própria altura. O celular em
retrato usa uma coluna e preserva a preferência de duas ou três colunas
para quando houver largura suficiente.

## Lista de repertórios

A lista usa ordem alfabética pelo nome nos modos 2D e 3D. Cada repertório
conserva a ordem de suas músicas.

## Excluir cifras e repertorios

Abra **Gerir > Todas as cifras** em 2D ou **Gerenciar cifras** em 3D. Cada cifra possui a acao **EXCLUIR**. Para apagar
varias de uma vez, marque as caixas, use **SELECIONAR VISIVEIS** se necessario
e clique em **EXCLUIR SELECIONADAS**. A busca limita quais cifras o botao de
selecao marca. A exclusao tambem retira as cifras dos repertorios e remove suas
anotacoes locais, sempre depois de confirmacao.

Em **Gerir > Repertórios** no modo 2D ou **Gerenciar repertórios** no modo 3D, cada repertorio possui **EXCLUIR**. Para exclusao em lote,
marque as caixas e clique em **EXCLUIR SELECIONADOS**. As cifras permanecem na
biblioteca por padrao; uma segunda confirmacao permite remover somente as que
ficarem sem nenhum repertorio.

O botao **LIMPAR ORFAS** remove cifras que ja nao pertencem a repertorio algum.
Faca backup antes de exclusoes em lote, pois elas nao podem ser desfeitas.

## Gerar ZIP do repertório pronto
```bash
./compactar_saida.sh
```

A saída tem busca, anterior/próxima, modo claro/escuro, A-/A+, anotações por linha e exportação/importação das anotações.

A música sem URL ou cujo site bloquear download aparece como PENDENTE. O programa não tenta contornar 403, CAPTCHA ou login.

Para tablet, copie/descompacte a pasta de saída localmente e abra `index.html`. Para show, isso é mais confiável que depender de abrir os HTML diretamente da nuvem.

As anotações ficam no armazenamento local do navegador. Use Exportar/Importar notas para backup e transferência.


## Backup v2

O menu **Manutenção** oferece Backup e Restaurar. A descrição abaixo registra os controles da versão 2:

- **💾 BACKUP**: gera `backup_app_cifra_YYYY-MM-DD.json`.
- **♻ RESTAURAR**: importa um backup em outro navegador/dispositivo.
- **🗑 LIMPAR NOTAS**: apaga somente as anotações locais após confirmação.

O backup contém:
- todas as anotações de todas as músicas;
- tamanho da fonte;
- tema claro/escuro;
- data/hora;
- versão do formato.

### Notebook -> tablet

1. No notebook, abra `index.html` e clique **BACKUP**.
2. Copie a pasta/ZIP do repertório e o JSON de backup para o Google Drive.
3. No tablet, deixe o repertório disponível localmente/offline.
4. Abra `index.html`.
5. Clique **RESTAURAR** e selecione o JSON.
6. As anotações/configurações passam a valer nesse navegador do tablet.

O backup não contém as letras/cifras; elas continuam nos HTML gerados em `saida/`.


## V3 — duas formas de uso

`./gerar.sh` produz simultaneamente:

1. `saida/index.html` + páginas individuais — versão tradicional.
2. `saida/NanotechSoft-Cifras.html` — versão de arquivo único, indicada para Google Drive/tablet.

O arquivo único incorpora a logo NanotechSoft e todas as músicas geradas. Anterior/Próxima/Repertório funcionam internamente, sem depender de links para outros arquivos.

Para gerar pacotes de transporte:

```bash
./compactar_saida.sh
```

São criados:
- `NanotechSoft-Cifras_completo.zip`
- `NanotechSoft-Cifras_unico.zip`

Para Google Drive/tablet, prefira `NanotechSoft-Cifras.html` ou o ZIP `NanotechSoft-Cifras_unico.zip`.


## Conexão MIDI entre aparelhos pela rede local

A conexão Wi-Fi do instrumento virtual usa WebRTC direto entre os aparelhos. O pequeno serviço auxiliar abaixo serve apenas para trocar a oferta/resposta de conexão; ele **não transmite áudio nem MIDI** e não usa servidor público.

### Iniciar no computador que produzirá o som

1. No computador, abra um terminal na pasta do projeto.
2. Execute:
   ```bash
   bash iniciar_conexao_lan.sh
   ```
3. O terminal mostrará o endereço HTTPS local e o endereço WSS. Mantenha o serviço aberto durante o uso.
4. Se o firewall bloquear a porta 8766, permita essa porta somente na rede privada/local.

### Parear com um único QR

1. Abra o Cifras no computador e no tablet/celular, ambos conectados à mesma rede Wi-Fi/LAN.
2. No computador, abra **INSTRUMENTO > CONEXÃO WI-FI**.
3. Informe no campo **ENDEREÇO DO SERVIÇO LOCAL** o endereço WSS mostrado no terminal, sem acrescentar `/signal`.
4. No primeiro acesso de cada aparelho, abra `https://IP-DO-COMPUTADOR:8766/` no navegador e confirme o certificado local. Depois volte ao Cifras.
5. No computador, clique **GERAR QR DE CONEXÃO**.
6. No outro aparelho, abra **CONEXÃO WI-FI**, toque em **LER QR CODE** e permita o uso da câmera. A resposta é enviada automaticamente; não há segundo QR nem botão FINALIZAR.

Os dois aparelhos precisam estar na mesma rede e o roteador não pode bloquear a comunicação entre clientes Wi-Fi. O serviço usa TLS local com certificado autoassinado; a confirmação do certificado é uma etapa inicial de segurança do navegador. O certificado fica em `app/certs/` e não deve ser publicado no GitHub.

A sinalização usa a porta TCP 8766. A mídia MIDI segue pelo WebRTC com candidatos locais (`iceServers: []`), sem TURN ou relay de internet. Feche o terminal para encerrar o serviço.

O serviço grava eventos de conexão, RX, TX, confirmação relayed e desconexão em
app/runtime/sinalizacao-lan.jsonl (um registro JSON por linha, sem gravar o SDP).
O arquivo persiste entre reinicializações e não deve ser publicado. A variável
CIFRAS_LAN_LOG pode apontar para outro arquivo local. No tablet, a tela só informa
que a resposta foi recebida pelo servidor após receber a confirmação WebSocket;
se ela não chegar em 8 segundos, confira no log os eventos rx answer, tx e ack
para a sessão. TX confirma entrega ao socket do notebook, não a conclusão da
negociação WebRTC.


### Retomada da conexão e portas MIDI

Depois que o canal MIDI fica conectado, cada aparelho salva localmente o papel e o identificador da sessão. Ao recarregar a página ou voltar de segundo plano, o WebSocket se reconecta e os aparelhos negociam um novo canal WebRTC usando a sessão salva. O botão DESCONECTAR em qualquer aparelho encerra a sessão nos dois. A conexão só pode ser retomada no mesmo perfil/origem do navegador que fez o pareamento inicial.

Depois de ler o QR, o tablet mostra quando o servidor confirma a entrega da resposta ao outro aparelho. A indicação **Canal MIDI da rede local aberto** aparece quando as notas já podem ser transmitidas. Se a entrega for confirmada e o canal continuar fechado, confira se os dois aparelhos permanecem na mesma rede e se ela permite comunicação entre clientes Wi-Fi.

Se a página for recarregada antes da primeira nota, os aparelhos podem retomar o convite salvo mesmo que o canal anterior ainda não tenha aberto. Quando ambos reaparecem, o notebook envia outra oferta. O tablet mostra se está aguardando o notebook entrar ou se já solicitou a oferta.

O endereço padrão é wss://192.168.200.10:8766. Para usar outro serviço, edite o campo e clique SALVAR ENDEREÇO; o valor é guardado nesse aparelho e será usado no próximo pareamento.

Em **Instrumento MIDI > MIDI**, selecione a porta do controlador físico em **Entrada MIDI** e escolha **Outro Cifras por Wi-Fi** em **Tocar entrada em** para encaminhar as notas ao outro aparelho. Para encaminhar as notas recebidas da rede a um sintetizador neste aparelho, selecione sua porta de saída e mantenha a sessão Wi-Fi aberta.

Para usar o teclado no REAPER, escolha na lista de saída uma porta MIDI que o REAPER também consiga receber. No REAPER, habilite essa porta em Preferences > Audio > MIDI Devices e arme uma faixa para entrada MIDI com Monitor Input ligado e o VST na cadeia FX. Se não existir uma porta de saída compartilhada entre o navegador e o REAPER, será necessária uma porta MIDI virtual no sistema. O app não instala nem cria drivers.

## Entrada, saída e diagnóstico MIDI

Em **Instrumento MIDI > MIDI**, selecione o destino **Sintetizador interno**,
**Aplicativo MIDI externo**, **MIDI USB**, **MIDI Bluetooth** ou **MIDI via rede
local**, ou **Bluetooth MIDI direto (BLE)** para escolher um aparelho que
anuncie o serviço BLE MIDI. Aplicativo, USB e Bluetooth do sistema usam as mesmas portas que o navegador
recebe do sistema. A lista mostra nome, fabricante, ID e estado quando
informados. Escolha a saída e o canal de 1 a 16. Use **Ouvir também o
sintetizador interno** para misturar os sons. Destino, portas, canal, monitor
interno e velocity são salvos neste navegador.

O teclado envia Note On e Note Off, velocity, sustain, modulação, volume,
expression, pitch bend e troca de programa. **Parar todas as notas (Panic)**
libera notas, sustentações e sons do canal selecionado. Fechar o teclado,
perder o foco, mudar de oitava, trocar de canal ou trocar de porta encerra
as notas ativas. Os ajustes de reverb, chorus e delay pertencem ao timbre
interno. Use os controles do sintetizador externo para seus efeitos.

Para verificar a volta, selecione a porta de origem em **Entrada MIDI**,
escolha **Apenas monitorar a entrada** e toque no aplicativo que envia.
**Diagnóstico MIDI** mostra o nome da porta e os bytes recebidos. Escolha
**Sintetizador interno** para ouvir no Cifras após ativar o áudio.

### Testar aplicativos MIDI no mesmo tablet Android

1. Abra o [TAQSIM Synth Pro](https://play.google.com/store/apps/details?id=com.taqsim.synthpro).
   Escolha um timbre e confirme que o teclado do Synth Pro produz som.
2. Com o Synth Pro aberto, use o Chrome no mesmo tablet. Se a versão do
   Android oferecer tela dividida, mantenha os dois apps visíveis durante o teste.
   Abra o [Cifras por HTTPS](https://renansc.github.io/Cifras/).
3. Entre em **Instrumento MIDI > MIDI > Aplicativo MIDI externo**. Conceda a
   permissão do navegador e toque em **Atualizar dispositivos**. Selecione
   a porta do Synth Pro ou a porta virtual usada por ele. Comece no canal 1
   ou no canal configurado para recepção. Desmarque o sintetizador interno
   do Cifras para identificar de onde vem o áudio.
4. Abra **Diagnóstico MIDI** e toque em **Enviar C4**. A nota usa velocity 100
   e dura 500 ms. Confirme se o Synth Pro reproduz a nota. Em seguida, use
   **Testar acorde** e experimente tocar o teclado com vários dedos.
5. Use **Copiar log** para copiar o resumo e as mensagens com horário.
   Se o navegador bloquear a área de transferência, o texto fica selecionado
   para cópia manual. O log registra a entrega à API ou ao canal, sem
   confirmação de recepção ou de áudio pelo sintetizador.

O Chromium para Android consulta as portas expostas pelo Android MIDI.
O [Synth Pro](https://play.google.com/store/apps/details?id=com.taqsim.synthpro)
anuncia entrada MIDI. O [PocketMIDI da JDev Studio](https://pocketmidi.jdevstudio.app/)
documenta o uso de teclado MIDI USB. As duas documentações deixam em aberto
a disponibilidade de uma porta virtual para outros apps no mesmo tablet.
Com o PocketMIDI aberto, repita a busca de portas e confira o diagnóstico.
Se a porta do sintetizador não aparecer, copie o diagnóstico. A conexão direta depende de uma porta compatível já
exposta ao navegador e dispensa servidor, QR e segundo aparelho. No site
HTTPS previamente carregado em cache, o MIDI local funciona sem internet.
[Web MIDI](https://developer.mozilla.org/en-US/docs/Web/API/Web_MIDI_API) ·
[Implementação do Chromium](https://chromium.googlesource.com/chromium/src/+/main/media/midi/java/src/org/chromium/midi/MidiManagerAndroid.java) ·
[Android MIDI](https://developer.android.com/reference/android/media/midi/package-summary)

Se o Android listar a entrada em um aplicativo nativo, mas ela não aparecer
no navegador, uma ponte local com WebView e `android.media.midi` é uma opção
para contornar a limitação do navegador. Se o Synth Pro não expuser uma
entrada virtual ao sistema, a ponte também precisa de uma rota que o
sintetizador aceite. A versão web usa as portas existentes.

### TouchDAW pelo RTP-MIDI

1. Mantenha no Windows a sessão do **rtpMIDI** que já recebe o teclado do
   TouchDAW. Na configuração padrão do TouchDAW, use **RTP 2** para o
   teclado e os controles MIDI gerais.
2. No Chrome ou Edge do computador que recebe o RTP, abra o Cifras. Em
   **Instrumento MIDI**, toque em **Ativar áudio**. Entre em **MIDI** e use
   **Atualizar dispositivos** para autorizar a leitura das portas.
3. Escolha a sessão do rtpMIDI em **Entrada MIDI** e **Sintetizador interno**
   em **Tocar entrada em**. Toque no teclado do TouchDAW e confirme o áudio e
   os eventos **Recebido de** no diagnóstico. Se a porta estiver ocupada,
   feche o REAPER e atualize as portas novamente.

O rtpMIDI recebe o tráfego de rede e expõe uma porta MIDI ao navegador do
Windows. Para tocar o sintetizador do Cifras em outro aparelho, use a conexão
Wi-Fi já existente entre as duas instâncias do Cifras e escolha **Outro Cifras
por Wi-Fi** no computador de entrada. Ative o áudio interno no aparelho que
produzirá o som. [Manual RTP do TouchDAW](https://xmmc.de/touchdaw/man_midi_rtp.htm)

### Teclado do Cifras no REAPER por RTP-MIDI

No [Cifras do GitHub Pages](https://renansc.github.io/Cifras/cifras.html#reaper),
escolha **RTP-MIDI (REAPER)** e toque em **Conectar RTP**. No notebook,
o campo de endereço usa `wss://192.168.200.10:8765`. Com o pareamento LAN
ativo, o painel conecta à ponte e mostra o nome da sessão confirmada pelo
rtpMIDI. A cifra continua aberta. O navegador pode pedir permissão de rede
local. No primeiro uso, o aparelho precisa confiar no certificado da ponte.

A ponte precisa estar rodando enquanto o controlador estiver em uso.
Nesse fluxo, ela usa TCP 8765 e o rtpMIDI usa UDP 5004/5005.

O teclado virtual do tablet envia notas à ponte do Cifras por WebSocket. A
ponte entra na sessão do **rtpMIDI** como participante **Cifras** e entrega
as notas ao REAPER pela porta MIDI da sessão. O áudio é gerado no REAPER.

1. No computador, mantenha a sessão do rtpMIDI habilitada e confira a
   porta de controle. Use a mesma sessão que funcionou com o TouchDAW.
2. Execute a ponte na mesma rede. No Windows, com a sessão RTP na mesma
   máquina e Python e OpenSSL disponíveis, rode na pasta do projeto:

       python app/servico_sinalizacao_lan.py --rtp-host 127.0.0.1 --rtp-port 5004

   Para rodar em Linux ou no WSL, use o IPv4 do computador que executa
   o rtpMIDI. No WSL, encaminhe o TCP da ponte do Windows para o WSL
   se o tablet usa o endereço do Windows. No modo NAT, encaminhe a porta
   TCP da ponte do IP do notebook para o IP atual do WSL. O rtpMIDI permanece
   no Windows, nas portas UDP da sessão. O comando desta configuração
   ativa o pareamento por link no notebook.

       CIFRAS_LAN_PORT=8765 bash iniciar_conexao_lan.sh --rtp-host 192.168.200.10 --rtp-port 5004 --pareamento-lan

   Use **--pareamento-lan** em redes locais em que os aparelhos podem
   controlar a sessão MIDI. O modo padrão aceita o convite completo ou
   um código de seis dígitos no primeiro acesso.

   A ponte usa TCP 5004 por padrão no modo RTP. Use
   CIFRAS_LAN_PORT para escolher outra porta TCP. A sessão rtpMIDI usa UDP
   na porta de controle e na seguinte. TCP 5004 e UDP 5004 podem coexistir.
3. Para acessar o controlador diretamente pela ponte, abra o **Link do controlador** exibido no terminal e confirme
   o certificado HTTPS local se o navegador solicitar. O link abre **Instrumento
   MIDI > MIDI > RTP-MIDI (REAPER)** com o endereço visível e a chave da
   sessão preenchida pela ponte. Aguarde a indicação **Convite carregado**
   e toque em **Conectar RTP**. O campo traz
   **wss://192.168.200.10:5004** por padrão na cópia local e guarda o
   endereço editado. No GitHub Pages, o endereço padrão da ponte deste
   notebook é **wss://192.168.200.10:8765**.
   A chave do convite fica na aba pareada e no cookie protegido da
   ponte, com validade de 30 dias após o uso do atalho. A ponte pode
   gerar uma nova chave ao reiniciar.
   Compartilhe o link apenas com o controlador. O painel MIDI mostra
   quando o convite foi carregado e se a ponte respondeu antes de abrir
   a sessão RTP. O terminal da ponte registra a chegada do tablet e a
   abertura da sessão, sem exibir a chave no log de conexão.
4. No REAPER, abra **Options > Preferences > Audio > MIDI Devices** e
   habilite a entrada com o nome da sessão do rtpMIDI. Use **Insert >
   Virtual instrument on new track**, selecione **ReaSynth** e escolha
   **Input: MIDI > [sessão] > All channels** na faixa. Arme-a e ligue
   **Record monitoring**.
5. No Cifras, desmarque **Ouvir também o sintetizador interno** para ouvir
   só o REAPER. Em **Diagnóstico MIDI**, use **Enviar C4** com um timbre
   melódico. Confira o medidor da faixa e toque no teclado virtual.

A ponte envia mensagens de canal MIDI 1.0, incluindo notas, sustain,
modulação, pitch bend e alteração de programa. A rota RTP usa um
controlador por vez. Para passar do notebook ao tablet, abra o mesmo
link no tablet e toque em **Conectar RTP**. A ponte solta as notas e o
sustain da conexão anterior antes de conectar o tablet à sessão. [Protocolo AppleMIDI](https://developer.apple.com/library/archive/documentation/Audio/Conceptual/MIDINetworkDriverProtocol/MIDI/MIDI.html)
· [Guia rápido do REAPER](https://www.reaper.fm/guides/REAPER%20Quick%20Start.pdf)

### AudioKit no iPhone por Bluetooth MIDI

1. No iPhone, abra o AudioKit, selecione um timbre e, se o aplicativo
   oferecer essa opção, ative **Advertise MIDI Service**. Mantenha a tela
   visível durante a descoberta. Se o app mostrar apenas uma lista de
   controladores para conectar, ele está atuando como central e o iPhone
   não aparecerá como periférico nessa tela.
2. No **Chrome do tablet Android**, abra o Cifras por HTTPS. Em **Instrumento
   MIDI > MIDI**, escolha **Bluetooth MIDI direto (BLE)** e toque em
   **Conectar BLE direto**. Selecione o iPhone no seletor do Chrome e aceite
   o pareamento quando solicitado.
3. Deixe o AudioKit em **Omni** ou no mesmo canal do Cifras. Desative o áudio
   interno do Cifras para identificar o som do iPhone. Abra **Diagnóstico MIDI**
   e teste **Enviar C4** e **Testar acorde**.
4. Para receber pelo mesmo enlace, escolha o dispositivo em **Entrada MIDI**.
   No iPhone, envie notas ao destino Bluetooth com um app que ofereça saída
   MIDI e confira **Recebido de**. O
   [manual do Synth One](https://audiokitpro.com/images/AudioKitSynthOne-Guide.pdf#page=62)
   documenta a configuração de entrada MIDI.

O Chrome inicia a conexão como central. Para a descoberta direta, o iPhone
precisa anunciar o serviço BLE MIDI como periférico. A opção **MIDI Bluetooth
(porta do sistema)** permanece disponível se o sistema já expuser uma porta
pareada. [Web Bluetooth no Chrome](https://developer.chrome.com/docs/capabilities/bluetooth) ·
[Papéis BLE MIDI no iOS](https://developer.apple.com/library/archive/qa/qa1831/_index.html)

### Verificação automatizada

Depois de gerar `cifras.html`, execute `node testes/midi-saida.test.cjs` com
Playwright e Chromium disponíveis. Use `CIFRAS_CHROMIUM` para apontar para
um Chromium já instalado. O teste usa Web Audio do navegador e portas MIDI
simuladas para verificar comandos, polifonia, troca de porta, entrada RTP
exposta pelo sistema, encaminhamento Wi-Fi e pacotes BLE MIDI.

Com o serviço de sinalização ativo, `node testes/conexao-wifi.test.cjs` verifica o convite por QR, notas MIDI entre duas sessões do Chromium e a retomada após recarregar o tablet. Use `CIFRAS_LAN_TEST_URL` para indicar o endereço HTTPS da sinalização local (padrão `https://127.0.0.1:8766`).

### Sintetizador editável

Em **Instrumento MIDI > Timbre**, escolha **Sintetizador editável**.
O editor abre acima do teclado. Toque nas teclas ou em **Ouvir Dó** enquanto
ajusta o som. Use **Editar synth** para recolher ou reabrir os parâmetros.

- **Osciladores 1 e 2** têm forma senoidal, triangular, dente de serra ou quadrada.
  Regule a oitava, a afinação em cents e o nível de cada camada. Nível zero
  silencia o oscilador.
- **Filtro** oferece passa-baixas, passa-altas e passa-faixa, com frequência
  de corte e ressonância.
- **Envelope ADSR** ajusta ataque, decaimento, sustain e soltura. Ataque,
  decaimento e soltura são medidos em milissegundos.

Comece em **Inicial**, **Baixo redondo**, **Lead brilhante** ou **Pad suave**.
Dê um nome e toque em **Salvar timbre**. Os timbres ficam em **Meus timbres**
neste navegador. Para editar um timbre salvo, selecione-o, faça os ajustes e
salve com o mesmo nome. O **Backup** da aplicação inclui os timbres salvos.
Use **Restaurar** com esse arquivo para levá-los a outro aparelho.

O teclado virtual e a entrada MIDI podem tocar esses timbres. Em **Áudio direto**
e **Saída de mídia**, mudanças nos osciladores e no filtro afetam as notas
sustentadas. Em **Compatibilidade com fone**, os ajustes entram nas próximas
notas, que são renderizadas em WAV pelo navegador. Tudo funciona offline
depois que o aplicativo é carregado.

### Timbres e sequenciador por cifra

Abra a música e entre em **Áudio > Instrumento > Sequenciador**. Escolha
um instrumento ou um preset de synth para cada um dos quatro pads. Por
exemplo, associe piano ao pad 1 para a introdução, cordas ao 2 para o verso
e um lead ao 3 para o solo. Feche o painel de configuração. Os pads ficam
acima do teclado e um toque seleciona o timbre indicado para as próximas
notas. O pad selecionado fica destacado. Você pode deixar pads vazios.

Marque **Arpejador** nos pads que precisam dele. Ao escolher um desses pads,
segure um acorde para ouvir suas notas em sequência com o timbre do pad.
**BPM**, **Divisão** e **Ordem** valem para a música. O botão **Arpejador**
junto ao seletor de timbre também permite ligar ou desligar o efeito enquanto
toca. Com um pad selecionado, essa escolha fica salva nele. No instrumento
aberto pelo menu principal, o botão atua sobre o timbre atual.

Cada cifra guarda seus quatro pads neste navegador. **Timbre ao abrir**
define o som inicial. Se ficar em **Primeiro pad ou piano**, o instrumento
abre com o primeiro pad configurado e usa piano quando todos estão vazios.
O **Backup** e o **Restaurar** incluem os pads, o arpejo de cada pad, os
timbres salvos e as sequências de notas.

Para tocar um acompanhamento, expanda **Sequência de notas**, escolha o
timbre e digite até 32 passos, como `C4 E4 G4 -`. **Gravar pelas teclas**
captura as notas do teclado virtual ou da entrada MIDI. O hífen ou
**Adicionar pausa** insere um silêncio. Use **Tocar** para iniciar. O modo
**Arpejador** desse acompanhamento usa o timbre da sequência. A troca de pad
encerra o acompanhamento e libera as notas do timbre anterior.

### Instrumentos de sopro

Em **Instrumento MIDI > Timbre > Sopros**, escolha **Flauta transversal**,
**Clarinete**, **Saxofone alto**, **Trompete** ou **Trombone**. Toque no teclado
virtual ou pela entrada MIDI. Segure a tecla para sustentar a nota. Os cinco
timbres são sintetizados no aparelho e funcionam offline. Também podem ser
escolhidos nos pads, no timbre de abertura e na sequência de cada cifra.

### Contrabaixo elétrico

Abra **Instrumento MIDI > Timbre > Contrabaixo elétrico**. O instrumento
abre um braço de cinco cordas com 20 casas. Toque no cruzamento da corda
com a casa para tocar a nota, ou na coluna **Solta** para tocar as cordas
Si grave (B0), Mi (E1), Lá (A1), Ré (D2) e Sol (G2). Cada casa sobe um semitom. No celular, deslize o braço ou use as
setas para alcançar as casas mais altas. Em um computador, Tab alcança o
braço, as setas mudam de posição e Enter ou Espaço toca a nota.

O braço usa o sintetizador interno e o mesmo destino MIDI dos outros
controles. Para controlar um instrumento no REAPER, escolha a porta MIDI
de saída que o REAPER recebe. **Mostrar teclas** volta ao teclado virtual
com as oitavas ajustáveis. No controlador físico, use as oitavas do próprio
aparelho para enviar notas na região do contrabaixo.

Para usar um teclado MIDI, ative o áudio no Cifras, abra **MIDI**, atualize
os dispositivos e escolha o teclado em **Entrada MIDI**. Em **Tocar entrada
em**, selecione **Sintetizador interno**. A intensidade das teclas muda o
volume e o brilho do ataque. O som é sintetizado no navegador com Web Audio,
sem downloads de amostras, plugins pagos ou DAW.

### Guitarra elétrica

Em **Instrumento MIDI > Timbre > Guitarra elétrica**, toque uma das seis
cordas soltas ou qualquer uma das 22 casas. A afinação padrão, da corda mais
grave à mais aguda, é Mi (E2), Lá (A2), Ré (D3), Sol (G3), Si (B3) e Mi (E4).
O timbre pode ser tocado no braço, nas teclas virtuais ou pela entrada MIDI.

**Inverter**, disponível nos braços da guitarra e do contrabaixo, troca
a ordem visual para pôr as cordas graves em cima ou embaixo. A afinação continua
a mesma. O navegador guarda a orientação para os dois braços.

### Bateria

Em **Instrumento MIDI > Timbre > Bateria**, toque nos dez pads de bumbo,
caixa, palmas, tons, chimbais e pratos. Cada toque dispara o som completo.
O chimbal fechado corta o aberto. Ao controlar um kit externo, os pads
enviam as notas de percussão General MIDI no canal 10. Ao voltar para outro
timbre, o controlador recupera o canal anterior. Pela entrada MIDI, envie as
notas indicadas nos pads para tocar o kit interno.

### Som no fone do tablet

Em **Instrumento MIDI > Saída de áudio**, use **Testar som** para ouvir duas
notas de teste. Se vídeos já tocam no fone, mas o instrumento toca pelo
alto-falante, selecione **Saída de mídia** em **Rota do som** e teste novamente.
Essa opção reproduz o som por um player do navegador. A saída física segue
a escolha do sistema e a opção fica gravada no navegador.

Conecte o fone antes de tocar. Se as duas rotas do instrumento usarem o
alto-falante, toque em **Testar arquivo**. O Cifras encerra o sintetizador
durante esse teste e toca três notas de um arquivo WAV pelo player comum
do navegador. O arquivo é gerado no aparelho e funciona offline. Compare
por onde saem as duas notas de **Testar som** e as três de **Testar arquivo**.
O teste de arquivo usa o volume de mídia do aparelho.

Se o teste de arquivo tocar no fone, escolha **Compatibilidade com fone**
em **Rota do som** e toque em **Testar som**. Essa rota pré-renderiza os
timbres do Cifras em arquivos WAV e toca cada nota pelo mesmo player usado
no teste de arquivo. Funciona offline com as teclas, os braços, os pads
e as entradas MIDI. A rota fica salva no navegador.

A compatibilidade toca até 12 notas simultâneas. As amostras podem levar
mais tempo para iniciar e têm duração finita, mesmo com uma tecla
pressionada. O volume do instrumento continua disponível em navegadores
que permitem ajustá-lo pelo player. Reverb, chorus e delay ficam disponíveis
nas rotas **Áudio direto** e **Saída de mídia**.

**Reiniciar áudio** recria a saída quando a rota
fica presa após conectar ou remover o fone. A opção **Áudio direto** volta à
rota Web Audio de menor latência. As configurações de saída de áudio se
aplicam aos sons gerados pelo Cifras. Se outro app está gerando o som via
MIDI, use a configuração de saída de áudio desse app.

### Acordes no teclado virtual

O visor ao lado do volume mostra o nome do acorde enquanto as notas são
pressionadas. Dó–Mi sugere **Dó maior (provável)** e Dó–Mi–Sol mostra
**Dó maior**. O teclado reconhece também acordes com extensões e indica
inversões com a nota do baixo depois da barra, como **Dó maior/Mi**.
O visor acompanha as teclas virtuais, a entrada MIDI e as notas recebidas
de outro aparelho. Quando não há um acorde ou uma sugestão, fica vazio.

## Publicar no GitHub

Execute `bash publicar-no-github.sh` nesta pasta. O script publica os arquivos no repositório `renansc/Cifras` e exclui backups JSON locais, para não expor dados em um repositório público.


## Dados publicados e sincronização

O arquivo `Dados_App_Cifras.json` na raiz é a fonte de dados publicada.
O GitHub Actions copia esse JSON para o GitHub Pages. Ao abrir a aplicação,
o navegador consulta o JSON mais recente e sincroniza os repertórios; a opção
**Manutenção > Atualizar** permite repetir a consulta sem fechar a página.
A sincronização automática tenta preservar uma cópia local antes de substituir
os dados existentes. Edite o JSON no GitHub, aguarde o deploy e recarregue o site.

Ao receber uma nova edição do catálogo, o site também importa os presets e as configurações por cifra que faltam neste navegador. Um preset de mesmo nome ou uma cifra já configurada conserva os ajustes locais.

### Vídeos do YouTube

Abra uma cifra e use **Abrir no YouTube** para acessar diretamente o vídeo.
**Visualizar vídeo** mantém o player de estudo dentro do Cifras. Na biblioteca
publicada, o campo `youtubeUrl` aponta para a gravação com mais visualizações
entre as correspondências encontradas para a música e o artista, quando o
artista é conhecido. As entradas sem uma correspondência segura oferecem
**Buscar vídeo**. O link pode ser editado na própria cifra. Um vídeo direto
já salvo localmente tem precedência ao atualizar a mesma cifra.

Este é o único README mantido; os READMEs versionados antigos foram removidos.
