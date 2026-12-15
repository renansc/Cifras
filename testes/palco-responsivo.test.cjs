const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const html = readFileSync(path.join(__dirname, '..', 'cifras.html'), 'utf8');
const url = 'http://localhost:7314/Cifras/';
const youtube = 'https://www.youtube.com/watch?v=45cYwDMibGo';
const lastLine = 'Última linha da cifra — fim.';
const text = Array.from({length: 200}, (_, index) =>
  index % 2 ? '= Linha de letra '+index : '@ C       G        Am       F'
).concat('= TrechoMuitoLongoSemEspaços'.repeat(20), '= '+lastLine).join('\n');
const fixture = {
 app:'NanotechSoft-Cifras',version:7,
 db:{version:7,reps:[{id:'z',name:'Zulu',songs:[]},{id:'set',name:'Show',songs:['a','b']},{id:'a',name:'Águas',songs:[]},{id:'g10',name:'Banda 10',songs:[]},{id:'g2',name:'banda 2',songs:[]}],songs:[
  {id:'a',title:'Cifra para conferir rolagem e controles',artist:'Artista',key:'C',text,youtubeUrl:youtube},
  {id:'b',title:'Segunda música',artist:'Artista',key:'E',text:'@ E A B',youtubeUrl:''}
 ]}
};

