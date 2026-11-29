import { useEffect, useState } from "react";
import MinecraftPage from "./MinecraftPage";

const pages = [
  { id: "home", label: "Main Hub", file: "index.html" },
  { id: "worlds", label: "Worlds", file: "anime-worlds.html" },
  { id: "shadow", label: "Shadow Hunt", file: "shadow-hunt.html" },
  { id: "minecraft", label: "Minecraft", file: "minecraft.html" },
  { id: "settings", label: "Settings", file: "settings.html" },
  { id: "guide", label: "How To Use", file: "how-to.html" }
] as const;

type PageId = (typeof pages)[number]["id"];

function pageFromHash(): PageId {
  const id = window.location.hash.replace(/^#/, "") as PageId;
  return pages.some((page) => page.id === id) ? id : "home";
}

export default function App() {
  const [active, setActive] = useState<PageId>(pageFromHash);

  useEffect(() => {
    const sync = () => setActive(pageFromHash());
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);

  const page = pages.find((item) => item.id === active) ?? pages[0];

  function navigate(id: PageId) {
    if (id === active) return;
    window.location.hash = id;
    setActive(id);
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <a className="brand" href="#home" onClick={() => setActive("home")} aria-label="Dragonslayer main hub">
          DRAGON<span>SLAYER</span><small> // THE 1ST</small>
        </a>
        <nav className="app-nav" aria-label="Main pages">
          {pages.map((item) => (
            <button
              key={item.id}
              className={active === item.id ? "nav-button active" : "nav-button"}
              onClick={() => navigate(item.id)}
              type="button"
              aria-current={active === item.id ? "page" : undefined}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>
      <section className={page.id === "minecraft" ? "page-frame native-page-frame" : "page-frame"} aria-label={page.label}>
        {page.id === "minecraft" ? (
          <MinecraftPage />
        ) : (
          <iframe
            key={page.id}
            title={page.label}
            src={`/legacy/${page.file}`}
            loading="eager"
            allow="autoplay; fullscreen"
            referrerPolicy="strict-origin-when-cross-origin"
          />
        )}
      </section>
    </main>
  );
}
