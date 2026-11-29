import { useState } from "react";

const pages = [
  { id: "home", label: "Main Hub", file: "index.html" },
  { id: "settings", label: "Settings", file: "settings.html" },
  { id: "worlds", label: "Worlds", file: "anime-worlds.html" },
  { id: "shadow", label: "Shadow Hunt", file: "shadow-hunt.html" },
  { id: "guide", label: "How To Use", file: "how-to.html" },
  { id: "minecraft", label: "Minecraft", file: "minecraft.html" }
];

export default function App() {
  const [active, setActive] = useState("home");
  const page = pages.find(item => item.id === active) ?? pages[0];

  return (
    <main className="app-shell">
      <header className="app-header">
        <a className="brand" href="#" onClick={() => setActive("home")}>
          DRAGON<span>SLAYER</span><small> // REACT EDITION</small>
        </a>
        <nav aria-label="Main pages">
          {pages.map(item => (
            <button
              key={item.id}
              className={active === item.id ? "nav-button active" : "nav-button"}
              onClick={() => setActive(item.id)}
              type="button"
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>
      <section className="page-frame" aria-label={page.label}>
        <iframe
          key={page.id}
          title={page.label}
          src={`/legacy/${page.file}`}
          loading="eager"
        />
      </section>
    </main>
  );
}