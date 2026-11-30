from __future__ import annotations

import os
import random
import re
from datetime import datetime
from functools import lru_cache
from typing import Any

import psycopg
from fastapi import HTTPException, Query
from nicegui import app, ui

# Serve the original, fully interactive site bundle unchanged during the fidelity migration.

# Serve only the artwork assets; all page layouts and interactions are native NiceGUI.
app.add_static_files("/art", "frontend/public/art")

# DragonslayerThe1st — Python-first NiceGUI rebuild.
# UI, navigation, interactions and game rules are defined in Python.
# NiceGUI renders them in the browser; CSS supplies the visual effects.

WORLD_DATA = [
    ("shadow", "THE SHADOW MONARCH", "Command the darkness. A black-and-crimson realm shaped by shadow soldiers, monarch authority, and an awakening beyond limits.", "#ef1738", "♛"),
    ("naruto", "NARUTO — SHINOBI LEGACY", "Feel the Will of Fire. A world of shinobi bonds, hidden villages, sealing arts, and the blazing resolve of the Nine-Tails.", "#ff7817", "◎"),
    ("black-clover", "BLACK CLOVER — WIZARD KING", "Break past your limits. Enter a realm of grimoires, rival squads, anti-magic, and the relentless climb toward the Wizard King.", "#f01836", "♣"),
    ("bleach", "BLEACH — SOUL REAPER", "Unleash spiritual pressure. A realm of Zanpakutō, Soul Reapers, hollow masks, and battles that reach beyond life and death.", "#65c8ff", "⚔"),
    ("tensura", "TENSURA — RIMURU TEMPEST", "Build a nation from the impossible. Azure magic, monster allies, evolving skills, and the calm authority of Rimuru Tempest.", "#58e5d0", "◆"),
    ("jailer-2", "JAILER 2 — TIGER'S RETURN", "Step into a larger-than-life underworld. A dark gold-and-crimson tribute to Tiger Muthuvel Pandian and the Jailer legacy.", "#d6a84f", "虎"),
    ("avengers", "MARVEL — AVENGERS", "Assemble Earth's Mightiest Heroes. A cinematic world of heroic alliances, cosmic threats, and the power to stand together.", "#65a9ff", "A"),
    ("spider-verse", "SPIDER-MAN — ACROSS THE SPIDER-VERSE", "Leap between dimensions. Neon colours, glitch energy, web-slinging heroes, and the infinite possibilities of the Spider-Verse.", "#e84dcb", "蜘蛛"),
    ("spider-brand-new-day", "SPIDER-MAN — BRAND NEW DAY", "A new chapter begins in New York. Classic red-and-blue hero energy, street-level adventures, and a fresh start for Spider-Man.", "#e52c43", "🕸"),
    ("itachi", "ITACHI UCHIHA — THE SHARINGAN", "Enter the world of the Uchiha prodigy. Crimson Sharingan light, silent crows, masterful genjutsu, and the shadowed path of the Akatsuki.", "#d51f3b", "写"),
    ("boruto-roast", "BORUTO — THE “TOTALLY NOT NARUTO” ERA", "Where the old legends get handed off, the power-ups arrive at suspicious speed, and apparently every parent passes down prodigy-level talent. Average was removed from the bloodline.", "#b7a1ff", "?"),
    ("life-cycle", "BORN TO STUDY. WORK. REPEAT. DIE.", "Humanity's most questionable life tutorial: arrive as a baby, get sent to school, spend years studying for a job, work until retirement, then roll credits. Who designed this system?", "#b8a5c9", "⌛"),
    ("hunter-x-hunter", "HUNTER × HUNTER", "Enter a world of Nen, dangerous exams, impossible journeys, and unforgettable rivalries. Follow Gon, Killua, Kurapika and Leorio beyond an ordinary adventure.", "#72df9b", "✦"),
    ("thalapathy-vijay", "VIJAY — THE THALAPATHY WORLD", "A tribute to Vijay's cinematic universe: mass moments, memorable roles, sharp style, punchy action, and unmistakable big-screen energy.", "#e7c46a", "★"),
    ("kgf-rocky", "KGF — ROCKY BHAI", "From the streets to the gold fields, enter Rocky's world of ambition, power, loyalty, and a kingdom built with an unbreakable will.", "#d9a45b", "₭"),
    ("pushpa", "PUSHPA — THE RULE", "Enter Pushpa Raj's rugged world of grit, swagger, forest trails, and a rise that refuses to bow. Thaggede Le.", "#d9783c", "✦"),
    ("kantara", "KANTARA — THE DIVINE MYSTERY", "A world rooted in the land, its people, ancient traditions, and the mysterious force that watches over the forest. A tribute to Kantara's atmosphere and folklore.", "#d9a84f", "◉"),
    ("berserk-guts", "BERSERK — GUTS, THE ONE WHO SUFFERED THE MOST", "Enter the dark fantasy world of Berserk. Guts endured relentless hardship, betrayal, and loss—and kept fighting to survive. A tribute to the Black Swordsman.", "#a92d3d", "⚔"),
    ("minecraft", "MINECRAFT — VANILLA SURVIVAL", "Start with nothing and shape your own world. Gather resources, build a home, explore biomes, master redstone, visit the Nether, and take on the Ender Dragon — all in pure vanilla Minecraft.", "#73d477", "▦"),
]
WORLD_BY_ID = {w[0]: w for w in WORLD_DATA}
DEFAULT_THEME = "shadow"

