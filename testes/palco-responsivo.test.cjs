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
 db:{version:7,reps:[{id:'set',name:'Show',songs:['a','b']}],songs:[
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
  localStorage.setItem('nt_navigation_mode','normal');
  localStorage.setItem('palco_colunas','3');
 });
 await context.route('**/*', route=>{
  const address=new URL(route.request().url());
  if(address.href===url)return route.fulfill({contentType:'text/html; charset=utf-8',body:html});
  if(address.pathname.endsWith('Dados_App_Cifras.json'))return route.fulfill({json:fixture});
  return route.fulfill({status:404});
 });
 await page.goto(url);
 const mainMenu=page.getByRole('navigation',{name:'Menu 2D'});
 const heights=await mainMenu.locator('summary, :scope > button').evaluateAll(elements=>
  [...new Set(elements.map(element=>Math.round(element.getBoundingClientRect().top)))]);
 assert.equal(heights.length,1,'O menu 2D deve ficar em uma linha em '+width);
 await mainMenu.getByText('Gerir',{exact:true}).click();
 await mainMenu.getByRole('button',{name:'Todas as cifras',exact:true}).click();
 await page.locator('#songs .song').filter({hasText:'Cifra para conferir'}).getByRole('button',{name:'ABRIR'}).click();
 await page.waitForSelector('#stage.on');
 const actions=page.getByRole('navigation',{name:'Controles da cifra'});
 const y=await actions.getByRole('button').evaluateAll(elements=>[
  ...new Set(elements.map(element=>Math.round(element.getBoundingClientRect().top)))]);
 assert.equal(y.length,1,'A barra do palco deve ficar em uma linha em '+width);

 const last=page.locator('#chart').getByText(lastLine,{exact:true});
 async function scrollBottom() {
  await page.locator('#nt-chart-scroll').evaluate(node=>{node.scrollTop=node.scrollHeight});
 }
 async function fits() {
  const chart=await page.locator('#nt-chart-scroll').boundingBox();
  const dock=await page.locator('#float').boundingBox();
  const end=await last.boundingBox();
  assert.ok(chart.y+chart.height<=dock.y+1,'A barra cobre a região da cifra em '+width);
  assert.ok(end.y>=chart.y-1&&end.y+end.height<=dock.y+1,'A última linha não está visível em '+width);
  assert.ok(dock.y+dock.height<=height+1,'A barra passa da altura disponível em '+width);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'A página tem rolagem horizontal em '+width);
 }
 await scrollBottom();
 await fits();
 await actions.getByRole('button',{name:'Cifra',exact:true}).click();
 assert.equal(await page.locator('#chart').getAttribute('data-columns'),String(maxColumns));
 assert.equal(await page.getByRole('button',{name:'3 col.'}).isEnabled(),maxColumns===3);
 await fits();
 await actions.getByRole('button',{name:'Áudio',exact:true}).click();
 assert.equal(await page.locator('#nt-stage-chart-options').isVisible(),false);
 await fits();
 await page.evaluate(()=>{window.open=url=>{window.testYoutubeOpened=url}});
 await page.locator('#ntp-search').click();
 assert.equal(await page.evaluate(()=>window.testYoutubeOpened),youtube);
 await page.locator('#ntp-visualizar').click();
 assert.ok(await page.locator('#ntp-frame-wrap').isVisible());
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
 await actions.getByRole('button',{name:'Menu',exact:true}).click();
 await page.locator('#nt-mode-switch').click();
 await actions.getByRole('button',{name:'Menu',exact:true}).click();
 await page.getByRole('button',{name:'Menu principal',exact:true}).click();
 assert.ok(await page.locator('#nt-app-menu.on').isVisible());
 await page.locator('#nt-app-menu').getByRole('button',{name:'✕ FECHAR MENU'}).click();
 await actions.getByRole('button',{name:'Menu',exact:true}).click();
 await page.locator('#nt-mode-switch').click();
 await actions.getByRole('button',{name:'Próxima',exact:true}).click();
 assert.match(await page.locator('#stitle').textContent(),/Segunda música/);
 await actions.getByRole('button',{name:'Anterior',exact:true}).click();
 await actions.getByRole('button',{name:'Cifra',exact:true}).click();
 await page.getByRole('button',{name:'Editar',exact:true}).click();
 const editor=page.locator('#nt-stage-editor');
 assert.ok(await editor.isVisible());
 await editor.getByRole('button',{name:'CANCELAR',exact:true}).click();
 await scrollBottom();
 await page.emulateMedia({media:'print'});
 assert.equal(await page.locator('#float').isVisible(),false);
 assert.equal(await page.locator('#nt-chart-scroll').evaluate(node=>getComputedStyle(node).overflow),'visible');
 assert.deepEqual(errors,[]);
 await context.close();
}

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CIFRAS_CHROMIUM||undefined});
 try{
  for(const size of [[1280,800,3],[390,844,1],[320,640,1],[740,360,2]])await layout(browser,...size);
  console.log('Palco: última linha, barra única, menus, MIDI e impressão verificados em quatro tamanhos.');
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