async function layout(browser, width, height, maxColumns) {
 const context=await browser.newContext({viewport:{width,height},hasTouch:width<800});
 const page=await context.newPage();
 page.setDefaultTimeout(5000);
 const errors=[];
 page.on('pageerror',error=>errors.push(error.message));
 await context.addInitScript(()=>{
  localStorage.setItem('palco_colunas','3');
 });
 await context.route('**/*', route=>{
  const address=new URL(route.request().url());
  if(address.href===url)return route.fulfill({contentType:'text/html; charset=utf-8',body:html});
  if(address.pathname.endsWith('Dados_App_Cifras.json'))return route.fulfill({json:fixture});
  return route.fulfill({status:404});
 });
 await page.goto(url);
 await page.evaluate(()=>ntSetMode('normal'));
 const mainMenu=page.getByRole('navigation',{name:'Menu 2D'});
 const heights=await mainMenu.locator('summary, :scope > button').evaluateAll(elements=>
  [...new Set(elements.map(element=>Math.round(element.getBoundingClientRect().top)))]);
 assert.equal(heights.length,1,'O menu 2D deve ficar em uma linha em '+width);
 await mainMenu.getByText('Gerir',{exact:true}).click();
 await mainMenu.getByRole('button',{name:'Todas as cifras',exact:true}).click();
 await page.locator('#songs .song').filter({hasText:'Cifra para conferir'}).getByRole('button',{name:'ABRIR'}).click();
 await page.waitForSelector('#stage.on');
 const actions=page.getByRole('navigation',{name:'Controles da cifra'});
 const top=page.getByRole('navigation',{name:'Opções da cifra'});
 for(const group of [top,actions]){
  const y=await group.getByRole('button').evaluateAll(elements=>[
   ...new Set(elements.map(element=>Math.round(element.getBoundingClientRect().top)))]);
  assert.equal(y.length,1,'Os controles devem ficar em uma linha em '+width);
 }
 assert.deepEqual(await top.getByRole('button').allTextContents(),['Cifra','Áudio','Menu']);
 assert.equal(await actions.getByRole('button').count(),3);
 const topRect=await top.boundingBox(),titleRect=await page.locator('#stitle').boundingBox();
 assert.ok(topRect.y+topRect.height<=titleRect.y+1);
 const actionsRect=await actions.boundingBox();
 assert.ok(Math.abs(topRect.y-actionsRect.y)<=1);
 assert.ok(actionsRect.x+actionsRect.width>=width-13);
 assert.ok(actionsRect.width<=120);
 assert.ok(Math.abs(topRect.x-(await top.getByRole('button').first().boundingBox()).x)<=1);

 const last=page.locator('#chart').getByText(lastLine,{exact:true});
 async function scrollBottom() {
  await page.locator('#nt-chart-scroll').evaluate(node=>{node.scrollTop=node.scrollHeight});
 }
 async function fits() {
  const chart=await page.locator('#nt-chart-scroll').boundingBox();
  const bar=await page.locator('#bar').boundingBox();
  const end=await last.boundingBox();
  assert.ok(bar.y+bar.height<=chart.y+1,'A barra cobre a região da cifra em '+width);
  assert.ok(end.y>=chart.y-1&&end.y+end.height<=chart.y+chart.height+1,'A última linha não está visível em '+width);
  assert.ok(chart.y+chart.height<=height+1,'A cifra passa da altura disponível em '+width);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'A página tem rolagem horizontal em '+width);
 }
 await scrollBottom();
 await fits();
 await top.getByRole('button',{name:'Cifra',exact:true}).click();
 assert.equal(await page.locator('#chart').getAttribute('data-columns'),String(maxColumns));
 assert.equal(await page.getByRole('button',{name:'3 col.'}).isEnabled(),maxColumns===3);
 const chartOptions=await page.locator('#nt-stage-chart-options').boundingBox();
 if(width>=1024){
  assert.ok(Math.abs(chartOptions.y-topRect.y)<=2);
  assert.ok(chartOptions.x>=topRect.x+topRect.width);
  assert.ok(chartOptions.x+chartOptions.width<=actionsRect.x);
  assert.equal(await page.locator('#nt-stage-chart-options').evaluate(node=>node.scrollWidth<=node.clientWidth),true);
 }else assert.ok(chartOptions.y>=topRect.y+topRect.height);
 await fits();
 await top.getByRole('button',{name:'Áudio',exact:true}).click();
 assert.equal(await page.locator('#nt-stage-chart-options').isVisible(),false);
 await fits();
 await page.evaluate(()=>{window.open=url=>{window.testYoutubeOpened=url}});
 await page.locator('#ntp-search').click();
 assert.equal(await page.evaluate(()=>window.testYoutubeOpened),youtube);
 await page.locator('#ntp-visualizar').click();
 assert.ok(await page.locator('#ntp-frame-wrap').isVisible());
 const audioRect=await page.locator('#nt-stage-audio').boundingBox();
 assert.ok(audioRect.y>=topRect.y+topRect.height);
 assert.ok(audioRect.y+audioRect.height<=(await page.locator('#nt-chart-scroll').boundingBox()).y);
 await fits();
 await page.locator('#ntp-visualizar').click();
 await page.locator('#ntp-midi-open').click();
 assert.ok(await page.locator('#ntm-choose').isVisible());
 await fits();
 await page.locator('#ntm-close').click();
 await page.locator('#ntp-instrument-open').click();
 await page.waitForSelector('#nt-vi-panel.open');
 await scrollBottom();
 await fits();
 await page.locator('#ntvi-close').click();
 await top.getByRole('button',{name:'Menu',exact:true}).click();
 await page.locator('#nt-mode-switch').click();
 await top.getByRole('button',{name:'Menu',exact:true}).click();
 await page.getByRole('button',{name:'Menu principal',exact:true}).click();
 assert.ok(await page.locator('#nt-app-menu.on').isVisible());
 await page.locator('#nt-app-menu').getByRole('button',{name:'✕ FECHAR MENU'}).click();
 await top.getByRole('button',{name:'Menu',exact:true}).click();
 await page.locator('#nt-mode-switch').click();
 await actions.getByRole('button',{name:'Próxima',exact:true}).click();
 assert.match(await page.locator('#stitle').textContent(),/Segunda música/);
 await actions.getByRole('button',{name:'Anterior',exact:true}).click();
 await top.getByRole('button',{name:'Cifra',exact:true}).click();
 await page.getByRole('button',{name:'Editar',exact:true}).click();
 const editor=page.locator('#nt-stage-editor');
 assert.ok(await editor.isVisible());
 await editor.getByRole('button',{name:'CANCELAR',exact:true}).click();
 await scrollBottom();
 await page.emulateMedia({media:'print'});
 assert.equal(await page.locator('#bar').isVisible(),false);
 assert.equal(await page.locator('#nt-chart-scroll').evaluate(node=>getComputedStyle(node).overflow),'visible');
 assert.deepEqual(errors,[]);
 await context.close();
}

