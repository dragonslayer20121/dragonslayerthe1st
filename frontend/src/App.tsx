import { useEffect, useMemo, useRef, useState } from "react";
import MinecraftPage from "./MinecraftPage";

const worlds = [
  ["shadow","THE SHADOW MONARCH","Command the darkness. A black-and-crimson realm shaped by shadow soldiers and monarch authority.","♜"],
  ["naruto","NARUTO — SHINOBI LEGACY","Feel the Will of Fire: shinobi bonds, hidden villages and the resolve of the Nine-Tails.","◎"],
  ["black-clover","BLACK CLOVER — WIZARD KING","Grimoires, rival squads, anti-magic and the climb toward the Wizard King.","♣"],
  ["bleach","BLEACH — SOUL REAPER","Zanpakutō, Soul Reapers, Hollow masks and battles beyond life and death.","⚔"],
  ["tensura","TENSURA — RIMURU TEMPEST","Build a nation from the impossible with magic, monster allies and evolving skills.","◆"],
  ["jailer-2","JAILER 2 — TIGER'S RETURN","A dark gold-and-crimson tribute to Tiger Muthuvel Pandian and the Jailer legacy.","虎"],
  ["avengers","MARVEL — AVENGERS","Heroic alliances, cosmic threats and the power to stand together.","A"],
  ["spider-verse","SPIDER-MAN — ACROSS THE SPIDER-VERSE","Neon colours, glitch energy, web-slinging heroes and infinite dimensions.","⌘"],
  ["spider-brand-new-day","SPIDER-MAN — BRAND NEW DAY","Classic red-and-blue hero energy, street-level adventures and a fresh start.","✣"],
  ["itachi","ITACHI UCHIHA — THE SHARINGAN","Crimson Sharingan light, silent crows, genjutsu and the path of the Akatsuki.","写"],
  ["boruto-roast","BORUTO — THE TOTALLY NOT NARUTO ERA","A playful roast-world for the sequel era. Average was removed from the bloodline.","?"],
  ["life-cycle","BORN TO STUDY. WORK. REPEAT. DIE.","Humanity's questionable tutorial: school, exams, work, bills and roll credits.","⌛"],
  ["hunter-x-hunter","HUNTER × HUNTER","Nen, dangerous exams, impossible journeys and unforgettable rivalries.","✦"],
  ["thalapathy-vijay","VIJAY — THE THALAPATHY WORLD","Mass moments, memorable roles, sharp style and big-screen energy.","★"],
  ["kgf-rocky","KGF — ROCKY BHAI","Ambition, power, loyalty and a kingdom built with an unbreakable will.","₭"],
  ["pushpa","PUSHPA — THE RULE","A rugged world of grit, swagger, forest trails and a rise that refuses to bow.","♠"],
  ["kantara","KANTARA — THE DIVINE MYSTERY","A world rooted in the land, ancient traditions and forest folklore.","ॐ"],
  ["berserk-guts","BERSERK — GUTS, THE BLACK SWORDSMAN","A dark fantasy tribute to Guts and his relentless struggle to survive.","⚔"],
  ["minecraft","MINECRAFT — VANILLA SURVIVAL","Gather resources, build, explore and take on the Ender Dragon in pure vanilla Minecraft.","▦"]
] as const;


const worldArtwork: Record<string,string> = Object.fromEntries(["shadow","naruto","black-clover","bleach","tensura","jailer-2","avengers","spider-verse","spider-brand-new-day","itachi","boruto-roast","life-cycle","hunter-x-hunter","thalapathy-vijay","kgf-rocky","pushpa","kantara","berserk-guts","minecraft"].map((key)=>[key,"/art/worlds/worlds.svg"]));
const worldArtPosition: Record<string,string> = Object.fromEntries(["shadow","naruto","black-clover","bleach","tensura","jailer-2","avengers","spider-verse","spider-brand-new-day","itachi","boruto-roast","life-cycle","hunter-x-hunter","thalapathy-vijay","kgf-rocky","pushpa","kantara","berserk-guts","minecraft"].map((key,i)=>[key,`${(i%4)*100/3}% ${Math.floor(i/4)*100/4}%`]));

