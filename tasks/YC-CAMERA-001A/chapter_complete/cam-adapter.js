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
    if (e.target.closest("#mReset")) send("reset","map");
    if (e.target.closest("#mSetDest")) send("guide","map");
    if (e.target.closest("#setApply,#resKeep")) send("settings");
    if (e.target.closest("#btlExit")) send("leaveObserver","hud");
    if (e.target.closest("#optsFinal [data-i],#optsS1 [data-i],#optsS2 [data-i]")) send("choice","dialogue");
  },true);
  // Restore world input when the companion goes away.
  addEventListener("pagehide",()=>navigator.sendBeacon("/camera-events",JSON.stringify({action:"page",page:"hud"})));
  document.addEventListener("keydown",e=>{
    if(e.target.closest("input,textarea,[contenteditable=true]"))return;
    if(e.code==="Space" && normalize(page())==="dialogue"){e.preventDefault();send("skip","dialogue");}
  });
  let confirmAction="";
  document.addEventListener("click",e=>{
    const item=e.target.closest(".ext-pause-item[data-i]");
    if(item){
      const ix=item.dataset.i;
      confirmAction=ix==="2"?"load":ix==="5"?"title":"";
      if(ix==="1"){e.stopImmediatePropagation();send("save","pause");}
    }
    if(e.target.closest("#pmOk") && confirmAction){send(confirmAction,"pause");confirmAction="";}
    if(e.target.closest("#pmNo"))confirmAction="";
  },true);
  let dataKey="";
  function bindLedger(state){
    const data=window.EXT_DATA;
    if(!data || !Array.isArray(state.tasks))return;
    const key=JSON.stringify([page(),state.step,state.ap,state.grain,state.carrying,state.sides]);
    if(key===dataKey)return;
    dataKey=key;
    const sources=window.chapterItemTemplates ??= new Map(data.items.map(item=>[item.id,item]));
    const grain=sources.get("grain_bag"),jade=sources.get("jade_ring");
    const item=(template,fields)=>({...template,canUse:false,canDrop:false,canEquip:false,canSell:false,
      equipped:false,specialJade:false,quality:"章节记录",...fields});
    data.items=[item(jade,{qty:1,desc:"随身信物。战后可以从结算返回本场布阵前。",source:"码头苏醒"}),
      item(grain,{name:"交存粮草",qty:state.grain,desc:"已交付及田间协助所得粮草。",source:"本章任务"}),
      item(grain,{id:"held_grain",name:"肩上粮担",qty:Number(state.carrying),desc:"沿主路送到粮仓，交给仓管。",source:"田头农户"})];
    const nodes={boat:"dock",merchant:"market",farmer:"granary",keeper:"granary",pei:"hall",de:"drill",uncle:"hall",scout:"bridge"};
    data.quests=state.tasks.map(t=>({id:"ch"+t.id,cat:t.done?"已完成":"主线任务",title:t.title,
      status:t.done?"已完成":t.id===state.step?"当前目标":"稍后",nodeId:nodes[t.who],
      objectives:[{t:"第 "+t.day+" 天 · "+t.title,done:t.done}],reward:"主线进展，不消耗行动力"}));
    data.quests.push(...state.sides.map(t=>({id:"side"+t.who,cat:t.done?"已完成":"支线任务",title:t.title,
      status:t.done?"今日已完成":"可选",nodeId:nodes[t.who],objectives:[{t:t.title,done:t.done}],reward:t.reward+" +1 · 消耗 1 AP"})));
    if(normalize(page())==="inventory") document.querySelector(".ext-tab.on[data-cat]")?.click();
    if(normalize(page())==="codex" && window.EXT_STATE?.codexMain==="quests") document.querySelector(".ext-tab.on[data-cs]")?.click();
  }
  async function refresh(){
    try{
      const state=await (await fetch("/chapter-state")).json();
      if(state.step){
        bindLedger(state);
        const status=document.querySelector(".ext-pause-status > :nth-child(2)");
        if(status)status.textContent="第 "+state.day+" 日 · "+state.region+" · 行动力 "+state.ap+"/3 · "+state.goal;
        const locate=document.querySelector("#mSetDest");if(locate)locate.textContent="引路 · "+state.goal;
        const header=document.querySelector(".ext-inv-body .ext-card h2");
        if(header)header.title="章节粮草 "+state.grain+" · "+(state.carrying?"正在搬运":"空手");
      }
    }catch{}
    setTimeout(refresh,450);
  }
  refresh();nav();
})();