CSS = r"""
<style>
:root{--accent:#ef3753;--accent-soft:#ef375322;--bg:#08090d;--panel:#11131a;--panel2:#171923;--line:#ffffff19;--muted:#9ca3b4;--text:#f5f5f7}
*{box-sizing:border-box}
body{background:radial-gradient(ellipse at 50% -20%,color-mix(in srgb,var(--accent) 18%,transparent),transparent 52%),var(--bg)!important;color:var(--text)!important;font-family:Inter,ui-sans-serif,system-ui,sans-serif}
.q-page{background:transparent!important}
a{color:inherit;text-decoration:none}
/* Override Quasar's default blue primary buttons with the active world accent. */
.q-btn.bg-primary,.q-btn[style*="background-color: var(--q-primary)"]{background:var(--accent)!important;color:#090a0e!important}
.q-btn.text-primary{color:var(--accent)!important}
.q-btn.bg-primary .q-btn__content{color:#090a0e!important}
.q-btn:before{box-shadow:none}
.ds-shell{width:min(1180px,calc(100% - 34px));margin:0 auto}
.ds-nav{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:18px 0;border-bottom:1px solid var(--line);flex-wrap:wrap}
.ds-brand{font-size:15px;font-weight:950;letter-spacing:.14em;color:#fff}
.ds-brand span{color:var(--accent)}
.ds-navlinks{display:flex;gap:8px;flex-wrap:wrap}
.ds-navlinks a,.ds-navlinks button{border:1px solid var(--line);background:#ffffff08;border-radius:999px;padding:9px 13px;color:#c8cbd4;font-size:11px;font-weight:800;letter-spacing:.08em}
.ds-navlinks a:hover,.ds-navlinks button:hover{border-color:var(--accent);color:white}
.ds-hero{text-align:center;padding:70px 10px 52px;position:relative}
.ds-kicker{color:var(--accent);font-size:10px;letter-spacing:.25em;font-weight:900;text-transform:uppercase}
.ds-hero h1{font-size:clamp(42px,8vw,86px);line-height:.98;letter-spacing:-.055em;font-weight:1000;margin:15px 0;text-shadow:0 0 45px var(--accent-soft)}
.ds-hero p{max-width:660px;margin:12px auto;color:#b6bac7;font-size:15px;line-height:1.8}
.ds-quote{color:var(--accent)!important;font-size:12px!important;font-weight:850;letter-spacing:.08em;text-transform:uppercase}
.ds-status{display:inline-flex;gap:9px;align-items:center;border:1px solid var(--line);border-radius:999px;padding:8px 13px;color:#bfc3cf;font-size:10px;letter-spacing:.12em}
.ds-dot{width:7px;height:7px;background:#67df9a;border-radius:50%;box-shadow:0 0 14px #67df9a}
.ds-section{margin:28px 0 44px}
.ds-section-head{display:flex;align-items:end;justify-content:space-between;gap:12px;margin-bottom:16px;flex-wrap:wrap}
.ds-section-head h2{font-size:18px;font-weight:950;letter-spacing:.08em;color:var(--accent);margin:0}
.ds-section-head span{font-size:10px;color:var(--muted);letter-spacing:.13em}
.ds-card{background:linear-gradient(145deg,#171923,#0e1016)!important;border:1px solid var(--line)!important;border-radius:18px!important;box-shadow:inset 0 0 24px var(--accent-soft)!important;color:var(--text)!important}
.ds-card h3{font-size:15px;font-weight:900;letter-spacing:.05em;margin:0 0 9px;color:#fff}
.ds-card p{color:#aeb3c2;line-height:1.7;font-size:13px}
.ds-eyebrow{color:var(--accent);font-size:10px;font-weight:900;letter-spacing:.17em}
.ds-btn{background:var(--accent)!important;color:#0a090c!important;font-weight:950!important;letter-spacing:.08em;border-radius:999px!important;padding:9px 18px!important}
.ds-btn-outline{border:1px solid color-mix(in srgb,var(--accent) 65%,transparent)!important;color:#fff!important;background:#ffffff08!important;border-radius:999px!important;font-weight:850!important}
.ds-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.ds-world-card{min-height:210px;display:flex;flex-direction:column;gap:9px}
.ds-world-card .symbol{font-size:26px;color:var(--accent);font-weight:950}
.ds-world-card .desc{flex:1;color:#aeb3c2;font-size:12px;line-height:1.65}
.ds-feature-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.ds-tag{display:inline-flex;border:1px solid color-mix(in srgb,var(--accent) 45%,transparent);background:var(--accent-soft);border-radius:999px;padding:6px 10px;color:#e5e5ea;font-size:10px;font-weight:800;letter-spacing:.1em}
.ds-note{border-left:3px solid var(--accent);background:#ffffff08;padding:16px 18px;border-radius:0 12px 12px 0;color:#bdc1ce;font-size:13px;line-height:1.7}
.ds-footer{border-top:1px solid var(--line);margin-top:55px;padding:26px 0 40px;text-align:center;color:#7e8494;font-size:10px;line-height:2;letter-spacing:.1em}
.ds-footer strong{color:#c7cbd4}
.ds-clockbar{position:fixed;right:16px;bottom:14px;z-index:10;display:flex;align-items:center;gap:12px;background:#0d0f16ed;border:1px solid color-mix(in srgb,var(--accent) 55%,transparent);border-radius:14px;padding:8px 12px;backdrop-filter:blur(12px);box-shadow:0 8px 28px #0008}
.ds-clock{font-variant-numeric:tabular-nums;font-size:12px;font-weight:900;letter-spacing:.12em}
.ds-visualizer{display:flex;align-items:center;gap:3px;height:22px}
.ds-visualizer i{display:block;width:3px;height:8px;border-radius:5px;background:var(--accent);animation:ds-wave .8s ease-in-out infinite alternate}
.ds-visualizer i:nth-child(2n){animation-delay:.2s}.ds-visualizer i:nth-child(3n){animation-delay:.4s}
@keyframes ds-wave{to{height:20px;opacity:.5}}
.ds-arena{height:260px;position:relative;overflow:hidden;border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);border-radius:18px;background:radial-gradient(ellipse at center,var(--accent-soft),#08090d 70%)}
.ds-orb{position:absolute!important;min-width:54px!important;width:54px;height:54px;border-radius:50%!important;background:var(--accent)!important;color:#08090d!important;font-size:24px!important;box-shadow:0 0 26px var(--accent)!important}
.ds-rank-row{display:grid;grid-template-columns:42px 1fr auto;gap:10px;align-items:center;padding:12px 4px;border-bottom:1px solid var(--line);font-size:13px}
.ds-rank-row:last-child{border-bottom:0}.ds-rank-num{color:var(--accent);font-weight:950}.ds-rank-score{font-weight:950;color:#fff;font-variant-numeric:tabular-nums}
.ds-switch-row{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:13px 0;border-bottom:1px solid var(--line)}
:focus-visible{outline:2px solid var(--accent)!important;outline-offset:3px}::selection{background:var(--accent);color:#08090d}.ds-navlinks a{transition:background .18s ease,border-color .18s ease,color .18s ease}.ds-navlinks a.active{background:var(--accent-soft);border-color:color-mix(in srgb,var(--accent) 65%,transparent);color:#fff}.ds-card{transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}.ds-card:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--accent) 55%,transparent)!important}.ds-btn,.ds-btn-outline{transition:transform .16s ease,filter .16s ease,background .16s ease}.ds-btn:hover,.ds-btn-outline:hover{transform:translateY(-1px);filter:brightness(1.08)}@media(max-width:640px){.ds-shell{width:calc(100% - 22px)}.q-grid{grid-template-columns:1fr!important}.ds-hero{padding:48px 5px 36px}.ds-nav{align-items:flex-start}.ds-clockbar{right:8px;bottom:8px}.ds-hero p{font-size:13px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important}}
</style>
"""

def db_url() -> str | None:
    value = os.getenv("DATABASE_URL", "").strip()
    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://"):]
    return value or None

def db_connect():
    url = db_url()
    if not url:
        raise RuntimeError("DATABASE_URL is not configured")
    return psycopg.connect(url, connect_timeout=8, sslmode="require")

