(function(){
 const stageRoot=document.getElementById("stage");
 const controls=[...stageRoot.querySelectorAll("[data-stage-panel]")];
 const reading=document.getElementById("nt-chart-scroll");
 const key="cifras-posicao-leitura-v1";
 let keepEnd=false,ready=false,queuedSave=0;
 let previous=null;
 try{previous=JSON.parse(sessionStorage.getItem(key)||localStorage.getItem(key)||"null")}catch{}

 function readingAtEnd(){
  return reading.scrollTop>0&&reading.scrollHeight-reading.clientHeight-reading.scrollTop<=2;
 }
 function rememberView(){
  clearTimeout(queuedSave);
  if(!ready)return;
  const current=stageRoot.classList.contains("on")
   ?{view:"stage",songId:sid,repId:rep,scroll:reading.scrollTop,
     panel:controls.find(button=>button.getAttribute("aria-expanded")==="true")?.getAttribute("aria-controls")}
   :{view:document.querySelector("#shell .view.on")?.id,repId:rep,search:document.getElementById("libq").value};
  const value=JSON.stringify(current);
  try{sessionStorage.setItem(key,value)}catch{}
  try{localStorage.setItem(key,value)}catch{}
 }
 reading.addEventListener("scroll",()=>{
  keepEnd=readingAtEnd();
  clearTimeout(queuedSave);
  queuedSave=setTimeout(rememberView,150);
 },{passive:true});
 if(window.ResizeObserver){
  new ResizeObserver(()=>{
   if(keepEnd&&reading.scrollTop>0)reading.scrollTop=reading.scrollHeight;
  }).observe(reading);
 }
 function changePanel(active){
  const atEnd=readingAtEnd();
  for(const button of controls){
   const open=button===active;
   button.setAttribute("aria-expanded",String(open));
   document.getElementById(button.getAttribute("aria-controls")).hidden=!open;
  }
  if(atEnd)reading.scrollTop=reading.scrollHeight;
  rememberView();
 }
 function restoreView(){
  ready=true;
  if(!previous||document.getElementById("nt-vi-panel")?.classList.contains("open"))return;
  if(previous.view==="stage"&&song(previous.songId)){
   stage(previous.songId,previous.repId);
   changePanel(controls.find(button=>button.getAttribute("aria-controls")===previous.panel));
   reading.scrollTop=Math.max(0,Number(previous.scroll)||0);
   if(typeof ntApplyMode==="function")ntApplyMode();
  }else if(previous.view==="rep"&&R(previous.repId)){
   openrep(previous.repId);
  }else if(previous.view==="library"){
   document.getElementById("libq").value=typeof previous.search==="string"?previous.search:"";
   library();
  }
  rememberView();
 }
 window.ntRememberStageView=rememberView;
 window.ntRefreshViewAfterSync=previousSong=>{
  if(stageRoot.classList.contains("on")&&song(sid)){
   const current=song(sid);
   updateStageOrder(sid,rep);
   if(["title","artist","key","text","html"].some(key=>current[key]!==previousSong?.[key])){
    const offset=reading.scrollTop;
    renderStageChart(current);
    reading.scrollTop=offset;
   }else notes();
   rememberView();
   return;
  }
  const view=document.querySelector("#shell .view.on")?.id;
  if(view==="rep"&&R(rep))openrep(rep);
  else if(view==="library")library();
  else reps();
 };
 window.ntCloseStagePanel=()=>changePanel(null);
 for(const button of controls){
  button.addEventListener("click",()=>changePanel(button.getAttribute("aria-expanded")==="true"?null:button));
 }
 stageRoot.addEventListener("click",event=>{
  if(event.target.closest("[data-stage-close]"))window.ntCloseStagePanel();
 });
 stageRoot.addEventListener("keydown",event=>{
  if(event.key!=="Escape")return;
  const open=controls.find(button=>button.getAttribute("aria-expanded")==="true");
  if(open){
   window.ntCloseStagePanel();
   open.focus();
  }
 });
 document.addEventListener("visibilitychange",()=>{if(document.hidden)rememberView()});
 window.addEventListener("pagehide",rememberView);
 document.addEventListener("DOMContentLoaded",restoreView,{once:true});
 window.addEventListener("resize",applycols);
})();
