import { useEffect, useState } from "react";

const activities = [
  ["▦", "Survival", "Start with nothing, gather resources, craft your gear, build a base and work your way towards the End."],
  ["⌂", "Building", "Make starter houses, mega bases, villages, farms and detailed interiors using blocks available in the base game."],
  ["◇", "Exploration", "Find villages, shipwrecks, trial chambers, ancient cities, strongholds and new biomes."],
  ["⌁", "Redstone", "Experiment with farms, doors, storage systems, item sorters and other contraptions using vanilla mechanics."]
];
const steps = [
  ["01 — START", "Collect wood, make tools and find food."],
  ["02 — SETTLE", "Build shelter, mine ores and gear up."],
  ["03 — PREPARE", "Explore, trade, enchant and find a stronghold."],
  ["04 — CONQUER", "Reach the End, defeat the dragon and keep exploring."]
];

export default function MinecraftPage() {
  const [time, setTime] = useState(() => new Date());
  useEffect(() => {
    const timer = window.setInterval(() => setTime(new Date()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <div className="minecraft-page">
      <div className="minecraft-wrap">
        <nav className="minecraft-nav">
          <a className="minecraft-brand" href="#" onClick={e => e.preventDefault()}>DRAGON<span>SLAYER</span> // HUB</a>
          <div className="minecraft-links">
            <a href="/legacy/index.html">MAIN HUB ↗</a>
            <a href="/legacy/anime-worlds.html">WORLDS ↗</a>
            <a href="/legacy/how-to.html">HOW TO USE ↗</a>
          </div>
        </nav>
        <header className="minecraft-hero">
          <div className="minecraft-kicker">THE BLOCKY SIDE OF THE HUB</div>
          <h1>MINECRAFT</h1>
          <p>Survive. Explore. Build something ridiculous. This page is dedicated to the original Minecraft experience — no mods, no modpacks, just vanilla Minecraft.</p>
          <div className="minecraft-tag">VANILLA ONLY · SURVIVAL FIRST</div>
        </header>
        <main>
          <h2 className="minecraft-section-title">THE VANILLA EXPERIENCE</h2>
          <section className="minecraft-grid" aria-label="Minecraft activities">
            {activities.map(([symbol, title, description]) => (
              <article className="minecraft-card" key={title}>
                <div className="minecraft-symbol">{symbol}</div><h3>{title}</h3><p>{description}</p>
              </article>
            ))}
          </section>
          <h2 className="minecraft-section-title">A CLASSIC SURVIVAL ROADMAP</h2>
          <section className="minecraft-steps" aria-label="Survival progression">
            {steps.map(([label, description]) => <div className="minecraft-step" key={label}><b>{label}</b><span>{description}</span></div>)}
          </section>
          <div className="minecraft-note"><strong>Vanilla rule:</strong> Everything featured here should be achievable in unmodded Minecraft. Resource packs and shaders are optional visual changes; gameplay mods and modpack-only features are outside this page.</div>
          <h2 className="minecraft-section-title">WHAT BELONGS HERE?</h2>
          <section className="minecraft-grid">
            <article className="minecraft-card"><h3>Worlds &amp; Seeds</h3><p>Interesting survival worlds, seed notes, base locations and exploration discoveries.</p></article>
            <article className="minecraft-card"><h3>Builds &amp; Farms</h3><p>Vanilla-friendly build ideas, useful farms and practical redstone projects.</p></article>
          </section>
        </main>
        <footer className="minecraft-footer">MADE BY AAYUSH<br/><strong>OWNER: AAYUSH — DRAGONSLAYER THE 1ST</strong><br/>COLLABORATORS: CHATGPT · JINWOO</footer>
      </div>
      <div className="react-live-tools" aria-label="Live clock"><span className="react-bars" aria-hidden="true">{Array.from({length:18},(_,i)=><i key={i} style={{height:`${5+(i*7%17)}px`}} />)}</span><span>{time.toLocaleTimeString(undefined,{hour:"2-digit",minute:"2-digit",second:"2-digit"})}</span></div>
    </div>
  );
}