const profiles = [
  {name:"GitHub",icon:"github",color:"ffffff",username:"dragonslayer20121",url:"https://github.com/dragonslayer20121"},
  {name:"Roblox",icon:"roblox",color:"ffffff",username:"keshavthehindugod",url:""},
  {name:"Discord",icon:"discord",color:"5865F2",username:"deaddragon987",url:""},
  {name:"Instagram",icon:"instagram",color:"E4405F",username:"Aayush Anil · @dragonslayerthe1st",url:"https://www.instagram.com/dragonslayerthe1st/"},
  {name:"YouTube",icon:"youtube",color:"FF0033",username:"@dragonslayer64",url:"https://www.youtube.com/@dragonslayer64"},
  {name:"Steam",icon:"steam",color:"ffffff",username:"Not added yet",url:""},
  {name:"More portals",icon:"plus",color:"EF3764",username:"Add another platform when ready",url:""}
] as const;
const portalCopy: Record<string,{title:string;kicker:string;description:string}> = {
  shadow:{title:"SHADOW MONARCH",kicker:"SYSTEM // SHADOW AWAKENING",description:"The shadows answer. Your world begins now."},
  naruto:{title:"SHINOBI LEGACY",kicker:"THE WILL OF FIRE NEVER FADES",description:"Your ninja way begins here. Believe it."},
  "black-clover":{title:"WIZARD KING",kicker:"A GRIMOIRE HAS CHOSEN YOU",description:"Even without magic, your will can shake the kingdom."},
  bleach:{title:"SOUL REAPER",kicker:"YOUR SPIRITUAL PRESSURE RISES",description:"Draw your blade. The boundary between worlds is waiting."},
  tensura:{title:"RIMURU TEMPEST",kicker:"THE SLIME EVOLVES",description:"Gather your allies and build a nation beyond expectations."},
  itachi:{title:"ITACHI UCHIHA",kicker:"CRIMSON EYES // SILENT CROWS",description:"Step into the shadows of the Uchiha prodigy."},
  "spider-verse":{title:"SPIDER-VERSE",kicker:"ACROSS THE MULTIVERSE",description:"Step into a neon world of webs, colour, and comic-book style."},
  minecraft:{title:"MINECRAFT // VANILLA",kicker:"YOUR WORLD. YOUR RULES.",description:"Gather, craft, build, explore, and write your own survival story."},
  "berserk-guts":{title:"GUTS // THE BLACK SWORDSMAN",kicker:"THE STRUGGLE NEVER ENDS",description:"A dark fantasy world of hardship and unbreakable resolve."}
};

type Page = "home" | "worlds" | "shadow" | "minecraft" | "settings" | "guide";
const pages: {id:Page;label:string}[] = [
  {id:"home",label:"Main Hub"},{id:"worlds",label:"Worlds"},{id:"shadow",label:"Shadow Hunt"},
  {id:"minecraft",label:"Minecraft"},{id:"settings",label:"Settings"},{id:"guide",label:"How To Use"}
];
const readPage = (): Page => {
  const p = location.hash.slice(1) as Page;
  return pages.some(x=>x.id===p) ? p : "home";
};
function readSettings() {
  try { return {...{quality:"balanced",embers:true,mist:true,scanlines:false,reducedMotion:false,cursorGlow:true},...JSON.parse(localStorage.getItem("shadowHubSettingsV1")||"{}")}; }
  catch { return {quality:"balanced",embers:true,mist:true,scanlines:false,reducedMotion:false,cursorGlow:true}; }
}