@lru_cache(maxsize=1)
def ensure_table() -> None:
    with db_connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS global_leaderboard (
                id BIGSERIAL PRIMARY KEY,
                player_name VARCHAR(18) NOT NULL,
                game VARCHAR(32) NOT NULL,
                score INTEGER NOT NULL DEFAULT 0,
                xp INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS global_leaderboard_created_idx ON global_leaderboard(created_at DESC)")

def save_score(name: str, game: str, score: int, xp: int) -> None:
    ensure_table()
    with db_connect() as conn:
        conn.execute(
            "INSERT INTO global_leaderboard(player_name,game,score,xp) VALUES(%s,%s,%s,%s)",
            (name, game, score, xp),
        )

def read_scores(game: str | None = None) -> list[dict[str, Any]]:
    """Return lifetime per-player totals rather than a misleading recent-1000 snapshot."""
    ensure_table()
    with db_connect() as conn:
        if game:
            rows = conn.execute(
                """
                SELECT MIN(player_name), %s, SUM(xp), MAX(score), MAX(created_at)
                FROM global_leaderboard
                WHERE game = %s
                GROUP BY LOWER(player_name)
                ORDER BY MAX(score) DESC, SUM(xp) DESC
                LIMIT 100
                """
                , (game, game),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT MIN(player_name), 'all', SUM(xp), MAX(score), MAX(created_at)
                FROM global_leaderboard
                GROUP BY LOWER(player_name)
                ORDER BY SUM(xp) DESC, MAX(score) DESC
                LIMIT 100
                """
            ).fetchall()
    return [
        {
            "player_name": row[0],
            "game": row[1],
            "xp": int(row[2] or 0),
            "score": int(row[3] or 0),
            "created_at": row[4].isoformat() if row[4] else None,
        }
        for row in rows
    ]

def clean_name(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())[:18]

def shadow_rank(xp: int) -> str:
    rank = "E-RANK"
    for threshold, title in [(100,"D-RANK"),(300,"C-RANK"),(650,"B-RANK"),(1100,"A-RANK"),(1800,"S-RANK"),(2800,"SHADOW COMMANDER"),(4200,"SHADOW MONARCH")]:
        if xp >= threshold:
            rank = title
    return rank

def theme_id() -> str:
    value = app.storage.user.get("world_theme", DEFAULT_THEME)
    return value if value in WORLD_BY_ID else DEFAULT_THEME

def theme_color() -> str:
    return WORLD_BY_ID[theme_id()][3]

def adventure_progress() -> dict:
    today = datetime.now().date().isoformat()
    data = app.storage.user.get("adventure_progress", {})
    if not isinstance(data, dict):
        data = {}
    if data.get("date") != today:
        data["date"] = today
        data["daily"] = {"hunt": 0, "portal": 0, "visited_worlds": []}
    data.setdefault("visited", [])
    data.setdefault("daily", {"hunt": 0, "portal": 0, "visited_worlds": []})
    data["daily"].setdefault("visited_worlds", [])
    data.setdefault("achievements", [])
    return data

def save_adventure(data: dict) -> None:
    visited = list(dict.fromkeys(x for x in data.get("visited", []) if x in WORLD_BY_ID))
    data["visited"] = visited
    achievements = set(data.get("achievements", []))
    if len(visited) >= 1: achievements.add("first-step")
    if len(visited) >= 5: achievements.add("world-hopper")
    if int(data.get("daily", {}).get("portal", 0)) >= 1: achievements.add("portal-walker")
    if len(data.get("daily", {}).get("visited_worlds", [])) >= 3 and int(data.get("daily", {}).get("hunt", 0)) >= 1 and int(data.get("daily", {}).get("portal", 0)) >= 1:
        achievements.add("daily-clear")
    data["achievements"] = sorted(achievements)
    app.storage.user["adventure_progress"] = data

def record_adventure(kind: str, world: str | None = None) -> None:
    data = adventure_progress()
    if world in WORLD_BY_ID:
        if world not in data["visited"]:
            data["visited"].append(world)
        if world not in data["daily"]["visited_worlds"]:
            data["daily"]["visited_worlds"].append(world)
    if kind in {"hunt", "portal"}:
        data["daily"][kind] = 1
    save_adventure(data)

def set_theme(value: str) -> None:
    if value in WORLD_BY_ID:
        record_adventure("travel", value)
        app.storage.user["world_theme"] = value
        ui.notify(f"{WORLD_BY_ID[value][1]} selected", color="positive")
        ui.navigate.to("/")

def add_theme_css() -> None:
    color = theme_color()
    preset = app.storage.user.get("graphics_preset", "balanced")
    reduced = bool(app.storage.user.get("setting_reduced", False)) or preset == "low"
    mist = bool(app.storage.user.get("setting_mist", True)) and not reduced
    scanlines = bool(app.storage.user.get("setting_scanlines", True))
    embers = bool(app.storage.user.get("setting_embers", True)) and preset != "low"
    extras = []
    if mist:
        extras.append('body::before{content:"";position:fixed;inset:-20%;z-index:-1;pointer-events:none;background:radial-gradient(ellipse at 20% 25%,' + color + '22,transparent 40%),radial-gradient(ellipse at 80% 75%,' + color + '16,transparent 42%);animation:ds-mist 24s ease-in-out infinite alternate}')
        extras.append('@keyframes ds-mist{from{transform:translate3d(-2%,0,0) scale(1)}to{transform:translate3d(2%,1%,0) scale(1.05)}}')
    if scanlines:
        extras.append('body::after{content:"";position:fixed;inset:0;z-index:20;pointer-events:none;background:repeating-linear-gradient(to bottom,transparent 0 3px,#0000000a 4px);opacity:.28}')
    if embers:
        extras.append('.ds-hero:after{content:"";position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(' + color + '55 1px,transparent 1.5px);background-size:34px 34px;opacity:.13}')
    if reduced:
        extras.append('*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}')
    settings_css = '<style>:root{--accent:' + color + ';--accent-soft:' + color + '24}' + ''.join(extras) + '</style>'
    ui.add_head_html(CSS + settings_css + '<meta name="theme-color" content="' + color + '"><meta name="description" content="DragonslayerThe1st — Aayush’s personal hub for anime worlds, games, Minecraft and projects.">')

def footer() -> None:
    with ui.column().classes("ds-footer w-full"):
        ui.label("MADE BY AAYUSH")
        ui.label("OWNER: AAYUSH — DRAGONSLAYER THE 1ST").classes("font-bold")
        ui.label("COLLABORATORS: CHATGPT · JINWOO")
        ui.label("DRAGONSLAYER // HUB").classes("font-bold")

def nav(active: str = "") -> None:
    with ui.element("div").classes("ds-nav"):
        ui.link("DRAGONSLAYER THE 1ST", "/").classes("ds-brand").style("color:#fff")
        with ui.row().classes("ds-navlinks"):
            items = [("MAIN HUB", "/"), ("WORLDS", "/anime-worlds"), ("SHADOW HUNT", "/shadow-hunt"), ("MINECRAFT", "/minecraft"), ("SETTINGS", "/settings"), ("HOW TO USE", "/how-to")]
            for label, href in items:
                ui.link(label + (" ↗" if active != href else ""), href).classes("active" if active == href else "")

def shell(active: str = "") -> None:
    add_theme_css()
    with ui.column().classes("ds-shell"):
        nav(active)

def live_tools() -> None:
    clock = ui.label("--:--:--").classes("ds-clock")
    clock.props("id=ds-live-clock")
    with ui.element("div").classes("ds-clockbar"):
        with ui.element("div").classes("ds-visualizer"):
            for _ in range(9):
                ui.element("i")
        clock
    ui.run_javascript("""
      (() => {
        const el = document.getElementById("ds-live-clock");
        if (!el || el.dataset.clockReady) return;
        el.dataset.clockReady = "1";
        const update = () => { el.textContent = new Date().toLocaleTimeString([], {hour12:false}); };
        update(); window.setInterval(update, 1000);
      })();
    """)

def music_control() -> None:
    music = {"on": False}
    button = ui.button("♫ AMBIENCE: OFF").classes("ds-btn-outline")
    def toggle():
        music["on"] = not music["on"]
        if music["on"]:
            ui.run_javascript("""
            (() => {
              if (window.__dsMusic) { window.__dsMusic.ctx.resume(); window.__dsMusic.master.gain.setTargetAtTime(0.16, window.__dsMusic.ctx.currentTime, 0.18); return; }
              const C = window.AudioContext || window.webkitAudioContext;
              if (!C) return;
              const ctx = new C(), master = ctx.createGain(), filter = ctx.createBiquadFilter();
              master.gain.value = 0.16; filter.type = 'lowpass'; filter.frequency.value = 720;
              filter.connect(master); master.connect(ctx.destination);
              [65.41,130.81,164.81,196,246.94].forEach((hz,i) => {
                const osc=ctx.createOscillator(), gain=ctx.createGain();
                osc.type=i===1?'triangle':'sine'; osc.frequency.value=hz; gain.gain.value=[.22,.12,.075,.055,.025][i];
                osc.connect(gain); gain.connect(filter); osc.start();
              });
              window.__dsMusic={ctx,master};
            })();
            """)
            button.text = "♫ AMBIENCE: ON"
        else:
            ui.run_javascript("if(window.__dsMusic){window.__dsMusic.master.gain.setTargetAtTime(0,window.__dsMusic.ctx.currentTime,.15);window.setTimeout(()=>window.__dsMusic?.ctx.suspend(),250);}")
            button.text = "♫ AMBIENCE: OFF"
    button.on_click(toggle)

def leaderboard_panel(mode: str = "all") -> None:
    with ui.card().classes("ds-card w-full"):
        with ui.row().classes("items-center justify-between w-full"):
            with ui.column().classes("gap-0"):
                ui.label("DRAGONSLAYER NETWORK").classes("ds-eyebrow")
                ui.label("GLOBAL LEADERBOARD").classes("text-lg font-black tracking-widest")
            ui.button("↻ REFRESH", on_click=lambda: render_rows.refresh()).classes("ds-btn-outline")
        ui.label("Lifetime totals across saved runs. One shared ranking.").classes("text-xs text-grey-5")
        @ui.refreshable
        def render_rows():
            try:
                records = read_scores("shadow-hunt" if mode == "shadow-hunt" else None)
                totals: dict[str, dict[str, Any]] = {}
                for row in records:
                    key = row["player_name"].casefold()
                    entry = totals.setdefault(key, {"name": row["player_name"], "xp": 0, "best": 0})
                    entry["xp"] += int(row["xp"] or 0)
                    entry["best"] = max(entry["best"], int(row["score"] or 0))
                values = sorted(totals.values(), key=lambda x: (x["best"], x["xp"]) if mode == "shadow-hunt" else (x["xp"], x["best"]), reverse=True)[:10]
                if not values:
                    ui.label("No global scores yet. Be the first to claim a place.").classes("text-grey-5 text-sm py-4")
                for index, entry in enumerate(values, 1):
                    with ui.row().classes("ds-rank-row w-full"):
                        ui.label(f"#{index}").classes("ds-rank-num")
                        ui.label(entry["name"]).classes("font-semibold")
                        ui.label(f'{entry["best"]} pts' if mode == "shadow-hunt" else f'{entry["xp"]:,} XP').classes("ds-rank-score")
            except Exception:
                ui.label("Global rankings are waiting for the database connection.").classes("text-amber-4 text-sm py-4")
        render_rows()
        ui.label("Use a nickname only. Player-submitted scores are not independently verified.").classes("text-xs text-grey-7")

@app.get("/health")
def health():
    return {"ok": True, "framework": "NiceGUI", "service": "dragonslayerthe1st-python"}

@app.get("/api/leaderboard")
def api_leaderboard(game: str | None = Query(default=None)):
    try:
        return read_scores(game if game == "shadow-hunt" else None)
    except Exception:
        raise HTTPException(status_code=503, detail="Leaderboard database is not connected yet")

@app.post("/api/leaderboard")
def api_submit(payload: dict[str, Any]):
    """Accept only the supported game and calculate XP on the server."""
    name = clean_name(payload.get('name'))
    game = str(payload.get('game', 'shadow-hunt')).strip()
    try:
        score = int(payload.get('score', 0))
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Score must be a whole number")
    if not name or game != "shadow-hunt" or score < 0 or score > 999:
        raise HTTPException(status_code=400, detail="Invalid nickname, game, or score")
    earned_xp = score * 10 + 25
    try:
        save_score(name, game, score, earned_xp)
        return {"ok": True, "xp": earned_xp}
    except Exception:
        raise HTTPException(status_code=503, detail="Leaderboard database is not connected yet")


# Native NiceGUI pages. The old HTML/JS iframe bridge has been removed.
THEME_NAMES = {w[0]: w[1] for w in WORLD_DATA}
THEME_SYMBOLS = {w[0]: w[4] for w in WORLD_DATA}
PROFILES = [
    ("GitHub", "dragonslayer20121", "https://github.com/dragonslayer20121", "github"),
    ("Roblox", "keshavthehindugod", "", "R"),
    ("Discord", "deaddragon987", "", "D"),
    ("Instagram", "Aayush Anil · @dragonslayerthe1st", "https://www.instagram.com/dragonslayerthe1st/", "◎"),
    ("YouTube", "@dragonslayer64", "https://www.youtube.com/@dragonslayer64", "▶"),
    ("Steam", "Not added yet", "", "S"),
]
HUB_URL = "https://user-name-hub.onrender.com/"

NATIVE_CSS = r"""
<style>
:root{color-scheme:dark;--accent:#ef1738;--bg:#080609;--panel:#120d12;--muted:#b9aab3;--line:#38202a}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0!important;background:radial-gradient(ellipse at 50% -10%,color-mix(in srgb,var(--accent) 28%,transparent),transparent 48%),var(--bg)!important;color:#f8f3f5!important;font-family:Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif}
.q-page{background:transparent!important}.nicegui-content{padding:0!important}
a{color:inherit;text-decoration:none}
.ds-wrap{width:min(1120px,calc(100% - 34px));margin:auto;padding:18px 0 54px}
.ds-nav{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;padding:12px 0 20px;border-bottom:1px solid var(--line)}
.ds-brand{font-size:14px;font-weight:950;letter-spacing:.13em;color:#fff}.ds-brand span{color:var(--accent)}
.ds-links{display:flex;gap:8px;flex-wrap:wrap}.ds-links a,.ds-links button{border:1px solid var(--line);background:#ffffff08;border-radius:999px;padding:9px 12px;color:#c8c0c7;font-size:10px;font-weight:850;letter-spacing:.08em}
.ds-links a:hover{border-color:var(--accent);color:#fff}
.ds-hero{text-align:center;padding:62px 10px 42px}.ds-sigil{font-size:45px;color:var(--accent);filter:drop-shadow(0 0 20px var(--accent));cursor:pointer}
.ds-kicker{font-size:10px;letter-spacing:.25em;color:var(--accent);font-weight:900;text-transform:uppercase}
.ds-hero h1{font-size:clamp(42px,8vw,84px);line-height:.98;letter-spacing:-.055em;font-weight:1000;margin:14px 0;text-shadow:0 0 45px color-mix(in srgb,var(--accent) 35%,transparent)}
.ds-hero p{max-width:680px;margin:12px auto;color:#b9aeb7;line-height:1.8;font-size:14px}
.ds-quote{color:var(--accent)!important;font-size:11px!important;font-weight:850;letter-spacing:.09em;text-transform:uppercase}
.ds-status{display:inline-flex;align-items:center;gap:9px;border:1px solid var(--line);border-radius:999px;padding:8px 13px;color:#c6bbc3;font-size:10px;letter-spacing:.1em}
.ds-dot{width:7px;height:7px;border-radius:50%;background:#6add9c;box-shadow:0 0 12px #6add9c}
.ds-section{margin:32px 0 44px}.ds-head{display:flex;align-items:end;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:15px}
.ds-head h2{font-size:17px;font-weight:950;letter-spacing:.08em;color:var(--accent);margin:0}.ds-head span{font-size:10px;color:#8f8490;letter-spacing:.12em}
.ds-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.ds-card{background:linear-gradient(145deg,#19131a,#0e0b10)!important;border:1px solid var(--line)!important;border-radius:16px!important;color:#f8f3f5!important;padding:19px!important;box-shadow:inset 0 0 24px color-mix(in srgb,var(--accent) 7%,transparent)!important}
.ds-card h3{font-size:14px;font-weight:900;letter-spacing:.04em;margin:5px 0 8px;color:#fff}
.ds-card p{font-size:12px;line-height:1.7;color:#b5aab4;margin:6px 0 12px}
.ds-symbol{font-size:26px;color:var(--accent);font-weight:950}
.ds-eyebrow{font-size:9px;color:var(--accent);font-weight:900;letter-spacing:.17em}
/* Force Quasar's primary palette and every button state to use the active world accent. */
:root{--q-primary:var(--accent)!important}
.q-btn:not(.ds-orb){border-radius:999px!important;font-weight:850!important;letter-spacing:.045em;transition:background .16s,border-color .16s,box-shadow .16s,transform .16s}
.q-btn:not(.ds-orb),.q-btn:not(.ds-orb).bg-primary,.bg-primary{background-color:var(--accent)!important;background-image:none!important;border-color:var(--accent)!important;color:#080609!important}
.q-btn:not(.ds-orb) .q-btn__content,.q-btn:not(.ds-orb) .q-icon{color:inherit!important}
.q-btn:not(.ds-orb):not(.ds-btn):not(.ds-btn-outline){background:color-mix(in srgb,var(--accent) 13%,#100d12)!important;border:1px solid color-mix(in srgb,var(--accent) 72%,transparent)!important;color:var(--accent)!important}
.q-btn:not(.ds-orb):hover{box-shadow:0 0 18px color-mix(in srgb,var(--accent) 25%,transparent)!important;transform:translateY(-1px)}
.q-btn.ds-btn,.ds-btn{background:var(--accent)!important;background-color:var(--accent)!important;border:1px solid var(--accent)!important;color:#080609!important;font-weight:950!important;letter-spacing:.08em;border-radius:999px!important;padding:8px 16px!important;box-shadow:0 0 18px color-mix(in srgb,var(--accent) 22%,transparent)!important}
.q-btn.ds-btn .q-btn__content,.q-btn.ds-btn .q-icon{color:#080609!important}
.q-btn.ds-btn-outline,.ds-btn-outline{border:1px solid color-mix(in srgb,var(--accent) 72%,transparent)!important;color:var(--accent)!important;background:color-mix(in srgb,var(--accent) 12%,#100d12)!important;background-color:color-mix(in srgb,var(--accent) 12%,#100d12)!important;border-radius:999px!important;font-weight:900!important}
.q-btn.ds-btn-outline .q-btn__content,.q-btn.ds-btn-outline .q-icon{color:var(--accent)!important}
.q-btn.ds-btn-outline:hover{background:color-mix(in srgb,var(--accent) 22%,#100d12)!important;background-color:color-mix(in srgb,var(--accent) 22%,#100d12)!important}
.q-btn:before{box-shadow:none!important}
.ds-navlinks a.active{border-color:var(--accent)!important;color:var(--accent)!important;background:color-mix(in srgb,var(--accent) 12%,transparent)!important}
.ds-note{border-left:3px solid var(--accent);background:#ffffff08;padding:14px 17px;border-radius:0 12px 12px 0;color:#c0b5be;font-size:12px;line-height:1.7}
.ds-footer{border-top:1px solid var(--line);margin-top:50px;padding:24px 0 35px;text-align:center;color:#827782;font-size:10px;line-height:2;letter-spacing:.1em}
.ds-world{min-height:230px;display:flex;flex-direction:column;gap:8px}.ds-world .q-btn{margin-top:auto;align-self:flex-start}
.ds-world-art{height:92px;width:100%;border-radius:11px;border:1px solid color-mix(in srgb,var(--accent) 48%,transparent);background-image:url('/art/worlds/worlds.svg');background-size:400% 500%;background-repeat:no-repeat;box-shadow:inset 0 0 24px color-mix(in srgb,var(--accent) 16%,transparent)}
.ds-world.active .ds-world-art{box-shadow:inset 0 0 30px color-mix(in srgb,var(--accent) 28%,transparent),0 0 16px color-mix(in srgb,var(--accent) 16%,transparent)}
.ds-world.active{border-color:var(--accent)!important;box-shadow:inset 0 0 35px color-mix(in srgb,var(--accent) 14%,transparent)!important}
.ds-clockbar{position:fixed;right:14px;bottom:13px;z-index:50;display:flex;align-items:center;gap:10px;padding:8px 11px;border:1px solid color-mix(in srgb,var(--accent) 40%,transparent);border-radius:13px;background:#090a12df;backdrop-filter:blur(10px);font-size:11px;font-weight:800}
.ds-bars{display:flex;align-items:center;gap:3px;height:22px}.ds-bars i{width:3px;height:8px;background:var(--accent);border-radius:5px;animation:ds-wave .8s ease-in-out infinite alternate}.ds-bars i:nth-child(2n){animation-delay:.2s}.ds-bars i:nth-child(3n){animation-delay:.4s}
@keyframes ds-wave{to{height:20px;opacity:.45}}
.ds-sidebar{position:fixed;left:0;top:0;bottom:0;width:250px;z-index:100;background:#0d0a10f5;border-right:1px solid color-mix(in srgb,var(--accent) 45%,transparent);padding:22px 15px;transform:translateX(-105%);transition:transform .2s;display:flex;flex-direction:column;gap:9px;box-shadow:12px 0 45px #0008;backdrop-filter:blur(14px)}
.ds-sidebar.open{transform:translateX(0)}.ds-sidebar .q-btn,.ds-sidebar a{justify-content:flex-start;width:100%}
.ds-sidebar-title{font-size:11px;letter-spacing:.18em;color:var(--accent);font-weight:950;margin:10px 0}
.ds-sidebar a{display:block;padding:12px 13px;border:1px solid var(--line);border-radius:10px;color:#eee;font-size:11px;font-weight:850;letter-spacing:.08em}
.ds-sidebar a:hover{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent)}
.ds-sidebar-backdrop{position:fixed;inset:0;background:#0008;z-index:99;display:none}
.ds-sidebar-backdrop.open{display:block}
.ds-game-arena{height:270px;position:relative;overflow:hidden;border:1px solid color-mix(in srgb,var(--accent) 50%,transparent);border-radius:16px;background:radial-gradient(ellipse at center,color-mix(in srgb,var(--accent) 18%,transparent),#090609 72%)}
.ds-orb{position:absolute!important;min-width:54px!important;width:54px;height:54px;border-radius:50%!important;background:var(--accent)!important;color:#090609!important;font-size:23px!important;box-shadow:0 0 26px var(--accent)!important}
.ds-rank{display:grid;grid-template-columns:42px 1fr auto;gap:10px;padding:11px 4px;border-bottom:1px solid var(--line);font-size:12px}
@media(max-width:640px){.ds-wrap{width:calc(100% - 22px)}.ds-hero{padding:42px 4px 32px}.ds-clockbar{right:7px;bottom:7px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
"""

def native_theme_css() -> None:
    color = theme_color()
    index = next((i for i, world in enumerate(WORLD_DATA) if world[0] == theme_id()), 0)
    art_col, art_row = index % 4, index // 4
    preset = str(app.storage.user.get("graphics_preset", "balanced"))
    reduced = bool(app.storage.user.get("setting_reduced", False)) or preset == "low"
    mist = bool(app.storage.user.get("setting_mist", True)) and not reduced
    embers = bool(app.storage.user.get("setting_embers", True)) and preset != "low"
    scanlines = bool(app.storage.user.get("setting_scanlines", True))
    effects = []
    if mist:
        effects.append("body{background-image:radial-gradient(ellipse at 18% 28%,color-mix(in srgb,var(--accent) 18%,transparent),transparent 38%),radial-gradient(ellipse at 82% 76%,color-mix(in srgb,var(--accent) 12%,transparent),transparent 42%),radial-gradient(ellipse at 50% -10%,color-mix(in srgb,var(--accent) 28%,transparent),transparent 48%)!important}")
    if embers:
        effects.append(".ds-hero{position:relative;overflow:hidden}.ds-hero:after{content:'';position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(var(--accent)66 1px,transparent 1.5px);background-size:34px 34px;opacity:.15;animation:ds-embers 16s linear infinite}@keyframes ds-embers{to{transform:translate3d(0,-18px,0)}}")
    if scanlines:
        effects.append("body:after{content:'';position:fixed;inset:0;z-index:30;pointer-events:none;background:repeating-linear-gradient(to bottom,transparent 0 3px,#0000000a 4px);opacity:.22}")
    if reduced:
        effects.append("*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}")
    art_opacity = ".34" if preset == "low" else ".62"
    art_style = (
        "<style>"
        f":root{{--accent:{color};--accent-soft:{color}24;--q-primary:{color}!important}}"
        "body:before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;"
        "background-image:linear-gradient(180deg,#080609a8,#080609e8),url('/art/worlds/worlds.svg');"
        "background-size:100% 100%,400% 500%;background-repeat:no-repeat;"
        f"background-position:center,{art_col * 33.3333:.3f}% {art_row * 25:.1f}%;opacity:{art_opacity}}}"
        "#q-app,.nicegui-content,.q-page-container,.q-page{position:relative;z-index:1}"
        + "".join(effects) +
        "</style>"
    )
    ui.add_head_html(NATIVE_CSS + art_style + f'<meta name="theme-color" content="{color}">')

def native_nav(active: str = "") -> None:
    with ui.row().classes("ds-nav w-full items-center justify-between"):
        ui.html('<a class="ds-brand" href="/">DRAGON<span>SLAYER</span> // HUB</a>')
        with ui.row().classes("ds-links items-center"):
            ui.button("☰ MENU", on_click=lambda: ui.run_javascript("document.getElementById('ds-sidebar').classList.add('open');document.getElementById('ds-sidebar-backdrop').classList.add('open')")).classes("ds-btn-outline")
            for label, path in [("MAIN HUB","/"),("WORLDS","/anime-worlds"),("SHADOW HUNT","/shadow-hunt"),("MINECRAFT","/minecraft"),("SETTINGS","/settings"),("HOW TO USE","/how-to")]:
                ui.link(label, path).classes("active" if active == path else "")
    with ui.element("div").classes("ds-sidebar-backdrop").props("id=ds-sidebar-backdrop") as backdrop:
        backdrop.on("click", lambda: ui.run_javascript("document.getElementById('ds-sidebar').classList.remove('open');document.getElementById('ds-sidebar-backdrop').classList.remove('open')"))
    with ui.element("aside").classes("ds-sidebar").props("id=ds-sidebar"):
        ui.label("DRAGONSLAYER // NAVIGATION").classes("ds-sidebar-title")
        for label, path in [("MAIN HUB","/"),("WORLDS","/anime-worlds"),("SHADOW HUNT","/shadow-hunt"),("MINECRAFT","/minecraft"),("SETTINGS","/settings"),("HOW TO USE","/how-to")]:
            ui.link(label, path).classes("w-full")
        ui.label("AUDIO CONTROLS").classes("ds-sidebar-title")
        native_music_button()
        native_sfx_button()
        ui.button("CLOSE MENU", on_click=lambda: ui.run_javascript("document.getElementById('ds-sidebar').classList.remove('open');document.getElementById('ds-sidebar-backdrop').classList.remove('open')")).classes("ds-btn-outline")

def native_shell(active: str = ""):
    native_theme_css()
    with ui.column().classes("ds-wrap"):
        native_nav(active)

def native_footer() -> None:
    with ui.column().classes("ds-footer w-full"):
        ui.label("MADE BY AAYUSH")
        ui.label("OWNER: AAYUSH — DRAGONSLAYER THE 1ST").classes("font-bold")
        ui.label("COLLABORATORS: CHATGPT · JINWOO")
        ui.label("DRAGONSLAYER // HUB").classes("font-bold")

def native_live_tools() -> None:
    with ui.element("div").classes("ds-clockbar"):
        with ui.element("div").classes("ds-bars"):
            for _ in range(12): ui.element("i")
        clock = ui.label("--:--:--")
        clock.props("id=ds-native-clock")
    ui.run_javascript("""(()=>{const e=document.getElementById('ds-native-clock');if(!e||e.dataset.ready)return;e.dataset.ready='1';const f=()=>e.textContent=new Date().toLocaleTimeString([], {hour12:true});f();setInterval(f,1000)})();""")

def native_music_button() -> None:
    state = {"on": False}
    wants_music = bool(app.storage.user.get("music_enabled", False))
    volume = int(app.storage.user.get("music_volume", 18))
    b = ui.button("♫ MUSIC: TAP TO RESUME" if wants_music else "♫ MUSIC: OFF").classes("ds-btn-outline")
    level = ui.slider(min=0, max=60, value=volume).props("label label-always").classes("w-36")
    ui.label("VOLUME").classes("ds-eyebrow")
    def change_volume(value):
        app.storage.user["music_volume"] = int(value)
        ui.run_javascript(f"if(window.__dsMusic)window.__dsMusic.master.gain.setTargetAtTime({int(value)/100:.3f},window.__dsMusic.ctx.currentTime,.12)")
    level.on_value_change(lambda e: change_volume(e.value))
    def toggle():
        state["on"] = not state["on"]
        app.storage.user["music_enabled"] = state["on"]
        if state["on"]:
            ui.run_javascript(f"""(()=>{{const C=window.AudioContext||window.webkitAudioContext;if(!C)return;if(window.__dsMusic){{window.__dsMusic.ctx.resume();window.__dsMusic.master.gain.setTargetAtTime({volume/100:.3f},window.__dsMusic.ctx.currentTime,.2);return}}const c=new C(),m=c.createGain(),f=c.createBiquadFilter();m.gain.value={volume/100:.3f};f.type='lowpass';f.frequency.value=720;f.connect(m);m.connect(c.destination);[[65.41,.22,'sine'],[130.81,.12,'triangle'],[164.81,.075,'sine'],[196,.055,'sine'],[246.94,.025,'sine']].forEach(([hz,gain,type])=>{{const o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.value=hz;g.gain.value=gain;o.connect(g);g.connect(f);o.start()}});const lfo=c.createOscillator(),lg=c.createGain();lfo.frequency.value=.075;lg.gain.value=95;lfo.connect(lg);lg.connect(f.frequency);lfo.start();window.__dsMusic={{ctx:c,master:m}}}})();""")
            b.text = "♫ MUSIC: ON"
        else:
            ui.run_javascript("if(window.__dsMusic){window.__dsMusic.master.gain.setTargetAtTime(0,window.__dsMusic.ctx.currentTime,.15);window.setTimeout(()=>window.__dsMusic?.ctx.suspend(),250)}")
            b.text = "♫ MUSIC: OFF"
    b.on_click(toggle)

def native_sfx_button() -> None:
    state = {"on": bool(app.storage.user.get("sfx_enabled", True))}
    b = ui.button("SFX: ON" if state["on"] else "SFX: OFF").classes("ds-btn-outline")
    def toggle():
        state["on"] = not state["on"]
        app.storage.user["sfx_enabled"] = state["on"]
        b.text = "SFX: ON" if state["on"] else "SFX: OFF"
        ui.run_javascript(f"window.__dsSfxEnabled={str(state['on']).lower()}")
    b.on_click(toggle)
    ui.run_javascript("""(()=>{window.__dsSfxEnabled=true;if(window.__dsSfxBound)return;window.__dsSfxBound=true;document.addEventListener('click',e=>{if(!window.__dsSfxEnabled||!e.target.closest('button,a,.q-btn'))return;try{const C=window.AudioContext||window.webkitAudioContext;if(!C)return;const c=window.__dsSfxContext||(window.__dsSfxContext=new C());if(c.state==='suspended')c.resume();const o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.setValueAtTime(620,c.currentTime);o.frequency.exponentialRampToValueAtTime(390,c.currentTime+.045);g.gain.setValueAtTime(.025,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+.055);o.connect(g);g.connect(c.destination);o.start();o.stop(c.currentTime+.06)}catch(e){}})})();""")


def world_card(world: tuple, index: int) -> None:
    wid, title, desc, color, symbol = world
    active = theme_id() == wid
    with ui.card().classes("ds-card ds-world" + (" active" if active else "")):
        art_col, art_row = (index - 1) % 4, (index - 1) // 4
        ui.html(f'<div class="ds-world-art" style="background-position:{art_col * 33.3333:.3f}% {art_row * 25:.1f}%"></div>')
        ui.label(f"WORLD {index:02d} // {title}").classes("ds-eyebrow")
        ui.label(symbol).classes("ds-symbol").style(f"color:{color}")
        ui.label(title).classes("text-sm font-black tracking-wider")
        ui.label(desc).classes("text-xs text-grey-5")
        ui.button("CURRENT WORLD ✓" if active else "SELECT WORLD ↗", on_click=lambda w=wid: set_theme(w)).classes("ds-btn" if active else "ds-btn-outline")

@ui.page("/")
def home_page():
    native_shell("/")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("♜").classes("ds-sigil")
            ui.label("THE SHADOWS ARE WAITING").classes("ds-kicker")
            ui.html("<h1>DRAGONSLAYER<br>THE 1ST</h1>")
            ui.label("My links, games, and anime stuff — all in one place.").classes("text-sm text-grey-5")
            ui.label("“You can run from the shadows. They still answer to me.”").classes("ds-quote")
            ui.label("●  THIS IS MY CORNER OF THE INTERNET").classes("ds-status")
            portal = ui.dialog()
            with portal, ui.card().classes("ds-card w-full"):
                active_world = WORLD_BY_ID[theme_id()]
                ui.label("A NEW POWER HAS AWAKENED").classes("ds-eyebrow")
                ui.label(active_world[1]).classes("text-2xl font-black")
                ui.label(active_world[2]).classes("text-sm text-grey-5")
                ui.button("ENTER THIS WORLD ↗", on_click=portal.close).classes("ds-btn")
            ui.button("✦  OPEN CHARACTER PORTAL", on_click=lambda: (record_adventure("portal"), portal.open())).classes("ds-btn")
        with ui.card().classes("ds-card w-full"):
            ui.label("A QUICK NOTE // WORK IN PROGRESS").classes("ds-eyebrow")
            ui.label("SITE NOTES").classes("text-lg font-black")
            ui.label("I’m still adding links and checking that everything works well on phones. Some things may change as I go.").classes("text-sm text-grey-5")
            ui.label("GAMES     ·     ANIME     ·     MY LINKS").classes("ds-eyebrow")
        with ui.column().classes("ds-section w-full"):
            with ui.row().classes("ds-head w-full"):
                ui.label("✦  ADVENTURE SYSTEM").classes("text-lg font-black")
                ui.label("TRAVEL · QUESTS · COLLECTION").classes("text-xs text-grey-6")
            with ui.grid(columns=2).classes("w-full"):
                with ui.card().classes("ds-card"):
                    ui.label("WORLD TRAVEL").classes("ds-eyebrow")
                    ui.label("THE MULTIVERSE GATE").classes("text-sm font-black")
                    ui.label("Jump between themed worlds. Every trip adds to your explorer progress.")
                    current = {"i": 0}
                    travel_name = ui.label("SHADOW MONARCH").classes("font-black text-lg")
                    travel_count = ui.label("WORLD 1 / 19").classes("text-xs text-grey-5")
                    def travel():
                        current["i"] = (current["i"] + 1) % len(WORLD_DATA)
                        w = WORLD_DATA[current["i"]]
                        travel_name.text = w[1]; travel_count.text = f"WORLD {current['i']+1} / 19"
                    ui.button("TRAVEL TO NEXT WORLD ↗", on_click=travel).classes("ds-btn-outline")
                with ui.card().classes("ds-card"):
                    ui.label("DAILY MISSIONS").classes("ds-eyebrow")
                    ui.label("TODAY'S QUESTS").classes("text-sm font-black")
                    progress = adventure_progress()
                    visited_count = len(progress["daily"].get("visited_worlds", []))
                    hunt_done = bool(progress["daily"].get("hunt", 0))
                    portal_done = bool(progress["daily"].get("portal", 0))
                    for label, done, count in [
                        ("Explore 3 different worlds", visited_count >= 3, f"{min(visited_count,3)}/3"),
                        ("Complete a Shadow Hunt", hunt_done, "1/1" if hunt_done else "0/1"),
                        ("Open an identity portal", portal_done, "1/1" if portal_done else "0/1"),
                    ]:
                        with ui.row().classes("w-full items-center justify-between"):
                            ui.label(("✓  " if done else "◇  ") + label).classes("text-xs text-grey-4")
                            ui.label(count).classes("ds-eyebrow")
                with ui.card().classes("ds-card"):
                    ui.label("MILESTONES").classes("ds-eyebrow")
                    ui.label("ACHIEVEMENTS").classes("text-sm font-black")
                    progress = adventure_progress()
                    unlocked = set(progress.get("achievements", []))
                    for key, label in [("first-step","FIRST STEP"),("world-hopper","WORLD HOPPER"),("portal-walker","PORTAL WALKER"),("daily-clear","DAILY CLEAR")]:
                        ui.label(("✓  " if key in unlocked else "◇  ")+label).classes("text-xs text-grey-5")
                with ui.card().classes("ds-card"):
                    ui.label("CHARACTER VAULT").classes("ds-eyebrow")
                    ui.label("COLLECTION").classes("text-sm font-black")
                    progress = adventure_progress()
                    collection = [("Sung Jinwoo","♜","shadow"),("Rimuru","◉","tensura"),("Naruto","卍","naruto"),("Itachi","写","itachi"),("Spider-Man","蜘蛛","spider-verse"),("Steve","▦","minecraft")]
                    with ui.row().classes("w-full flex-wrap"):
                        for name, symbol, world_id in collection:
                            found = world_id in progress["visited"]
                            with ui.column().classes("items-center p-2"):
                                ui.label(symbol if found else "?").classes("ds-symbol")
                                ui.label(name if found else "???").classes("text-xs")
        with ui.column().classes("ds-section w-full"):
            with ui.row().classes("ds-head w-full"):
                ui.label("◆  MY IDENTITIES").classes("text-lg font-black")
                ui.label("SELECT A PORTAL TO ENTER").classes("text-xs text-grey-6")
            with ui.grid(columns=3).classes("w-full"):
                for name, username, url, icon in PROFILES:
                    with ui.card().classes("ds-card"):
                        ui.label(icon).classes("ds-symbol")
                        ui.label(name).classes("font-black")
                        ui.label(username).classes("text-xs text-grey-5")
                        if url:
                            ui.button("VISIT PORTAL ↗", on_click=lambda u=url: (record_adventure("portal"), ui.run_javascript(f"window.open({u!r},'_blank','noopener')"))).classes("ds-btn-outline")
                        else:
                            ui.label("LINK NOT ADDED").classes("ds-eyebrow")
                        ui.button("COPY USERNAME", on_click=lambda u=username: ui.run_javascript(f"navigator.clipboard.writeText({u!r})")).classes("ds-btn-outline")
        with ui.row().classes("w-full items-center justify-center gap-3 flex-wrap"):
            share = ui.dialog()
            with share, ui.card().classes("ds-card"):
                ui.label("SHARE THE HUB").classes("ds-eyebrow")
                ui.label(HUB_URL).classes("text-sm")
                ui.html(f'<img alt="QR code for DragonslayerThe1st" loading="lazy" style="display:block;width:min(220px,65vw);aspect-ratio:1;margin:14px auto;border-radius:12px;background:white;padding:8px" src="https://api.qrserver.com/v1/create-qr-code/?size=440x440&margin=12&data={HUB_URL}">')
                ui.button("COPY WEBSITE LINK", on_click=lambda: ui.run_javascript(f"navigator.clipboard.writeText({HUB_URL!r})")).classes("ds-btn")
                ui.button("CLOSE", on_click=share.close).classes("ds-btn-outline")
            ui.button("SHARE WEBSITE ↗", on_click=share.open).classes("ds-btn-outline")
        leaderboard_panel("all")
        native_footer()
    native_live_tools()

@ui.page("/anime-worlds")
@ui.page("/anime-worlds.html")
def worlds_page():
    native_shell("/anime-worlds")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("WORLD SELECT // MULTIVERSE GATE").classes("ds-kicker")
            ui.html("<h1>CHOOSE YOUR WORLD</h1>")
            ui.label("Nineteen worlds. Nineteen different realities. Choose the one you want to enter.").classes("text-sm text-grey-5")
            ui.label(f"CURRENT WORLD: {THEME_NAMES[theme_id()]}").classes("ds-status")
        with ui.grid(columns=3).classes("w-full"):
            for i, world in enumerate(WORLD_DATA, 1): world_card(world, i)
        native_footer()
    native_live_tools()

@ui.page("/shadow-hunt")
@ui.page("/shadow-hunt.html")
def shadow_hunt_page():
    native_shell("/shadow-hunt")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("30 SECONDS · CATCH THE ORBS").classes("ds-kicker")
            ui.html("<h1>SHADOW HUNT</h1>")
            ui.label("Enter a nickname, start the hunt, and catch as many glowing orbs as you can.").classes("text-sm text-grey-5")
        with ui.card().classes("ds-card w-full"):
            name = ui.input("Player name", placeholder="Enter your player name", maxlength=18).classes("w-full")
            stats = {"score":0,"time":30,"active":False,"name":"","timer":None}
            saved_hunt = app.storage.user.get("shadow_hunt_progress", {"xp":0,"best":0,"runs":0})
            saved_hunt = saved_hunt if isinstance(saved_hunt, dict) else {"xp":0,"best":0,"runs":0}
            saved_xp = int(saved_hunt.get("xp",0))
            with ui.row().classes("w-full justify-around"):
                score_label = ui.label("SCORE: 0").classes("font-black")
                time_label = ui.label("TIME: 30s").classes("font-black")
                player_label = ui.label("PLAYER: —").classes("font-black")
                xp_total_label = ui.label(f"TOTAL XP: {saved_xp}").classes("font-black")
            rank_label = ui.label(f"{shadow_rank(saved_xp)} HUNTER · {saved_xp} XP").classes("ds-eyebrow")
            xp_bar = ui.linear_progress(value=min(1, (saved_xp % 100) / 100)).classes("w-full")
            ui.label(f"PERSONAL BEST: {int(saved_hunt.get('best',0))} ORBS  ·  HUNTS: {int(saved_hunt.get('runs',0))}").classes("text-xs text-grey-5")
            message = ui.label("Enter your name and press START HUNT to begin.").classes("text-sm text-grey-5")
            with ui.element("div").classes("ds-game-arena w-full") as arena:
                orb = ui.button("✦", on_click=lambda: hit()).classes("ds-orb")
                orb.style("display:none")
            def finish():
                if not stats["active"]: return
                stats["active"] = False
                if stats["timer"] is not None:
                    stats["timer"].cancel(); stats["timer"] = None
                earned = stats["score"] * 10 + 25
                saved_hunt["xp"] = int(saved_hunt.get("xp",0)) + earned
                saved_hunt["best"] = max(int(saved_hunt.get("best",0)), stats["score"])
                saved_hunt["runs"] = int(saved_hunt.get("runs",0)) + 1
                app.storage.user["shadow_hunt_progress"] = saved_hunt
                total_xp = int(saved_hunt["xp"])
                xp_total_label.text = f"TOTAL XP: {total_xp}"
                rank_label.text = f"{shadow_rank(total_xp)} HUNTER · {total_xp} XP"
                message.text = f"HUNT COMPLETE · {stats['score']} ORBS · +{earned} XP"
                orb.style("display:none")
                record_adventure("hunt")
                try: save_score(stats["name"], "shadow-hunt", stats["score"], earned)
                except Exception: pass
                refresh_board()
            def hit():
                if not stats["active"]: return
                stats["score"] += 1
                score_label.text = f"SCORE: {stats['score']}"
                earned = stats["score"] * 10 + 25
                projected_xp = int(saved_hunt.get("xp",0)) + earned
                rank_label.text = f"{shadow_rank(projected_xp)} HUNTER · {projected_xp} XP"
                xp_total_label.text = f"TOTAL XP: {projected_xp}"
                xp_bar.value = min(1, (projected_xp % 100) / 100)
                place_orb()
            def place_orb():
                x = random.randint(2, 82); y = random.randint(4, 72)
                orb.style(f"display:block;left:{x}%;top:{y}%;")
            def start_hunt():
                player = clean_name(name.value)
                if not player:
                    ui.notify("Enter a nickname first.", color="warning"); return
                stats.update(score=0,time=30,active=True,name=player)
                score_label.text = "SCORE: 0"; time_label.text = "TIME: 30s"; player_label.text = f"PLAYER: {player}"
                message.text = "GO! CATCH THE SHADOW ORBS."
                place_orb()
                def tick():
                    if not stats["active"]: return
                    stats["time"] -= 1
                    time_label.text = f"TIME: {stats['time']}s"
                    if stats["time"] <= 0: finish()
                if stats["timer"] is not None: stats["timer"].cancel()
                stats["timer"] = ui.timer(1.0, tick, once=False)
            ui.button("START HUNT", on_click=start_hunt).classes("ds-btn")
            ui.separator()
            board_title = ui.label("GLOBAL LEADERBOARD — TOP 10").classes("text-sm font-black tracking-widest")
            board = ui.column().classes("w-full")
            def refresh_board():
                board.clear()
                try:
                    records = read_scores("shadow-hunt")
                    for i, row in enumerate(records[:10],1):
                        with board:
                            with ui.row().classes("ds-rank w-full"):
                                ui.label(f"#{i}").classes("ds-eyebrow")
                                ui.label(row["player_name"])
                                ui.label(f'{row["score"]} pts · {row["xp"]} XP').classes("font-black")
                    if not records: ui.label("No scores yet. Be the first Shadow Hunter.")
                except Exception: ui.label("Global board unavailable until the database is connected.")
            refresh_board()
            ui.button("↻ REFRESH LEADERBOARD", on_click=refresh_board).classes("ds-btn-outline")
        native_footer()
    native_live_tools()

@ui.page("/minecraft")
@ui.page("/minecraft.html")
def minecraft_page():
    native_shell("/minecraft")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("THE BLOCKY SIDE OF THE HUB").classes("ds-kicker")
            ui.html("<h1>MINECRAFT</h1>")
            ui.label("Survive. Explore. Build something ridiculous. The original Minecraft experience — no mods, no modpacks, just vanilla Minecraft.").classes("text-sm text-grey-5")
            ui.label("VANILLA ONLY · SURVIVAL FIRST").classes("ds-status")
        with ui.grid(columns=2).classes("w-full"):
            for symbol,title,desc in [
                ("▦","SURVIVAL","Start with nothing, gather resources, craft your gear, build a base and work your way towards the End."),
                ("⌂","BUILDING","Make starter houses, mega bases, villages, farms and detailed interiors using blocks available in the base game."),
                ("◇","EXPLORATION","Find villages, shipwrecks, trial chambers, ancient cities, strongholds and new biomes."),
                ("⌁","REDSTONE","Experiment with farms, doors, storage systems, item sorters and other contraptions using vanilla mechanics.")]:
                with ui.card().classes("ds-card"):
                    ui.label(symbol).classes("ds-symbol");ui.label(title).classes("font-black");ui.label(desc).classes("text-sm text-grey-5")
        with ui.column().classes("ds-section w-full"):
            ui.label("A CLASSIC SURVIVAL ROADMAP").classes("ds-head")
            for number,title,desc in [("01","START","Collect wood, make tools and find food."),("02","SETTLE","Build shelter, mine ores and gear up."),("03","PREPARE","Explore, trade, enchant and find a stronghold."),("04","CONQUER","Reach the End, defeat the dragon and keep exploring.")]:
                with ui.card().classes("ds-card w-full"):
                    ui.label(f"{number} — {title}").classes("ds-eyebrow");ui.label(desc)
            ui.label("Vanilla rule: Everything featured here should be achievable in unmodded Minecraft. Resource packs and shaders are optional visual changes; gameplay mods and modpack-only features are outside this page.").classes("ds-note")
        native_footer()
    native_live_tools()

@ui.page("/settings")
@ui.page("/settings.html")
def settings_page():
    native_shell("/settings")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("DISPLAY SETTINGS").classes("ds-kicker")
            ui.html("<h1>GRAPHICS & PERFORMANCE</h1>")
            ui.label("Choose how much animation you want. Your settings are saved in this browser.").classes("text-sm text-grey-5")
        with ui.card().classes("ds-card w-full"):
            ui.label("GRAPHICS PRESET").classes("ds-eyebrow")
            preset = ui.radio(["LOW POWER","BALANCED","HIGH VISUALS"], value={"low":"LOW POWER","balanced":"BALANCED","high":"HIGH VISUALS"}.get(str(app.storage.user.get("graphics_preset","balanced")),"BALANCED")).props("inline")
            embers = ui.switch("Ember particles", value=bool(app.storage.user.get("setting_embers",True)))
            mist = ui.switch("Animated mist", value=bool(app.storage.user.get("setting_mist",True)))
            scan = ui.switch("Scanline overlay", value=bool(app.storage.user.get("setting_scanlines",True)))
            reduced = ui.switch("Reduced motion", value=bool(app.storage.user.get("setting_reduced",False)))
            status = ui.label("")
            def save_settings():
                app.storage.user["graphics_preset"] = {"LOW POWER":"low","BALANCED":"balanced","HIGH VISUALS":"high"}.get(preset.value,"balanced")
                app.storage.user["setting_embers"] = embers.value
                app.storage.user["setting_mist"] = mist.value
                app.storage.user["setting_scanlines"] = scan.value
                app.storage.user["setting_reduced"] = reduced.value
                status.text = "SETTINGS SAVED IN THIS BROWSER."
                ui.notify("Settings saved.", color="positive")
            def reset_settings():
                preset.value="BALANCED";embers.value=True;mist.value=True;scan.value=True;reduced.value=False
                save_settings()
            with ui.row():
                ui.button("SAVE SETTINGS",on_click=save_settings).classes("ds-btn")
                ui.button("RESET TO BALANCED",on_click=reset_settings).classes("ds-btn-outline")
            ui.label("Recommended for slower laptops: LOW POWER + Reduced motion.").classes("ds-note")
        native_footer()
    native_live_tools()

@ui.page("/how-to")
@ui.page("/how-to.html")
def how_to_page():
    native_shell("/how-to")
    with ui.column().classes("w-full"):
        with ui.column().classes("ds-hero w-full items-center"):
            ui.label("QUICK GUIDE").classes("ds-kicker")
            ui.html("<h1>HOW TO USE THE HUB</h1>")
            ui.label("A quick guide to the main hub, all 19 worlds, profile links, graphics settings, and Shadow Hunt.").classes("text-sm text-grey-5")
        guides = [
            ("01 // THEMES","Choose your world","Open WORLDS and choose from 19 universes, including anime, superheroes, Indian cinema, Minecraft and more. Your selection is saved in this browser."),
            ("02 // CHARACTER PORTAL","Click the site logo","The main hub's logo and portal open the character screen. Close it with the close control or Escape."),
            ("03 // SOUND & EFFECTS","Customize the atmosphere","Use the music control for background ambience. Audio only starts after you turn it on."),
            ("04 // PROFILES","Explore your links","Scroll to My Identities. Visit Portal opens a profile link, and Copy Username copies the name shown on the card."),
            ("05 // SHADOW HUNT","Play the mini-game","Enter a nickname, start the round, then click the glowing orb as quickly as you can. You have 30 seconds."),
            ("06 // GRAPHICS","Tune performance","Open Settings to choose a graphics preset and toggle particles, mist, scanlines and reduced motion.")
        ]
        with ui.grid(columns=2).classes("w-full"):
            for kicker,title,desc in guides:
                with ui.card().classes("ds-card"):
                    ui.label(kicker).classes("ds-eyebrow");ui.label(title).classes("font-black");ui.label(desc).classes("text-sm text-grey-5")
        ui.label("Quick tip: If an update doesn't appear, refresh with Ctrl + F5. Never enter passwords or private account details into public forms.").classes("ds-note")
        native_footer()
    native_live_tools()

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000")),
        title="Aayush | DragonslayerThe1st",
        favicon="⚔️",
        reload=False,
        storage_secret=os.getenv("STORAGE_SECRET", "dragonslayerthe1st-python-session-key-change-me"),
        show=False,
    )
