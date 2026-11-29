from __future__ import annotations

import os
import re
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parent
LEGACY = ROOT / "frontend" / "public" / "legacy"
ART = ROOT / "frontend" / "public" / "art"

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

PAGES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/anime-worlds.html": "anime-worlds.html",
    "/shadow-hunt.html": "shadow-hunt.html",
    "/minecraft.html": "minecraft.html",
    "/settings.html": "settings.html",
    "/how-to.html": "how-to.html",
}


def database_url() -> str | None:
    value = os.getenv("DATABASE_URL", "").strip()
    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://"):]
    return value or None


def db_connection():
    url = database_url()
    if not url:
        raise RuntimeError("DATABASE_URL is not configured")
    return psycopg.connect(url, connect_timeout=8, sslmode="require")


def ensure_leaderboard_table() -> None:
    with db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS global_leaderboard (
                id BIGSERIAL PRIMARY KEY,
                player_name VARCHAR(18) NOT NULL,
                game VARCHAR(32) NOT NULL,
                score INTEGER NOT NULL DEFAULT 0,
                xp INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS global_leaderboard_created_idx "
            "ON global_leaderboard (created_at DESC)"
        )


@app.get("/health")
def health():
    return jsonify({"ok": True, "service": "dragonslayerthe1st-python"})


@app.get("/api/leaderboard")
def get_leaderboard():
    try:
        ensure_leaderboard_table()
        game = request.args.get("game", "").strip()
        with db_connection() as conn:
            if game == "shadow-hunt":
                rows = conn.execute(
                    """SELECT player_name, game, score, xp, created_at
                       FROM global_leaderboard
                       WHERE game = %s
                       ORDER BY created_at DESC LIMIT 1000""",
                    (game,),
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT player_name, game, score, xp, created_at
                       FROM global_leaderboard
                       ORDER BY created_at DESC LIMIT 1000"""
                ).fetchall()
        return jsonify([
            {
                "player_name": row[0],
                "game": row[1],
                "score": row[2],
                "xp": row[3],
                "created_at": row[4].isoformat() if row[4] else None,
            }
            for row in rows
        ])
    except Exception:
        app.logger.exception("Could not load global leaderboard")
        return jsonify({"error": "Leaderboard temporarily unavailable"}), 503


@app.post("/api/leaderboard")
def submit_leaderboard_score():
    payload = request.get_json(silent=True) or {}
    name = re.sub(r"\s+", " ", str(payload.get("name", "")).strip())[:18]
    game = str(payload.get("game", "shadow-hunt")).strip()[:32]
    try:
        score = int(payload.get("score", 0))
        xp = int(payload.get("xp", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Score and XP must be whole numbers"}), 400

    if not name:
        return jsonify({"error": "Enter a nickname"}), 400
    if score < 0 or score > 999 or xp < 0 or xp > 10015:
        return jsonify({"error": "Score is outside the allowed range"}), 400
    if not game:
        return jsonify({"error": "Game is required"}), 400

    try:
        ensure_leaderboard_table()
        with db_connection() as conn:
            conn.execute(
                """INSERT INTO global_leaderboard
                   (player_name, game, score, xp)
                   VALUES (%s, %s, %s, %s)""",
                (name, game, score, xp),
            )
        return jsonify({"ok": True}), 201
    except Exception:
        app.logger.exception("Could not save global leaderboard score")
        return jsonify({"error": "Score could not be saved right now"}), 503


@app.get("/")
@app.get("/index.html")
def home():
    return send_from_directory(LEGACY, "index.html")


@app.get("/<path:filename>")
def legacy_files(filename: str):
    # The six original pages and their CSS/JS/audio support files are served
    # unchanged from the legacy directory. Flask handles the website routes.
    candidate = (LEGACY / filename).resolve()
    if candidate.is_file() and candidate.is_relative_to(LEGACY.resolve()):
        return send_from_directory(LEGACY, filename)

    art_candidate = (ART / filename.removeprefix("art/")).resolve()
    if filename.startswith("art/") and art_candidate.is_file() and art_candidate.is_relative_to(ART.resolve()):
        return send_from_directory(ART, filename.removeprefix("art/"))

    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