function HomePage({go,world,setWorld,openPortal}:{go:(p:Page)=>void;world:string;setWorld:(v:string)=>void;openPortal:()=>void}) {
  const current = worlds.find(w=>w[0]===world) ?? worlds[0];
  const [visited,setVisited] = useState<string[]>(()=>{try{return JSON.parse(localStorage.getItem("dragonslayerVisited")||"[]")}catch{return[]}});
  const travel = () => { const next=worlds[(worlds.findIndex(w=>w[0]===world)+1)%worlds.length]; setWorld(next[0]); const v=[...new Set([...visited,next[0]])];setVisited(v);localStorage.setItem("dragonslayerVisited",JSON.stringify(v)); };
  const quests = ["Visit the Worlds page","Explore a new universe","Open the How To Use guide"];
  const today=new Date().toLocaleDateString("en-CA");
  const [done,setDone] = useState<boolean[]>(()=>{try{const saved=JSON.parse(localStorage.getItem("dragonslayerQuests")||"null");if(Array.isArray(saved))return saved;return saved?.date===today&&Array.isArray(saved.done)?saved.done:[false,false,false];}catch{return [false,false,false]}});
  const toggleQuest=(i:number)=>{const next=done.map((v,j)=>i===j?!v:v);setDone(next);localStorage.setItem("dragonslayerQuests",JSON.stringify({date:today,done:next}));};
  return <div className="react-page home-page">
    <section className="hero-panel"><span className="eyebrow">{current[3]} WORLD // {String(worlds.findIndex(w=>w[0]===world)+1).padStart(2,"0")}</span><h1>{current[1]}</h1><p>{current[2]}</p><blockquote>“{world==="shadow"?"The shadows answer to their monarch.":current[1]+" — your next world awaits."}”</blockquote><div className="hero-actions"><button onClick={()=>go("worlds")}>EXPLORE WORLDS ↗</button><button className="secondary" onClick={()=>go("shadow")}>PLAY SHADOW HUNT</button></div></section>
    <section className="content-section"><div className="section-heading"><h2>✦ ADVENTURE SYSTEM</h2><span>TRAVEL · QUESTS · COLLECTION</span></div><div className="feature-grid">
      <article className="feature-card"><small>WORLD TRAVEL</small><h3>THE MULTIVERSE GATE</h3><p>Jump between themed worlds. Every trip adds to your explorer progress.</p><div className="travel-display"><b>{current[1]}</b><span>WORLD {worlds.findIndex(w=>w[0]===world)+1} / {worlds.length}</span></div><button onClick={travel}>TRAVEL TO NEXT WORLD ↗</button></article>
      <article className="feature-card"><small>DAILY MISSIONS</small><h3>TODAY'S QUESTS</h3>{quests.map((q,i)=><label className="quest-row" key={q}><input type="checkbox" checked={!!done[i]} onChange={()=>toggleQuest(i)}/>{q}</label>)}<div className="progress-track"><i style={{width:(done.filter(Boolean).length/3*100)+"%"}}/></div><p>{done.filter(Boolean).length}/3 completed</p></article>
      <article className="feature-card"><small>MILESTONES</small><h3>ACHIEVEMENTS</h3><div className="vault-grid">{[{label:"FIRST STEPS",ok:visited.length>=1},{label:"WORLD HOPPER",ok:visited.length>=5},{label:"MULTIVERSE EXPLORER",ok:visited.length>=10},{label:"DAILY CLEAR",ok:done.every(Boolean)}].map(a=><div className={"vault-item "+(a.ok?"unlocked":"")} key={a.label}><b>{a.ok?"★":"🔒"}</b><span>{a.label}</span></div>)}</div><p>{visited.length} of 19 worlds discovered.</p></article>
      <article className="feature-card"><small>CHARACTER VAULT</small><h3>COLLECTION</h3><div className="vault-grid">{[{name:"Sung Jinwoo",world:"shadow",symbol:"♜"},{name:"Rimuru",world:"tensura",symbol:"◉"},{name:"Naruto",world:"naruto",symbol:"卍"},{name:"Itachi",world:"itachi",symbol:"写"},{name:"Spider-Man",world:"spider-verse",symbol:"蜘蛛"},{name:"Steve",world:"minecraft",symbol:"▦"}].map(c=>{const unlocked=visited.includes(c.world);return <div className={"vault-item "+(unlocked?"unlocked":"")} key={c.world}><b>{unlocked?c.symbol:"?"}</b><span>{unlocked?c.name:"???"}</span></div>;})}</div><p>{visited.length>0?"Explore more worlds to unlock characters.":"Visit a world to discover its character."}</p><button className="secondary" onClick={()=>go("worlds")}>OPEN COLLECTION</button></article>
    </div></section>
    <section className="content-section" id="profiles"><div className="section-heading"><h2>◆ MY IDENTITIES</h2><span>SELECT A PORTAL TO ENTER</span></div><div className="identity-grid">{profiles.map(p=><article className="identity-card" key={p.name}><div className="identity-card-top"><span className="identity-logo">{p.icon==="plus"?"+":p.name.slice(0,1)}</span><b>{p.name}</b></div><p>{p.username}</p><div className="identity-actions"><button className="secondary" onClick={()=>{void navigator.clipboard.writeText(p.username).catch(()=>{});}}>COPY USERNAME</button>{p.url?<a href={p.url} target="_blank" rel="noreferrer">VISIT PORTAL ↗</a>:<span className="identity-missing">LINK NOT ADDED</span>}</div></article>)}</div><p className="identity-note">A couple of links are still missing. Don’t share passwords or private account details here.</p></section>
    <section className="content-section"><div className="section-heading"><h2>✦ CHARACTER PORTAL</h2><span>OPEN YOUR CURRENT WORLD</span></div><div className="identity-panel"><p>Open the character portal for {current[1]} and its world-specific awakening text.</p><button onClick={openPortal}>OPEN CHARACTER PORTAL ↗</button></div></section>
    <footer className="site-footer" title="Some messages are hidden in plain sight." onClick={()=>window.dispatchEvent(new Event("dragon-footer-click"))}>MADE BY AAYUSH<br/><b>OWNER: AAYUSH — DRAGONSLAYER THE 1ST</b><br/>COLLABORATORS: CHATGPT · JINWOO</footer>
  </div>;
}

function WorldsPage({select}:{select:(id:string)=>void}) {
 return <div className="react-page"><div className="page-intro"><span className="eyebrow">MULTIVERSE SELECT // 019 WORLDS</span><h1>CHOOSE YOUR WORLD</h1><p>Choose a universe. Each world brings its own atmosphere and identity to your hub.</p></div><div className="world-grid">{worlds.map((w,i)=><article className="world-card" key={w[0]}><div className="world-art"><div className="world-art-image" style={{backgroundImage:`url(${worldArtwork[w[0]]})`,backgroundPosition:worldArtPosition[w[0]]}} /></div><div className="world-topline"><span>WORLD {String(i+1).padStart(2,"0")}</span><b>{w[3]}</b></div><h2>{w[1]}</h2><p>{w[2]}</p><button onClick={()=>select(w[0])}>SELECT WORLD ↗</button></article>)}</div></div>;
}

