CREATE TABLE IF NOT EXISTS global_leaderboard (
    id BIGSERIAL PRIMARY KEY,
    player_name VARCHAR(18) NOT NULL,
    game VARCHAR(32) NOT NULL,
    score INTEGER NOT NULL DEFAULT 0,
    xp INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS global_leaderboard_created_idx
    ON global_leaderboard(created_at DESC);
