package com.dragonslayer.leaderboard;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class LeaderboardService {
    private final JdbcTemplate jdbc;

    public LeaderboardService(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void saveScore(String name, String game, int score, int xp) {
        if (!"shadow-hunt".equals(game)) {
            throw new IllegalArgumentException("Unsupported game.");
        }
        jdbc.update(
                "INSERT INTO global_leaderboard(player_name, game, score, xp) VALUES (?, ?, ?, ?)",
                name, game, score, xp
        );
    }

    public List<LeaderboardController.LeaderboardEntry> getScores(boolean shadowHuntOnly) {
        String sql = shadowHuntOnly
                ? """
                  SELECT MIN(player_name) AS player_name, 'shadow-hunt' AS game,
                         SUM(xp)::int AS xp, MAX(score)::int AS score, MAX(created_at) AS created_at
                  FROM global_leaderboard
                  WHERE game = 'shadow-hunt'
                  GROUP BY LOWER(player_name)
                  ORDER BY MAX(score) DESC, SUM(xp) DESC
                  LIMIT 100
                  """
                : """
                  SELECT MIN(player_name) AS player_name, 'all' AS game,
                         SUM(xp)::int AS xp, MAX(score)::int AS score, MAX(created_at) AS created_at
                  FROM global_leaderboard
                  GROUP BY LOWER(player_name)
                  ORDER BY SUM(xp) DESC, MAX(score) DESC
                  LIMIT 100
                  """;
        return jdbc.query(sql, (rs, row) -> new LeaderboardController.LeaderboardEntry(
                rs.getString("player_name"),
                rs.getString("game"),
                rs.getInt("xp"),
                rs.getInt("score"),
                rs.getObject("created_at", java.time.OffsetDateTime.class)
        ));
    }
}