function SettingsPage({settings,setSettings,music,setMusic,sfx,setSfx}:{settings:any;setSettings:(s:any)=>void;music:boolean;setMusic:(v:boolean)=>void;sfx:boolean;setSfx:(v:boolean)=>void}) {
 const update=(key:string,value:any)=>{const next={...settings,[key]:value};if(key==="quality"){if(value==="low"){next.mist=false;next.embers=false;}else{next.mist=true;next.embers=true;}}setSettings(next);localStorage.setItem("shadowHubSettingsV1",JSON.stringify(next));};
 return <div className="react-page narrow-page"><div className="page-intro"><span className="eyebrow">YOUR SPACE · YOUR RULES</span><h1>GRAPHICS & SETTINGS</h1><p>Choose how much animation you want. Your settings are saved in this browser.</p></div>
 <section className="settings-card"><h2>Graphics preset</h2><p>Pick the balance between visual effects and smoothness.</p><div className="preset-row">{[["low","LOW POWER"],["balanced","BALANCED"],["high","HIGH VISUALS"]].map(([v,l])=><button key={v} className={settings.quality===v?"selected":""} onClick={()=>update("quality",v)}>{l}</button>)}</div>
 <h2>Custom controls</h2>{[["embers","Ember particles","Floating sparks on the background."],["mist","Animated mist","Slow-moving background colour layers."],["scanlines","Scanline overlay","Subtle screen texture."],["reducedMotion","Reduced motion","Stops decorative movement."],["cursorGlow","Cursor glow","Use a subtle custom pointer effect on desktop."]].map(([k,l,d])=><label className="setting-row" key={k}><span><b>{l}</b><small>{d}</small></span><input type="checkbox" checked={!!settings[k]} onChange={e=>update(k,e.target.checked)}/></label>)}
 <h2>Audio</h2><label className="setting-row"><span><b>Background music</b><small>Original ambient synth generated in the browser.</small></span><input type="checkbox" checked={music} onChange={e=>setMusic(e.target.checked)}/></label><label className="setting-row"><span><b>Sound effects</b><small>Short synthesized UI sounds.</small></span><input type="checkbox" checked={sfx} onChange={e=>setSfx(e.target.checked)}/></label>
 <div className="settings-actions"><button onClick={()=>{const s={quality:"balanced",embers:true,mist:true,scanlines:false,reducedMotion:false,cursorGlow:true};setSettings(s);localStorage.setItem("shadowHubSettingsV1",JSON.stringify(s));}}>RESET TO BALANCED</button></div><p className="settings-tip">Recommended for slower laptops: LOW POWER + Reduced motion.</p></section></div>;
}

function GuidePage({go}:{go:(p:Page)=>void}) {
 const steps=[["01 // THEMES","Choose your world","Open WORLDS and select from 19 universes. Your choice is saved in this browser."],["02 // CHARACTER PORTAL","Explore the hub","Use the Main Hub to explore the multiverse gate, quests and collection."],["03 // SOUND & EFFECTS","Customize the atmosphere","Open Graphics & Settings to change effects and background music."],["04 // WORLDS","Explore your favourites","Choose an anime, superhero, Indian cinema or Minecraft universe."],["05 // SHADOW HUNT","Play the mini-game","Enter a nickname, start the round, then click the glowing orb before time runs out."],["06 // PERFORMANCE","Keep it smooth","Choose LOW POWER and Reduced motion if your device struggles."]];
 return <div className="react-page narrow-page"><div className="page-intro"><span className="eyebrow">QUICK GUIDE</span><h1>HOW TO USE THE HUB</h1><p>A quick guide to the main hub, all 19 worlds, settings and Shadow Hunt.</p></div><div className="guide-list">{steps.map(([n,t,d])=><article className="guide-card" key={n}><small>{n}</small><h2>{t}</h2><p>{d}</p></article>)}</div><button onClick={()=>go("worlds")}>CHOOSE A WORLD ↗</button><p className="settings-tip">The Shadow Hunt leaderboard is stored locally in this browser; it is not a shared online leaderboard.</p></div>;
}

