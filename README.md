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

## Excluir cifras e repertorios

No menu 3D, abra **GERENCIAR CIFRAS**. Cada cifra possui a acao **EXCLUIR**. Para apagar
varias de uma vez, marque as caixas, use **SELECIONAR VISIVEIS** se necessario
e clique em **EXCLUIR SELECIONADAS**. A busca limita quais cifras o botao de
selecao marca. A exclusao tambem retira as cifras dos repertorios e remove suas
anotacoes locais, sempre depois de confirmacao.

Em **GERENCIAR REPERTORIOS**, cada repertorio possui **EXCLUIR**. Para exclusao em lote,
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

Na tela principal (`index.html`) existem três novos controles:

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

O endereço padrão é wss://192.168.200.10:8766. Para usar outro serviço, edite o campo e clique SALVAR ENDEREÇO; o valor é guardado nesse aparelho e será usado no próximo pareamento.

ATIVAR MIDI USB / BLE pede a permissão Web MIDI do navegador e lista as entradas e saídas que o sistema operacional disponibiliza. Escolha uma entrada para encaminhar um controlador físico ao outro aparelho. Escolha uma saída para enviar o teclado virtual e as notas recebidas ao dispositivo selecionado. Controladores Bluetooth aparecem apenas quando o sistema operacional e o navegador os expõem como portas MIDI; a API exige HTTPS e permissão explícita do usuário.

Para usar o teclado no REAPER, escolha na lista de saída uma porta MIDI que o REAPER também consiga receber. No REAPER, habilite essa porta em Preferences > Audio > MIDI Devices e arme uma faixa para entrada MIDI com Monitor Input ligado e o VST na cadeia FX. Se não existir uma porta de saída compartilhada entre o navegador e o REAPER, será necessária uma porta MIDI virtual no sistema. O app não instala nem cria drivers.

### Leitura de intervalos e acordes no teclado virtual

Ao tocar notas juntas, o instrumento mostra ao lado do volume o intervalo ou o acorde identificado. Um par como Dó–Mi aparece como **3ª maior** e sugere **Dó maior provável (incompleto)**, pois duas notas não confirmam sozinhas todas as notas do acorde. Com três ou mais notas, o teclado reconhece tríades e acordes comuns com sétimas, nonas e décimas terceiras; inversões indicam a nota do baixo. Notas recebidas pelo controlador MIDI ou pelo outro aparelho também atualizam a leitura. A identificação acompanha as teclas pressionadas e se limpa ao soltá-las.

## Publicar no GitHub

Execute `bash publicar-no-github.sh` nesta pasta. O script publica os arquivos no repositório `renansc/Cifras` e exclui backups JSON locais, para não expor dados em um repositório público.


## Dados publicados e sincronização

O arquivo `Dados_App_Cifras.json` na raiz é a fonte de dados publicada.
O GitHub Actions copia esse JSON para o GitHub Pages. Ao abrir a aplicação,
o navegador consulta o JSON mais recente e sincroniza os repertórios; o botão
**ATUALIZAR** permite repetir a consulta sem fechar a página.
A sincronização automática tenta preservar uma cópia local antes de substituir
os dados existentes. Edite o JSON no GitHub, aguarde o deploy e recarregue o site.

Este é o único README mantido; os READMEs versionados antigos foram removidos.
