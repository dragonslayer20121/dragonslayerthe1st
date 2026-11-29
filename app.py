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

# DragonslayerThe1st — Python-first NiceGUI rebuild.
# UI, navigation, interactions and game rules are defined in Python.
# NiceGUI renders them in the browser; CSS supplies the visual effects.

WORLD_DATA = [
    ("shadow", "THE SHADOW MONARCH", "Command the darkness. A black-and-crimson realm shaped by shadow soldiers, monarch authority, and an awakening beyond limits.", "#ef3753", "♛"),
    ("naruto", "NARUTO — SHINOBI LEGACY", "Feel the Will of Fire. A world of shinobi bonds, hidden villages, sealing arts, and the blazing resolve of the Nine-Tails.", "#f07825", "◎"),
    ("black-clover", "BLACK CLOVER — WIZARD KING", "Break past your limits. Enter a realm of grimoires, rival squads, anti-magic, and the relentless climb toward the Wizard King.", "#a8e84a", "♣"),
    ("bleach", "BLEACH — SOUL REAPER", "Unleash spiritual pressure. A realm of Zanpakutō, Soul Reapers, hollow masks, and battles that reach beyond life and death.", "#a6b5d8", "⚔"),
    ("tensura", "TENSURA — RIMURU TEMPEST", "Build a nation from the impossible. Azure magic, monster allies, evolving skills, and the calm authority of Rimuru Tempest.", "#45c9ed", "◆"),
    ("jailer-2", "JAILER 2 — TIGER'S RETURN", "Step into a larger-than-life underworld. A dark gold-and-crimson tribute to Tiger Muthuvel Pandian and the Jailer legacy.", "#d9a441", "虎"),
    ("avengers", "MARVEL — AVENGERS", "Assemble Earth's Mightiest Heroes. A cinematic world of heroic alliances, cosmic threats, and the power to stand together.", "#d94d43", "A"),
    ("spider-verse", "SPIDER-MAN — ACROSS THE SPIDER-VERSE", "Leap between dimensions. Neon colours, glitch energy, web-slinging heroes, and the infinite possibilities of the Spider-Verse.", "#df4bba", "蜘蛛"),
    ("spider-brand-new-day", "SPIDER-MAN — BRAND NEW DAY", "A new chapter begins in New York. Classic red-and-blue hero energy, street-level adventures, and a fresh start for Spider-Man.", "#e74b50", "🕸"),
    ("itachi", "ITACHI UCHIHA — THE SHARINGAN", "Enter the world of the Uchiha prodigy. Crimson Sharingan light, silent crows, masterful genjutsu, and the shadowed path of the Akatsuki.", "#d92742", "写"),
    ("boruto-roast", "BORUTO — THE “TOTALLY NOT NARUTO” ERA", "Where the old legends get handed off, the power-ups arrive at suspicious speed, and apparently every parent passes down prodigy-level talent. Average was removed from the bloodline.", "#ed7d46", "?"),
    ("life-cycle", "BORN TO STUDY. WORK. REPEAT. DIE.", "Humanity's most questionable life tutorial: arrive as a baby, get sent to school, spend years studying for a job, work until retirement, then roll credits. Who designed this system?", "#d3bd91", "⌛"),
    ("hunter-x-hunter", "HUNTER × HUNTER", "Enter a world of Nen, dangerous exams, impossible journeys, and unforgettable rivalries. Follow Gon, Killua, Kurapika and Leorio beyond an ordinary adventure.", "#53c98b", "✦"),
    ("thalapathy-vijay", "VIJAY — THE THALAPATHY WORLD", "A tribute to Vijay's cinematic universe: mass moments, memorable roles, sharp style, punchy action, and unmistakable big-screen energy.", "#d9b34d", "★"),
    ("kgf-rocky", "KGF — ROCKY BHAI", "From the streets to the gold fields, enter Rocky's world of ambition, power, loyalty, and a kingdom built with an unbreakable will.", "#d5a23b", "₭"),
    ("pushpa", "PUSHPA — THE RULE", "Enter Pushpa Raj's rugged world of grit, swagger, forest trails, and a rise that refuses to bow. Thaggede Le.", "#b65b36", "✦"),
    ("kantara", "KANTARA — THE DIVINE MYSTERY", "A world rooted in the land, its people, ancient traditions, and the mysterious force that watches over the forest. A tribute to Kantara's atmosphere and folklore.", "#b7a35d", "◉"),
    ("berserk-guts", "BERSERK — GUTS, THE ONE WHO SUFFERED THE MOST", "Enter the dark fantasy world of Berserk. Guts endured relentless hardship, betrayal, and loss—and kept fighting to survive. A tribute to the Black Swordsman.", "#a3a3a3", "⚔"),
    ("minecraft", "MINECRAFT — VANILLA SURVIVAL", "Start with nothing and shape your own world. Gather resources, build a home, explore biomes, master redstone, visit the Nether, and take on the Ender Dragon — all in pure vanilla Minecraft.", "#70bd72", "▦"),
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

def theme_id() -> str:
    value = app.storage.browser.get("world_theme", DEFAULT_THEME)
    return value if value in WORLD_BY_ID else DEFAULT_THEME

def theme_color() -> str:
    return WORLD_BY_ID[theme_id()][3]

def set_theme(value: str) -> None:
    if value in WORLD_BY_ID:
        app.storage.browser["world_theme"] = value
        ui.notify(f"{WORLD_BY_ID[value][1]} selected", color="positive")
        ui.navigate.to("/")

def add_theme_css() -> None:
    color = theme_color()
    preset = app.storage.browser.get("graphics_preset", "balanced")
    reduced = bool(app.storage.browser.get("setting_reduced", False)) or preset == "low"
    mist = bool(app.storage.browser.get("setting_mist", True)) and not reduced
    scanlines = bool(app.storage.browser.get("setting_scanlines", True))
    embers = bool(app.storage.browser.get("setting_embers", True)) and preset != "low"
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

@ui.page("/")
def home_page():
    shell("/")
    with ui.column().classes("ds-hero w-full"):
        ui.label("THE SHADOWS ARE WAITING").classes("ds-kicker")
        ui.label("DRAGONSLAYER\nTHE 1ST").classes("text-white text-center font-black").style("font-size:clamp(42px,8vw,86px);line-height:.98;letter-spacing:-.055em;white-space:pre-line")
        ui.label("My links, games, and anime stuff — all in one place.").classes("text-grey-4")
        ui.label("“You can run from the shadows. They still answer to me.”").classes("ds-quote")
        ui.label("●  THIS IS MY CORNER OF THE INTERNET").classes("ds-status")
        with ui.row().classes("justify-center gap-3 mt-4 flex-wrap"):
            ui.button("ENTER THE WORLDS ↗", on_click=lambda: ui.navigate.to("/anime-worlds")).classes("ds-btn")
            ui.button("PLAY SHADOW HUNT ✦", on_click=lambda: ui.navigate.to("/shadow-hunt")).classes("ds-btn-outline")
    with ui.column().classes("ds-section w-full"):
        with ui.row().classes("ds-section-head w-full"):
            ui.label("SITE NOTES").classes("text-lg font-black")
            ui.label("WORK IN PROGRESS")
        with ui.card().classes("ds-card w-full"):
            ui.label("A QUICK NOTE").classes("ds-eyebrow")
            ui.label("A personal hub for anime worlds, games, Minecraft and projects. I’m refining the Python version before expanding it further.").classes("text-grey-4")
            with ui.row().classes("gap-2"):
                for tag in ["GAMES", "ANIME", "MY LINKS"]:
                    ui.label(tag).classes("ds-tag")
    with ui.column().classes("ds-section w-full"):
        with ui.row().classes("ds-section-head w-full"):
            ui.label("✦ ADVENTURE SYSTEM")
            ui.label("TRAVEL · QUESTS · COLLECTION")
        with ui.grid(columns=2).classes("w-full gap-4"):
            with ui.card().classes("ds-card"):
                ui.label("WORLD TRAVEL").classes("ds-eyebrow")
                ui.label("THE MULTIVERSE GATE").classes("text-lg font-black")
                ui.label("Jump between themed worlds. Every trip adds to your explorer progress.").classes("text-grey-4 text-sm")
                ui.button("EXPLORE 19 WORLDS ↗", on_click=lambda: ui.navigate.to("/anime-worlds")).classes("ds-btn")
            with ui.card().classes("ds-card"):
                ui.label("DAILY MISSIONS").classes("ds-eyebrow")
                ui.label("TODAY'S QUESTS").classes("text-lg font-black")
                ui.label("Explore a world, play Shadow Hunt, and visit the Minecraft corner.").classes("text-grey-4 text-sm")
                ui.label("□  Choose a world\n□  Play one round\n□  Check out Minecraft").classes("text-grey-4 text-sm")
            with ui.card().classes("ds-card"):
                ui.label("MILESTONES").classes("ds-eyebrow")
                ui.label("ACHIEVEMENTS").classes("text-lg font-black")
                for badge in ["MULTIVERSE EXPLORER", "SHADOW HUNTER", "BLOCK BUILDER"]:
                    ui.label("✦  " + badge).classes("ds-tag")
            with ui.card().classes("ds-card"):
                ui.label("CHARACTER VAULT").classes("ds-eyebrow")
                ui.label("COLLECTION").classes("text-lg font-black")
                ui.label("Discover the characters and universes represented throughout the worlds collection.").classes("text-grey-4 text-sm")
                ui.button("OPEN WORLDS", on_click=lambda: ui.navigate.to("/anime-worlds")).classes("ds-btn-outline")
    with ui.column().classes("ds-section w-full"):
        with ui.row().classes("ds-section-head w-full"):
            ui.label("◆ MY IDENTITIES")
            ui.label("SELECT A PORTAL TO ENTER")
        with ui.grid(columns=3).classes("w-full gap-3"):
            for label, detail in [("GAMING", "Game profiles and worlds"), ("ANIME", "Favourite anime universes"), ("PROJECTS", "Things built by Aayush")]:
                with ui.card().classes("ds-card"):
                    ui.label(label).classes("ds-eyebrow")
                    ui.label(detail).classes("text-grey-4 text-sm")
        ui.label("A couple of links are still missing. They’ll be added when they’re ready. Never share passwords or private account details here.").classes("ds-note w-full")
    leaderboard_panel("all")
    with ui.row().classes("items-center gap-3 mt-4"):
        music_control()
        ui.button("GRAPHICS & SETTINGS", on_click=lambda: ui.navigate.to("/settings")).classes("ds-btn-outline")
    footer()
    live_tools()

@ui.page("/anime-worlds")
def worlds_page():
    shell("/anime-worlds")
    with ui.column().classes("ds-hero w-full"):
        ui.label("MULTIVERSE SELECT // 019 WORLDS").classes("ds-kicker")
        ui.label("CHOOSE YOUR\nWORLD").style("font-size:clamp(38px,7vw,72px);line-height:1;white-space:pre-line;font-weight:1000;letter-spacing:-.05em")
        ui.label("Choose a universe. Each world brings its own colours, atmosphere, and effects to your hub.").classes("text-grey-4")
        ui.label("CURRENT WORLD: " + WORLD_BY_ID[theme_id()][1]).classes("ds-tag")
    with ui.element("div").classes("ds-grid ds-shell"):
        for wid, title, desc, color, symbol in WORLD_DATA:
            with ui.card().classes("ds-card ds-world-card"):
                ui.label(f"WORLD {WORLD_DATA.index((wid,title,desc,color,symbol))+1:02d} // {wid.upper()}").classes("ds-eyebrow")
                ui.label(symbol).classes("symbol").style(f"font-size:30px;color:{color}")
                ui.label(title).classes("font-black text-base")
                ui.label(desc).classes("desc")
                ui.button("SELECT WORLD ↗", on_click=lambda w=wid: set_theme(w)).classes("ds-btn-outline w-full")
    with ui.column().classes("ds-shell w-full"):
        ui.separator().classes("my-8")
        ui.label("Your selected world colour is saved in this browser and used across the Python-built pages.").classes("ds-note w-full")
        footer()
    live_tools()

@ui.page("/shadow-hunt")
def shadow_hunt_page():
    shell("/shadow-hunt")
    with ui.column().classes("ds-hero w-full"):
        ui.label("SYSTEM // REACTION TRAINING").classes("ds-kicker")
        ui.label("SHADOW HUNT").style("font-size:clamp(42px,8vw,76px);font-weight:1000;letter-spacing:-.05em")
        ui.label("Click the glowing orb as many times as you can in 30 seconds.").classes("text-grey-4")
    name_input = ui.input("Hunter nickname (max 18 characters)", placeholder="Enter a nickname").props("maxlength=18").classes("w-full max-w-md")
    score_label = ui.label("SCORE  0").classes("text-2xl font-black")
    time_label = ui.label("TIME  30s").classes("ds-eyebrow")
    status = ui.label("Enter a nickname and start your hunt.").classes("text-grey-4 text-sm")
    score_state = {"score": 0, "seconds": 30, "active": False, "timer": None}
    with ui.element("div").classes("ds-arena w-full"):
        orb = ui.button("✦").classes("ds-orb").style("left:45%;top:42%")
        orb.disable()
    def move_orb():
        orb.style(f"left:{random.randint(5,88)}%;top:{random.randint(5,72)}%")
    def finish():
        score_state["active"] = False
        orb.disable()
        name = clean_name(name_input.value)
        earned = score_state["score"] * 10 + 25
        try:
            save_score(name, "shadow-hunt", score_state["score"], earned)
            status.set_text(f"Hunt complete! {score_state['score']} points · {earned} XP added to the global board.")
        except Exception:
            status.set_text(f"Hunt complete! {score_state['score']} points. Global saving is waiting for the database connection.")
        ui.notify("Hunt complete!", color="positive")
    def tick():
        if not score_state["active"]:
            return
        score_state["seconds"] -= 1
        time_label.set_text(f"TIME  {score_state['seconds']}s")
        if score_state["seconds"] <= 0:
            score_state["timer"].cancel()
            finish()
    def hit():
        if not score_state["active"]:
            return
        score_state["score"] += 1
        score_label.set_text(f"SCORE  {score_state['score']}")
        move_orb()
    orb.on_click(hit)
    def start():
        if not clean_name(name_input.value):
            ui.notify("Enter a nickname first.", color="warning")
            return
        if score_state["active"]:
            return
        score_state.update(score=0, seconds=30, active=True)
        score_label.set_text("SCORE  0")
        time_label.set_text("TIME  30s")
        status.set_text("Hunt active — catch the shadow orb!")
        orb.enable()
        move_orb()
        score_state["timer"] = ui.timer(1, tick)
    ui.button("START HUNT", on_click=start).classes("ds-btn")
    with ui.column().classes("ds-section w-full"):
        leaderboard_panel("shadow-hunt")
        ui.label("Hunter ranks are based on earned XP: E-Rank → D-Rank → C-Rank → B-Rank → A-Rank → S-Rank → Shadow Commander → Shadow Monarch.").classes("ds-note")
    footer()
    live_tools()

@ui.page("/minecraft")
def minecraft_page():
    shell("/minecraft")
    with ui.column().classes("ds-hero w-full"):
        ui.label("THE BLOCKY SIDE OF THE HUB").classes("ds-kicker")
        ui.label("MINECRAFT").style("font-size:clamp(44px,8vw,78px);font-weight:1000;letter-spacing:-.05em")
        ui.label("Survive. Explore. Build something ridiculous. This page is dedicated to the original Minecraft experience — no mods, no modpacks, just vanilla Minecraft.").classes("text-grey-4")
        ui.label("VANILLA ONLY · SURVIVAL FIRST").classes("ds-tag")
    with ui.column().classes("ds-section w-full"):
        ui.label("THE VANILLA EXPERIENCE").classes("ds-section-head")
        with ui.grid(columns=2).classes("w-full gap-4"):
            cards = [
                ("▦", "Survival", "Start with nothing, gather resources, craft your gear, build a base and work your way towards the End."),
                ("⌂", "Building", "Make starter houses, mega bases, villages, farms and detailed interiors using blocks available in the base game."),
                ("◇", "Exploration", "Find villages, shipwrecks, trial chambers, ancient cities, strongholds and new biomes."),
                ("⌁", "Redstone", "Experiment with farms, doors, storage systems, item sorters and other contraptions using vanilla mechanics."),
            ]
            for symbol, title, desc in cards:
                with ui.card().classes("ds-card"):
                    ui.label(symbol).classes("text-3xl").style("color:var(--accent)")
                    ui.label(title).classes("font-black text-lg")
                    ui.label(desc).classes("text-grey-4 text-sm")
    with ui.column().classes("ds-section w-full"):
        ui.label("A CLASSIC SURVIVAL ROADMAP").classes("ds-section-head")
        for num, title, desc in [
            ("01 — START", "Collect wood, make tools and find food."),
            ("02 — SETTLE", "Build shelter, mine ores and gear up."),
            ("03 — PREPARE", "Explore, trade, enchant and find a stronghold."),
            ("04 — CONQUER", "Reach the End, defeat the dragon and keep exploring."),
        ]:
            with ui.card().classes("ds-card w-full"):
                ui.label(num).classes("ds-eyebrow")
                ui.label(title).classes("font-black")
                ui.label(desc).classes("text-grey-4 text-sm")
        ui.label("Vanilla rule: Everything featured here should be achievable in unmodded Minecraft. Resource packs and shaders are optional visual changes; gameplay mods and modpack-only features are outside this page.").classes("ds-note")
    footer()
    live_tools()

@ui.page("/settings")
def settings_page():
    shell("/settings")
    with ui.column().classes("ds-hero w-full"):
        ui.label("DISPLAY SETTINGS").classes("ds-kicker")
        ui.label("GRAPHICS &\nPERFORMANCE").style("font-size:clamp(38px,7vw,68px);line-height:1;white-space:pre-line;font-weight:1000")
        ui.label("Choose how much animation you want. Your settings are saved in this browser.").classes("text-grey-4")
    current = app.storage.browser.get("graphics_preset", "balanced")
    preset = ui.radio({"low": "LOW POWER", "balanced": "BALANCED", "high": "HIGH VISUALS"}, value=current).props("inline").classes("text-white")
    switches = {}
    with ui.card().classes("ds-card w-full"):
        ui.label("CUSTOM CONTROLS").classes("ds-eyebrow")
        for key, title, detail, default in [
            ("embers", "Ember particles", "Floating sparks on the background.", True),
            ("mist", "Animated mist", "Slow-moving background colour layers.", True),
            ("scanlines", "Scanline overlay", "Subtle screen texture.", True),
            ("reduced", "Reduced motion", "Stops decorative movement for a calmer experience.", False),
        ]:
            with ui.row().classes("ds-switch-row w-full"):
                with ui.column().classes("gap-0"):
                    ui.label(title).classes("font-bold")
                    ui.label(detail).classes("text-xs text-grey-5")
                switches[key] = ui.switch(value=app.storage.browser.get("setting_"+key, default))
        message = ui.label("").classes("text-sm text-green-4")
        def save_settings():
            app.storage.browser["graphics_preset"] = preset.value
            for key, control in switches.items():
                app.storage.browser["setting_"+key] = control.value
            message.set_text("Settings saved in this browser.")
            ui.notify("Settings saved", color="positive")
            ui.navigate.to("/settings")
        with ui.row().classes("gap-3 mt-4"):
            ui.button("SAVE SETTINGS", on_click=save_settings).classes("ds-btn")
            ui.button("RESET TO BALANCED", on_click=lambda: (preset.set_value("balanced"), [switches[k].set_value(v) for k,v in {"embers":True,"mist":True,"scanlines":True,"reduced":False}.items()])).classes("ds-btn-outline")
    ui.label("Recommended for slower devices: LOW POWER + Reduced motion. Decorative effects can be reduced, but exact FPS depends on the device and browser.").classes("ds-note w-full")
    footer()
    live_tools()

@ui.page("/how-to")
def how_to_page():
    shell("/how-to")
    with ui.column().classes("ds-hero w-full"):
        ui.label("QUICK GUIDE").classes("ds-kicker")
        ui.label("HOW TO USE\nTHE HUB").style("font-size:clamp(38px,7vw,68px);line-height:1;white-space:pre-line;font-weight:1000")
        ui.label("A quick guide to the main hub, all 19 worlds, graphics settings, Minecraft and Shadow Hunt.").classes("text-grey-4")
    guide = [
        ("01 // THEMES", "Choose your world", "Open WORLDS and choose from 19 universes, including anime, superheroes, Indian cinema, and the Human Life Speedrun. Your selection is saved in this browser."),
        ("02 // NAVIGATION", "Move around the hub", "Use the navigation links at the top of every page to move between the main hub, worlds, Shadow Hunt, Minecraft, settings and this guide."),
        ("03 // SOUND & EFFECTS", "Customize the atmosphere", "Use the music control to toggle the original ambient sound. Browser audio starts only after you choose to turn it on."),
        ("04 // PROFILES", "Explore your identities", "The main hub includes a section for your gaming, anime and project identities. Add public profile links when they are ready; never share passwords."),
        ("05 // SHADOW HUNT", "Play the mini-game", "Enter a nickname, start the round, then click the glowing shadow orb as quickly as you can. You have 30 seconds. Scores can be added to the shared leaderboard when its database is connected."),
        ("06 // GRAPHICS", "Choose your performance level", "Open Graphics & Settings to select Low Power, Balanced or High Visuals and adjust individual effects."),
    ]
    with ui.grid(columns=2).classes("w-full gap-4"):
        for number, title, desc in guide:
            with ui.card().classes("ds-card"):
                ui.label(number).classes("ds-eyebrow")
                ui.label(title).classes("font-black text-lg")
                ui.label(desc).classes("text-grey-4 text-sm")
    footer()
    live_tools()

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