function ShadowHuntPage() {
 const [name,setName]=useState("");
 const [playing,setPlaying]=useState(false);
 const [finished,setFinished]=useState(false);
 const [score,setScore]=useState(0);
 const [seconds,setSeconds]=useState(30);
 const [orb,setOrb]=useState({x:50,y:50});
 const [board,setBoard]=useState<{name:string;score:number}[]>(()=>{try{return JSON.parse(localStorage.getItem("shadowMonarchHuntLeaderboardV1")||localStorage.getItem("shadowHuntLeaderboard")||"[]")}catch{return[]}});
 const [progress,setProgress]=useState(()=>{try{const p=JSON.parse(localStorage.getItem("shadowMonarchProgressionV1")||"null");return p&&typeof p==="object"?{xp:Math.max(0,Number(p.xp)||0),hunts:Math.max(0,Number(p.hunts)||0),totalOrbs:Math.max(0,Number(p.totalOrbs)||0),bestScore:Math.max(0,Number(p.bestScore)||0),unlocked:Array.isArray(p.unlocked)?p.unlocked.filter((x:any)=>typeof x==="string"):[]}:{xp:0,hunts:0,totalOrbs:0,bestScore:0,unlocked:[] as string[]}}catch{return {xp:0,hunts:0,totalOrbs:0,bestScore:0,unlocked:[] as string[]}}});
 const ranks=[{xp:0,title:"E-RANK HUNTER"},{xp:100,title:"D-RANK HUNTER"},{xp:300,title:"C-RANK HUNTER"},{xp:650,title:"B-RANK HUNTER"},{xp:1100,title:"A-RANK HUNTER"},{xp:1800,title:"S-RANK HUNTER"},{xp:2800,title:"SHADOW COMMANDER"},{xp:4200,title:"SHADOW MONARCH"}];
 const badges=[{id:"first-hunt",label:"FIRST HUNT",test:(p:any)=>p.hunts>=1},{id:"orb-hunter",label:"ORB HUNTER",test:(p:any)=>p.totalOrbs>=25},{id:"centurion",label:"CENTURION",test:(p:any)=>p.totalOrbs>=100},{id:"high-scorer",label:"HIGH SCORER",test:(p:any)=>p.bestScore>=25},{id:"veteran",label:"VETERAN",test:(p:any)=>p.hunts>=10},{id:"monarch",label:"MONARCH AWAKENED",test:(p:any)=>p.xp>=4200}];
 const rank=[...ranks].reverse().find(r=>progress.xp>=r.xp)||ranks[0];
 const level=Math.floor(progress.xp/100)+1, within=progress.xp%100;
 useEffect(()=>{if(!playing)return;const id=window.setInterval(()=>setSeconds(s=>{if(s<=1){setPlaying(false);return 0;}return s-1;}),1000);return()=>clearInterval(id);},[playing]);
 useEffect(()=>{if(!playing&&seconds===0&&!finished){setFinished(true);const next=[...board,{name:name.trim()||"Hunter",score}].sort((a,b)=>b.score-a.score).slice(0,10);setBoard(next);localStorage.setItem("shadowMonarchHuntLeaderboardV1",JSON.stringify(next));localStorage.setItem("shadowHuntLeaderboard",JSON.stringify(next));const updated={...progress,xp:progress.xp+score*10+25,hunts:progress.hunts+1,totalOrbs:progress.totalOrbs+score,bestScore:Math.max(progress.bestScore,score)};updated.unlocked=badges.filter(b=>b.test(updated)).map(b=>b.id);setProgress(updated);localStorage.setItem("shadowMonarchProgressionV1",JSON.stringify(updated));}},[playing,seconds,finished]);
 const start=()=>{if(!name.trim())return;setFinished(false);setScore(0);setSeconds(30);setPlaying(true);setOrb({x:10+Math.random()*80,y:10+Math.random()*80});};
 return <div className="react-page narrow-page"><div className="page-intro"><span className="eyebrow">30 SECONDS · CATCH THE ORBS</span><h1>SHADOW HUNT</h1><p>Enter a nickname, start the round, then click the glowing orb as quickly as you can. Every hunt earns XP and moves you through the hunter ranks.</p></div>
 <section className="hunt-card"><div className="hunt-controls"><input value={name} onChange={e=>setName(e.target.value.slice(0,18))} placeholder="Hunter nickname" maxLength={18} disabled={playing}/><button onClick={start} disabled={playing||!name.trim()}>START HUNT</button></div>
 <div className="hunt-stats"><span>SCORE<b>{score}</b></span><span>TIME<b>{seconds}s</b></span><span>RANK<b>{rank.title.replace(" HUNTER","")}</b></span></div>
 <div className={"hunt-arena "+(playing?"active":"")}><p>{playing?"CLICK THE ORB!":seconds===0?"ROUND COMPLETE":"READY WHEN YOU ARE"}</p>{playing&&<button className="hunt-orb" style={{left:orb.x+"%",top:orb.y+"%"}} aria-label="Catch shadow orb" onClick={()=>{setScore(v=>v+1);setOrb({x:8+Math.random()*84,y:12+Math.random()*76});}}>✦</button>}</div>
 {seconds===0&&<p className="settings-tip">Hunt complete: +{score*10+25} XP earned. Your progress has been saved on this device.</p>}</section>
 <section className="hunt-card"><div className="section-heading"><h2>{rank.title}</h2><span>LEVEL {level} · {progress.xp} TOTAL XP</span></div><div className="progress-track"><i style={{width:within+"%"}}/></div><p>{within} / 100 XP · {100-within} XP to the next level</p><div className="hunt-stats"><span>HUNTS<b>{progress.hunts}</b></span><span>ORBS CAUGHT<b>{progress.totalOrbs}</b></span><span>BEST SCORE<b>{progress.bestScore}</b></span></div><p className="achievement-mark">HUNTER BADGES</p><div className="vault-grid">{badges.map(b=><div className={"vault-item "+(progress.unlocked.includes(b.id)?"unlocked":"")} key={b.id}><b>{progress.unlocked.includes(b.id)?"★":"🔒"}</b><span>{b.label}</span></div>)}</div><p className="settings-tip">Rank path: E → D → C → B → A → S → Shadow Commander → Shadow Monarch.</p></section>
 <section className="hunt-card"><h2>LOCAL LEADERBOARD — TOP 10</h2>{board.length?board.map((r,i)=><div className="leader-row" key={i}><span>#{i+1} {r.name}</span><b>{r.score}</b></div>):<p>No scores yet. Be the first Shadow Hunter.</p>}<small>Scores and progression are saved on this device only. Use a nickname, not private information.</small></section></div>;
}

export default function App() {
 const [active,setActive]=useState<Page>(readPage);
 const [world,setWorld]=useState(()=>localStorage.getItem("identityHubTheme")||"shadow");
 const [settings,setSettings]=useState(readSettings);
 const [music,setMusic]=useState(()=>localStorage.getItem("dragonslayerMusic")==="on");
 const [sfx,setSfx]=useState(()=>localStorage.getItem("identityHubSfx")!=="off");
 const [portalOpen,setPortalOpen]=useState(false);
 const [shareOpen,setShareOpen]=useState(false);
 const [secretMessage,setSecretMessage]=useState("");
 const [particleCanvas,setParticleCanvas]=useState<HTMLCanvasElement|null>(null);
 const [awakeningOpen,setAwakeningOpen]=useState(()=>sessionStorage.getItem("dragonslayerAwakened")!=="yes");
 const [sidebarCollapsed,setSidebarCollapsed]=useState(()=>localStorage.getItem("dragonslayerSidebarCollapsed")==="on");
 const [time,setTime]=useState(new Date());
 const visualizerRef=useRef<HTMLCanvasElement|null>(null);
 const cursorRef=useRef<HTMLDivElement|null>(null);
 const logoClicks=useRef(0); const footerClicks=useRef(0);
 useEffect(()=>{const sync=()=>setActive(readPage());addEventListener("hashchange",sync);return()=>removeEventListener("hashchange",sync);},[]);
 useEffect(()=>{const t=setInterval(()=>setTime(new Date()),1000);return()=>clearInterval(t);},[]);
 useEffect(()=>{const canvas=particleCanvas;if(!canvas||!settings.embers||settings.reducedMotion||settings.quality==="low")return;const ctx=canvas.getContext("2d");if(!ctx)return;let w=0,h=0,raf=0;const dpr=Math.min(window.devicePixelRatio||1,1.5);const colors:Record<string,string>= {shadow:"#ef5c80",naruto:"#ff9b43",tensura:"#58e5d0",bleach:"#65c8ff",minecraft:"#83d66d","hunter-x-hunter":"#72df9b"};const color=colors[world]||"#ef5c80";let particles:{x:number;y:number;r:number;v:number;a:number}[]=[];const resize=()=>{w=canvas.clientWidth;h=canvas.clientHeight;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);const count=Math.min(42,Math.max(18,Math.round(w*h/26000)));particles=Array.from({length:count},()=>({x:Math.random()*w,y:Math.random()*h,r:.7+Math.random()*1.7,v:.12+Math.random()*.34,a:.18+Math.random()*.45}));};resize();const observer=new ResizeObserver(resize);observer.observe(canvas);let last=0;const draw=(t:number)=>{if(document.hidden){raf=requestAnimationFrame(draw);return;}if(t-last<40){raf=requestAnimationFrame(draw);return;}last=t;ctx.clearRect(0,0,w,h);for(const p of particles){p.y-=p.v;p.x+=Math.sin(t*.00035+p.y*.012)*.13;if(p.y< -5){p.y=h+5;p.x=Math.random()*w;}ctx.globalAlpha=p.a;ctx.fillStyle=color;ctx.shadowColor=color;ctx.shadowBlur=8;ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();}ctx.globalAlpha=1;ctx.shadowBlur=0;raf=requestAnimationFrame(draw);};raf=requestAnimationFrame(draw);return()=>{cancelAnimationFrame(raf);observer.disconnect();};},[particleCanvas,settings.embers,settings.reducedMotion,settings.quality,world]);
 useEffect(()=>{if(!secretMessage)return;const id=window.setTimeout(()=>setSecretMessage(""),3000);return()=>clearTimeout(id);},[secretMessage]);
 useEffect(()=>{const onFooter=()=>{footerClicks.current++;if(footerClicks.current>=5){footerClicks.current=0;setSecretMessage("HIDDEN MESSAGE // YOU WERE NEVER JUST A VISITOR.");}};window.addEventListener("dragon-footer-click",onFooter);return()=>window.removeEventListener("dragon-footer-click",onFooter);},[]);
 useEffect(()=>{const key=(e:KeyboardEvent)=>{const target=e.target as HTMLElement|null;if(e.ctrlKey||e.altKey||e.metaKey||target?.isContentEditable||!!target&&/INPUT|TEXTAREA|SELECT/.test(target.tagName)||e.key.length!==1)return;const buffer=(window as any).__dragonSecretBuffer||"";const next=(buffer+e.key.toUpperCase()).slice(-5);(window as any).__dragonSecretBuffer=next;if(next==="ARISE"){(window as any).__dragonSecretBuffer="";setSecretMessage("SYSTEM COMMAND ACCEPTED // ARISE, SHADOW MONARCH.");}};window.addEventListener("keydown",key);return()=>window.removeEventListener("keydown",key);},[]);
 useEffect(()=>{const fine=window.matchMedia("(hover: hover) and (pointer: fine)").matches;const node=cursorRef.current;if(!fine||!settings.cursorGlow||!node){document.body.classList.remove("cursor-glow");return;}document.body.classList.add("cursor-glow");const move=(e:MouseEvent)=>{node.style.transform=`translate3d(${e.clientX}px,${e.clientY}px,0) translate(-50%,-50%)`;node.style.opacity="1";};const leave=()=>{node.style.opacity="0";};window.addEventListener("mousemove",move,{passive:true});window.addEventListener("mouseleave",leave);return()=>{window.removeEventListener("mousemove",move);window.removeEventListener("mouseleave",leave);document.body.classList.remove("cursor-glow");};},[settings.cursorGlow]);
 useEffect(()=>{localStorage.setItem("dragonslayerTheme",world);localStorage.setItem("identityHubTheme",world);},[world]);
 useEffect(()=>{localStorage.setItem("identityHubSfx",sfx?"on":"off");},[sfx]);
 useEffect(()=>{if(!sfx)return;const play=(event:Event)=>{if(!(event.target instanceof Element)||!event.target.closest("button"))return;const Ctx=window.AudioContext||(window as any).webkitAudioContext;if(!Ctx)return;const ctx=new Ctx();const o=ctx.createOscillator(),g=ctx.createGain();o.type="sine";o.frequency.setValueAtTime(520,ctx.currentTime);o.frequency.exponentialRampToValueAtTime(760,ctx.currentTime+.055);g.gain.setValueAtTime(.025,ctx.currentTime);g.gain.exponentialRampToValueAtTime(.001,ctx.currentTime+.06);o.connect(g);g.connect(ctx.destination);o.start();o.stop(ctx.currentTime+.06);o.onended=()=>void ctx.close();};document.addEventListener("click",play,true);return()=>document.removeEventListener("click",play,true);},[sfx]);
 useEffect(()=>{localStorage.setItem("dragonslayerSidebarCollapsed",sidebarCollapsed?"on":"off");},[sidebarCollapsed]);
 useEffect(()=>{localStorage.setItem("dragonslayerMusic",music?"on":"off");},[music]);
 useEffect(()=>{
   const canvas=visualizerRef.current;
   if(!music){if(canvas){const g=canvas.getContext("2d");g?.clearRect(0,0,canvas.width,canvas.height);}return;}
   const Ctx=window.AudioContext||(window as any).webkitAudioContext;if(!Ctx)return;
   const ctx=new Ctx();const master=ctx.createGain();master.gain.value=.035;
   const analyser=ctx.createAnalyser();analyser.fftSize=128;analyser.smoothingTimeConstant=.82;
   master.connect(analyser);analyser.connect(ctx.destination);void ctx.resume();
   const notes=[110,164.81,220,261.63];const nodes=notes.map((f,i)=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type="sine";o.frequency.value=f;o.detune.value=(i-1.5)*4;g.gain.value=.18/(i+1);o.connect(g);g.connect(master);o.start();return o;});
   const data=new Uint8Array(analyser.frequencyBinCount);let frame=0;
   const draw=()=>{if(!canvas)return;const g=canvas.getContext("2d");if(!g)return;const w=canvas.clientWidth||180,h=canvas.clientHeight||42,dpr=Math.min(window.devicePixelRatio||1,2);if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);}g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h);analyser.getByteFrequencyData(data);const bars=24,gap=3,bw=(w-gap*(bars-1))/bars;for(let i=0;i<bars;i++){const value=data[Math.min(data.length-1,Math.floor(i*data.length/bars))]/255;const bh=Math.max(2,value*(h-5));g.fillStyle="rgba(239,92,128,"+(.45+value*.55)+")";g.fillRect(i*(bw+gap),h-bh,bw,bh);}frame=requestAnimationFrame(draw);};
   frame=requestAnimationFrame(draw);
   return()=>{cancelAnimationFrame(frame);nodes.forEach(n=>n.stop());void ctx.close();};
 },[music]);
 const go=(p:Page)=>{location.hash=p;setActive(p);setPortalOpen(false);};
 const chooseWorld=(id:string)=>{setWorld(id);try{const v=JSON.parse(localStorage.getItem("dragonslayerVisited")||"[]");localStorage.setItem("dragonslayerVisited",JSON.stringify([...new Set([...v,id])]));}catch{}go(id==="minecraft"?"minecraft":"home");};
 const currentWorld=useMemo(()=>worlds.find(w=>w[0]===world)?.[1]??"SHADOW MONARCH",[world]);
 useEffect(()=>{const onKey=(e:KeyboardEvent)=>{if(e.key==="Escape")setPortalOpen(false);};addEventListener("keydown",onKey);return()=>removeEventListener("keydown",onKey);},[]);
 return <main data-theme={world} data-quality={settings.quality} className={"app-shell "+(sidebarCollapsed?"sidebar-is-collapsed ":"")+(settings.embers?"embers-enabled ":"")+(settings.mist?"mist-enabled ":"")+(settings.scanlines?"scanlines-enabled ":"")+(settings.reducedMotion?"reduce-effects":"")}><canvas ref={setParticleCanvas} className="ember-canvas" aria-hidden="true"/><div ref={cursorRef} className="cursor-glow-dot" aria-hidden="true"/>{awakeningOpen&&<div className="awakening-react" role="dialog" aria-modal="true" aria-label="Welcome to Dragonslayer"><div className="awakening-react-inner"><span className="eyebrow">{portalCopy[world]?.kicker||"WORLD // AWAKENING"}</span><h2>{portalCopy[world]?.title||worlds.find(w=>w[0]===world)?.[1]||"SHADOW MONARCH"}</h2><p>{portalCopy[world]?.description||worlds.find(w=>w[0]===world)?.[2]||"The portal is open. Your identities await beyond the shadows."}</p><button onClick={()=>{sessionStorage.setItem("dragonslayerAwakened","yes");setAwakeningOpen(false);}}>ENTER THE HUB ↗</button></div></div>}<header className="app-header"><button className="brand logo-portal" title="The system may be hiding something..." onClick={()=>{logoClicks.current++;if(logoClicks.current>=7){logoClicks.current=0;setSecretMessage("SECRET UNLOCKED // THE SHADOW SOVEREIGN SEES YOU.");}setPortalOpen(true);}}>DRAGON<span>SLAYER</span><small> // THE 1ST</small></button><nav className="app-nav">{pages.map(p=><button key={p.id} className={active===p.id?"nav-button active":"nav-button"} onClick={()=>go(p.id)}>{p.label}</button>)}</nav></header><div className="app-workspace"><aside className="react-sidebar"><button className="sidebar-collapse" onClick={()=>setSidebarCollapsed(!sidebarCollapsed)} aria-label="Toggle sidebar">{sidebarCollapsed?"»":"«"}</button><b>DRAGON SLAYER // HUB</b><small>AUDIO</small><button onClick={()=>setMusic(!music)}>♫ MUSIC: {music?"ON":"OFF"}</button><button onClick={()=>setSfx(!sfx)}>◖ SFX: {sfx?"ON":"OFF"}</button><canvas ref={visualizerRef} className="sidebar-visualizer" aria-label="Live audio visualizer"/><small>VISUALIZER · LIVE AUDIO</small><button onClick={()=>{const next={...settings,embers:!settings.embers};setSettings(next);localStorage.setItem("shadowHubSettingsV1",JSON.stringify(next));}}>✧ SHADOWS: {settings.embers?"ON":"OFF"}</button><button onClick={()=>setShareOpen(true)}>↗ SHARE WEBSITE</button><small>QUICK LINKS</small>{pages.filter(p=>p.id!=="home").map(p=><button key={p.id} onClick={()=>go(p.id)}>{p.label} ↗</button>)}<small>ACTIVE WORLD</small><span>{currentWorld}</span><div className="sidebar-clock">{time.toLocaleTimeString()}</div></aside><section className="page-frame">{active==="home"?<HomePage go={go} world={world} setWorld={setWorld} openPortal={()=>setPortalOpen(true)}/>:active==="worlds"?<WorldsPage select={chooseWorld}/>:active==="shadow"?<ShadowHuntPage/>:active==="minecraft"?<MinecraftPage/>:active==="settings"?<SettingsPage settings={settings} setSettings={setSettings} music={music} setMusic={setMusic} sfx={sfx} setSfx={setSfx}/>:<GuidePage go={go}/>}</section></div>{portalOpen&&<div className="character-portal-react" role="dialog" aria-modal="true" aria-label="Character portal" onClick={e=>{if(e.target===e.currentTarget)setPortalOpen(false);}}><div className="portal-react-card"><button className="portal-react-close" onClick={()=>setPortalOpen(false)}>✕ CLOSE PORTAL</button><span className="eyebrow">{portalCopy[world]?.kicker||"SYSTEM // SHADOW AWAKENING"}</span><h2>{portalCopy[world]?.title||"SHADOW MONARCH"}</h2><p>{portalCopy[world]?.description||"The shadows answer. Your world begins now."}</p><button onClick={()=>setPortalOpen(false)}>RETURN TO THE HUB</button></div></div>}{shareOpen&&<div className="character-portal-react" role="dialog" aria-modal="true" aria-label="Share website" onClick={e=>{if(e.target===e.currentTarget)setShareOpen(false);}}><div className="portal-react-card share-react-card"><button className="portal-react-close" onClick={()=>setShareOpen(false)}>✕ CLOSE</button><span className="eyebrow">PASS THE PORTAL ON</span><h2>SHARE THE HUB</h2><p>Share this React preview with someone. The original live website stays untouched until the migration is approved.</p><div className="share-react-url">{window.location.origin}</div><img className="share-qr" src={"https://api.qrserver.com/v1/create-qr-code/?size=360x360&margin=12&data="+encodeURIComponent(window.location.origin)} alt="QR code for this website"/><div className="hero-actions"><button onClick={()=>{void navigator.clipboard.writeText(window.location.origin).then(()=>setShareOpen(false)).catch(()=>setSecretMessage("COPY FAILED // ALLOW CLIPBOARD ACCESS."));}}>COPY WEBSITE LINK</button><a className="qr-download" href={"https://api.qrserver.com/v1/create-qr-code/?size=800x800&margin=16&data="+encodeURIComponent(window.location.origin)} download="dragonslayer-website-qr.png" target="_blank" rel="noreferrer">DOWNLOAD QR ↗</a></div></div></div>}{secretMessage&&<div className="easter-toast" role="status" aria-live="polite">{secretMessage}</div>}</main>;
}
