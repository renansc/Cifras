(function(){
 const bar=document.getElementById("float");
 const controls=[...bar.querySelectorAll("[data-stage-panel]")];
 const reading=document.getElementById("nt-chart-scroll");
 function readingAtEnd(){
  return reading.scrollTop>0&&reading.scrollHeight-reading.clientHeight-reading.scrollTop<=2;
 }
 let keepEnd=false;
 reading.addEventListener("scroll",()=>{keepEnd=readingAtEnd()},{passive:true});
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
 window.ntCloseStagePanel=()=>changePanel(null);
 for(const button of controls){
  button.addEventListener("click",()=>changePanel(button.getAttribute("aria-expanded")==="true"?null:button));
 }
 bar.addEventListener("click",event=>{
  if(event.target.closest("[data-stage-close]"))window.ntCloseStagePanel();
 });
 bar.addEventListener("keydown",event=>{
  if(event.key!=="Escape")return;
  const open=controls.find(button=>button.getAttribute("aria-expanded")==="true");
  if(open){
   window.ntCloseStagePanel();
   open.focus();
  }
 });
 window.addEventListener("resize",applycols);
})();
