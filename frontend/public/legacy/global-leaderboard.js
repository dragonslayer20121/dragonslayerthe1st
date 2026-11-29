(() => {
  const CONFIG = {
    url: "https://lnryxnjknrxlgppbnujf.supabase.co",
    anonKey: "SET_PUBLISHABLE_KEY"
  };
  const table = "global_leaderboard";
  const root = document.createElement("section");
  root.className = "global-leaderboard";
  root.id = "globalLeaderboard";
  root.setAttribute("aria-label", "Global game leaderboard");
  root.innerHTML = '<div class="global-leaderboard-head"><div><div class="global-leaderboard-kicker">DRAGONSLAYER NETWORK</div><h2>GLOBAL LEADERBOARD</h2></div><button class="global-leaderboard-refresh" type="button">↻ Refresh</button></div><p class="global-leaderboard-sub">Players from every world. One shared ranking.</p><div class="global-leaderboard-tabs"><button type="button" data-board="all" aria-pressed="true">ALL WORLDS · XP</button><button type="button" data-board="shadow-hunt" aria-pressed="false">SHADOW HUNT</button></div><div class="global-leaderboard-list"><div class="global-leaderboard-state">Connecting to the global scoreboard…</div></div><p class="global-leaderboard-foot">Use a nickname only—never enter private information. Community scores are player-submitted and may not be independently verified.</p>';
  const anchor = document.querySelector("main") || document.body;
  anchor.insertAdjacentElement("afterend", root);
  const list = root.querySelector(".global-leaderboard-list");
  let entries = [], mode = "all", busy = false;
  const configured = CONFIG.anonKey && CONFIG.anonKey !== "SET_PUBLISHABLE_KEY";
  const headers = {"apikey":CONFIG.anonKey,"Authorization":"Bearer "+CONFIG.anonKey};
  function state(message){list.replaceChildren();const p=document.createElement("p");p.className="global-leaderboard-state";p.textContent=message;list.append(p);}
  function aggregate(){
    const players=new Map();
    entries.forEach(e=>{
      const key=String(e.player_name||"").toLocaleLowerCase();
      if(!key)return;
      const p=players.get(key)||{name:String(e.player_name),xp:0,best:0};
      p.xp+=Number(e.xp)||0;p.best=Math.max(p.best,Number(e.score)||0);
      players.set(key,p);
    });
    return [...players.values()].sort((a,b)=>mode==="all"?(b.xp-a.xp||b.best-a.best):(b.best-a.best||b.xp-a.xp)).slice(0,10);
  }
  function render(){
    list.replaceChildren();
    const rows=aggregate();
    if(!rows.length){state("No global scores yet. Be the first to claim a place.");return;}
    rows.forEach((p,i)=>{
      const row=document.createElement("div");row.className="global-leaderboard-row";
      const rank=document.createElement("span");rank.className="global-leaderboard-rank";rank.textContent="#"+(i+1);
      const name=document.createElement("span");name.className="global-leaderboard-player";name.textContent=p.name;
      const points=document.createElement("span");points.className="global-leaderboard-points";points.textContent=mode==="all"?p.xp.toLocaleString()+" XP":p.best+" pts";
      row.append(rank,name,points);list.append(row);
    });
  }
  async function refresh(){
    if(!configured){state("Global scores are being connected. The local game and progression remain available.");return;}
    if(busy)return;busy=true;state("Loading worldwide rankings…");
    try{
      const q=mode==="shadow-hunt"?"&game=eq.shadow-hunt":"";
      const response=await fetch(CONFIG.url+"/rest/v1/"+table+"?select=player_name,game,score,xp&order=created_at.desc&limit=1000"+q,{headers:{...headers,"Accept":"application/json"}});
      if(!response.ok)throw new Error("Leaderboard request failed");
      entries=await response.json();render();
    }catch{state("The global scoreboard is temporarily unavailable. Try refreshing in a moment.");}
    finally{busy=false;}
  }
  root.querySelectorAll("[data-board]").forEach(button=>button.addEventListener("click",()=>{
    mode=button.dataset.board;root.querySelectorAll("[data-board]").forEach(b=>b.setAttribute("aria-pressed",String(b===button)));refresh();
  }));
  root.querySelector(".global-leaderboard-refresh").addEventListener("click",refresh);
  window.DragonslayerLeaderboard={
    async submit({name,game="shadow-hunt",score=0,xp=0}){
      if(!configured)return {ok:false,reason:"not-configured"};
      const player_name=String(name||"").trim().replace(/\s+/g," ").slice(0,18);
      const safeScore=Math.max(0,Math.min(999,Math.floor(Number(score)||0)));
      const safeXp=Math.max(0,Math.min(10015,Math.floor(Number(xp)||0)));
      if(!player_name)return {ok:false,reason:"missing-name"};
      try{
        const response=await fetch(CONFIG.url+"/rest/v1/"+table,{method:"POST",headers:{...headers,"Content-Type":"application/json","Prefer":"return=minimal"},body:JSON.stringify({player_name,game:String(game).slice(0,32),score:safeScore,xp:safeXp})});
        if(!response.ok)throw new Error("Score submission failed");
        await refresh();return {ok:true};
      }catch{return {ok:false,reason:"offline"};}
    },
    refresh
  };
  refresh();
  window.setInterval(refresh,60000);
})();