(function(){
 const stageRoot=document.getElementById("stage");
 const controls=[...stageRoot.querySelectorAll("[data-stage-panel]")];
 const reading=document.getElementById("nt-chart-scroll");
 let keepEnd=false;
 function readingAtEnd(){
  return reading.scrollTop>0&&reading.scrollHeight-reading.clientHeight-reading.scrollTop<=2;
 }
 reading.addEventListener("scroll",()=>{
  keepEnd=readingAtEnd();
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
 }
 window.ntRefreshViewAfterSync=previousSong=>{
  if(stageRoot.classList.contains("on")&&song(sid)){
   const current=song(sid);
   updateStageOrder(sid,rep);
   if(["title","artist","key","text","html"].some(key=>current[key]!==previousSong?.[key])){
    const offset=reading.scrollTop;
    renderStageChart(current);
    reading.scrollTop=offset;
   }else notes();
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
 window.addEventListener("resize",applycols);
})();