async function menuInicial(browser){
 const context=await browser.newContext({viewport:{width:390,height:844},hasTouch:true});
 await context.addInitScript(()=>{
  localStorage.setItem('nt_navigation_mode','normal');
  const lastView=JSON.stringify({view:'stage',songId:'a',repId:'set',scroll:410,panel:'nt-stage-audio'});
  sessionStorage.setItem('cifras-posicao-leitura-v1',lastView);
  localStorage.setItem('cifras-posicao-leitura-v1',lastView);
 });
 let published=fixture;
 let releaseCatalog;
 const catalogReady=new Promise(resolve=>{releaseCatalog=resolve});
 await context.route('**/*', async route=>{
  const address=new URL(route.request().url());
  if(address.href===url)return route.fulfill({contentType:'text/html; charset=utf-8',body:html});
  if(address.pathname.endsWith('Dados_App_Cifras.json')){
   await catalogReady;
   return route.fulfill({json:published});
  }
  return route.fulfill({status:404});
 });
 const page=await context.newPage();
 await page.goto(url);
 async function assertMainMenu(){
  assert.ok(await page.locator('#nt-app-menu.on').isVisible());
  assert.equal(await page.locator('#nt-crumb').textContent(),'MENU PRINCIPAL');
  assert.equal(await page.locator('#stage').isVisible(),false);
 }
 await assertMainMenu();
 releaseCatalog();
 await page.waitForFunction(()=>db.reps.some(item=>item.id==='set'));
 await assertMainMenu();
 const sorted=['Águas','banda 2','Banda 10','Show','Zulu'];
 await page.evaluate(()=>ntSetMode('normal'));
 await page.locator('#replist .card').filter({hasText:'Zulu'}).waitFor();
 assert.deepEqual((await page.locator('#replist .card b').allTextContents()).filter(name=>sorted.includes(name)),sorted);
 await page.evaluate(()=>{ntSetMode('3d');ntMenu('reps')});
 assert.deepEqual((await page.locator('#nt-item-list .nt-item-name').allTextContents()).filter(name=>sorted.includes(name)),sorted);
 await page.evaluate(()=>{ntMenu('songs','set');ntBack()});
 assert.equal(await page.locator('#nt-item-list button[aria-current="true"] .nt-item-name').textContent(),'Show');
 await page.evaluate(()=>ntSetMode('normal'));
 await page.locator('#replist .card').filter({hasText:'Show'}).getByRole('button',{name:'ABRIR'}).click();
 await page.locator('#rsongs .song').filter({hasText:'Cifra para conferir'}).getByRole('button',{name:'ABRIR'}).click();
 await page.getByRole('button',{name:'Áudio',exact:true}).click();
 await page.locator('#nt-chart-scroll').evaluate(node=>{node.scrollTop=410});
 const offset=await page.locator('#nt-chart-scroll').evaluate(node=>node.scrollTop);
 assert.ok(offset>=400);
 published=JSON.parse(JSON.stringify(fixture));
 published.db.songs[0].title='Cifra atualizada durante a leitura';
 await page.evaluate(()=>atualizarDrive(true));
 await page.waitForFunction(()=>document.querySelector('#stitle').textContent.includes('atualizada durante a leitura'));
 assert.equal(await page.locator('#stage').isVisible(),true);
 assert.equal(await page.locator('#nt-stage-audio').isVisible(),true);
 assert.ok(Math.abs(await page.locator('#nt-chart-scroll').evaluate(node=>node.scrollTop)-offset)<=1);
 await page.getByRole('button',{name:'Próxima',exact:true}).click();
 assert.match(await page.locator('#stitle').textContent(),/Segunda música/);
 await page.reload();
 await page.waitForFunction(()=>song('a')?.title==='Cifra atualizada durante a leitura');
 await assertMainMenu();
 const carousel=page.locator('#nt-app-menu');
 await carousel.getByRole('button',{name:'Próximo',exact:true}).click();
 await carousel.locator('.nt-card').filter({hasText:'TODAS AS CIFRAS'}).click();
 await carousel.getByRole('button',{name:'Próximo',exact:true}).click();
 await carousel.locator('.nt-card').filter({hasText:'Segunda música'}).click();
 assert.match(await page.locator('#stitle').textContent(),/Segunda música/);
 await context.close();
}

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CIFRAS_CHROMIUM||undefined});
 try{
  for(const size of [[1280,800,3],[390,844,1],[320,640,1],[740,360,2],[1024,768,3]])await layout(browser,...size);
  await menuInicial(browser);
  console.log('Palco: barras, última linha, áudio, impressão e abertura no menu 3D verificados.');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
