// This companion binds the prototype's deploy controls to the native encounter.
(() => {
  if (!new URLSearchParams(location.search).has("liveBattle")) return;
  const squads = {sq_archer:1,sq_spear:2,sq_shield:3,sq_reserve:4};
  const zones = {z_bridge:1,z_granary:2,z_dock:3};
  const names = ["","主陆路","侧翼","水岸","预备驻地"];
  const teams = ["弓队","枪队","刀盾队","预备队"];

  const get = s => document.querySelector(s);
  let state = {}, pending = false;
  function draw(cv,s) {
    const g=cv.getContext("2d");
    const w=cv.width=cv.clientWidth||600,h=cv.height=cv.clientHeight||240;
    const xy=(x,z)=>[(.10+.79*(x-48)/98)*w,(.20+.59*(z-42)/44)*h];
    g.fillStyle="#E5DCC6";g.fillRect(0,0,w,h);
    function path(points,color,width,dashes=[]) {
      g.beginPath();g.strokeStyle=color;g.lineWidth=width;g.setLineDash(dashes);
      points.forEach(([x,z],j)=>g[j?"lineTo":"moveTo"](...xy(x,z)));
      g.stroke();g.setLineDash([]);
    }
    for(const row of s.paths) for(const p of row) path(p,"#F3EFE4",6);
    for(const u of s.units) if(u.eta>0) path(s.paths[u.zone-1][u.to-1],"#8A5A3B",3,[8,6]);
    g.font='700 16px "Noto Serif SC",serif';g.lineWidth=2;
    s.pads.forEach(([x,z],j)=>{
      const [a,b]=xy(x,z);
      g.strokeStyle=j+1===s.zone?"#B5402F":"#8A5A3B";
      g.beginPath();g.arc(a,b,12,0,2*Math.PI);g.stroke();
      g.fillStyle="#2E2924";g.fillText(names[j+1],a-22,b+31);
    });
    s.units.forEach((u,j)=>{
      const [a,b]=xy(u.x,u.z);
      g.fillStyle=j+1===s.selected?"#B5402F":"#365F56";
      g.fillRect(a-5,b-5,10,10);g.fillText(teams[j],a+10,b-6);
    });
  }
  function paint(s) {
    const submit=get("#bAssign"),start=get("#bStart"),exit=get("#btlExit");
    if(!submit||!start||!exit) return;
    const banner=get(".ext-btl-grid .ext-tag.red");
    const label=get(".ext-btl-top .ext-hdr-l > :first-child");
    if(label && !label.contains(get(".ext-tabs"))) label.textContent="上金乡防";
    let canvas=get("#battleLiveSand");
    if(!canvas) {
      const original=get("#btlSand");if(original){canvas=original.cloneNode(false);canvas.id="battleLiveSand";original.style.setProperty("display","none","important");original.parentElement.style.position="relative";canvas.style.position="absolute";canvas.style.inset="0";original.after(canvas);}
    }
    for(const tab of document.querySelectorAll("[data-ph]")) {
      tab.disabled=true;tab.classList.toggle("on",tab.dataset.ph===s.phase);
    }
    if(!s.active) {
      get(".ext-btl-grid").style.display="none";
      exit.disabled=true;exit.textContent="等待 Dora 战斗入口";
      return;
    }
    get(".ext-btl-grid").style.removeProperty("display");
    const combat=s.phase==="combat",end=s.phase==="settle";
    const unit=s.units[s.selected-1];
    banner.textContent=end?"战后结算 · 综合损耗 "+s.loss+" · 伤员 "+s.wounded+" · 物资损失 "+s.supplies+" · 救援 "+s.rescued:
      "第 "+s.wave+" / "+s.waves+" 波 · 余令 "+s.orders+" · "+(combat?names[s.pressure.indexOf(Math.max(...s.pressure))+1]+"压力最高":s.forecast);
    get(".ext-btl-grid > :last-child > :first-child").textContent="义师编制 · 现员 "+s.units.reduce((n,u)=>n+u.count,0)+" 人";
    for(const card of document.querySelectorAll("[data-sq]")) {
      const i=squads[card.dataset.sq],u=s.units[i-1];
      if(!u)continue;
      card.classList.toggle("on",i===s.selected);
      card.children[0].querySelector("b").textContent=teams[i-1];
      card.children[0].querySelector("span").textContent=i===4?"弓队":teams[i-1];
      card.children[1].textContent=u.count+" 人 · 士气 "+Math.round(u.morale*100)+"%";
      card.children[2].textContent=u.eta>0?"行往"+names[u.to]+" · "+u.eta.toFixed(1)+" 秒 · 抵达后计入驻防":names[u.zone];
    }
    for(const card of document.querySelectorAll("[data-z]")) {
      const i=zones[card.dataset.z],p=s.pressure[i-1];
      if(p===undefined) continue;
      card.classList.toggle("on",i===s.zone);
      card.children[0].textContent=names[i];
      card.children[1].textContent="当前压力 "+p.toFixed(1);
      card.querySelector(".ext-bar i").style.width=Math.min(100,p*7)+"%";
      card.children[3].textContent="到位兵力 "+s.units.reduce((n,u)=>n+(u.zone===i&&!u.eta?u.count:0),0)+" 人";
    }
    if(canvas)draw(canvas,s);
    submit.disabled=end||(combat?(s.cooldown>0||s.pressure[s.zone-1]<=0):(s.orders===0||unit.eta>0||unit.zone===s.zone||unit.count<=0));
    submit.textContent=combat?"援护"+names[s.zone]+(s.cooldown>0?" · 冷却":""):"调动"+teams[s.selected-1]+"至"+names[s.zone];
    start.disabled=combat||end;start.textContent="开始第 "+s.wave+" 波";
    exit.disabled=!end;exit.textContent=end?"继续剧情 / 返回探索":"结算后返回探索";
  }
  document.addEventListener("click",async e=>{
    const el=e.target.closest("[data-sq],[data-z],[data-ph],#bAssign,#bStart,#btlExit");
    if(!el)return;
    e.preventDefault();e.stopImmediatePropagation();
    if(!state.active||el.disabled||pending) return;
    let action,arg=0;
    if(el.dataset.sq){action="squad";arg=squads[el.dataset.sq];}
    else if(el.dataset.z){action="zone";arg=zones[el.dataset.z];}
    else action={bAssign:state.phase==="combat"?"aid":"move",bStart:"start",btlExit:"exit"}[el.id];
    if(!action)return;
    pending=true;
    try{await fetch("/battle-command",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({token:state.token,phase:state.phase,wave:state.wave,action,arg})});}
    finally{pending=false;}
  },true);
  async function update() {
    try{const r=await fetch("/battle-state",{cache:"no-store"});state=await r.json();paint(state);}
    catch { /* Retry a concurrently replaced snapshot on the next poll. */ }
    setTimeout(update,180);
  }
  update();
})();