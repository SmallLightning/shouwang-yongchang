// Injected only into the task-local HTTP response. Prototype sources stay read-only.
(() => {
  if (new URLSearchParams(location.search).has('liveBattle')) return;
  let chain = Promise.resolve();
  const page = () => location.hash.slice(1) || new URLSearchParams(location.search).get("page") || "other";
  const normalize = p => ["hud","map","inventory","codex","pause","settings"].includes(p) ? p :
    /^dir/.test(p) ? "dialogue" : p === "battle" ? "hud" : "other";
  function send(action, p=normalize(page())) {
    const cfg = window.EXT_STATE?.cfg || {};
    const msg = {action,page:p,sens:cfg.camSens??55,mouse:cfg.mouseSens??50,zoom:cfg.camZoom??60,
      invert:+Boolean(cfg.camInvert),auto:+(cfg.camAutoCenter!==false)};
    chain = chain.catch(()=>{}).then(()=>fetch("/camera-events",{method:"POST",
      headers:{"Content-Type":"application/json"},body:JSON.stringify(msg)}));
  }
  const nav = () => send(page()==="battle" ? "observe" : "page");
  addEventListener("hashchange",nav);
  document.addEventListener("click",e=>{
    if (e.target.closest("#setApply,#resKeep")) send("settings");
    if (e.target.closest("#btlExit")) send("leaveObserver","hud");
    if (e.target.closest("#optsFinal [data-i],#optsS1 [data-i],#optsS2 [data-i]")) send("choice","dialogue");
  },true);
  // Restore world input when the companion goes away.
  addEventListener("pagehide",()=>navigator.sendBeacon("/camera-events",JSON.stringify({action:"page",page:"hud"})));
  nav();
})();