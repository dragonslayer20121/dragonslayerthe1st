package com.dragonslayer.leaderboard;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.dao.DataAccessException;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/leaderboard")
public class LeaderboardController {
    private final LeaderboardService service;

    public LeaderboardController(LeaderboardService service) {
        this.service = service;
    }

    @GetMapping
    public List<LeaderboardEntry> getLeaderboard(@RequestParam(required = false) String game) {
        return service.getScores("shadow-hunt".equals(game));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> submitScore(@Valid @RequestBody ScoreSubmission submission) {
        String name = submission.name().trim().replaceAll("\\s+", " ");
        if (!"shadow-hunt".equals(submission.game())) {
            throw new InvalidScoreException("Unsupported game.");
        }
        if (name.isBlank()) {
            throw new InvalidScoreException("A nickname is required.");
        }
        int earnedXp = submission.score() * 10 + 25;
        service.saveScore(name, submission.game(), submission.score(), earnedXp);
        return Map.of("ok", true, "xp", earnedXp);
    }

    @ExceptionHandler(InvalidScoreException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String, String> invalidScore(InvalidScoreException exception) {
        return Map.of("detail", exception.getMessage());
    }

    @ExceptionHandler(DataAccessException.class)
    @ResponseStatus(HttpStatus.SERVICE_UNAVAILABLE)
    public Map<String, String> databaseUnavailable() {
        return Map.of("detail", "Leaderboard database is temporarily unavailable.");
    }

    public record ScoreSubmission(
            @NotBlank @Size(max = 18) String name,
            @NotBlank String game,
            @Min(0) @Max(999) int score,
            Integer xp) {}

    public record LeaderboardEntry(
            @JsonProperty("player_name") String playerName,
            String game,
            int xp,
            int score,
            @JsonProperty("created_at") OffsetDateTime createdAt) {}

    @ResponseStatus(HttpStatus.BAD_REQUEST)
    private static class InvalidScoreException extends RuntimeException {
        InvalidScoreException(String message) { super(message); }
    }
}
