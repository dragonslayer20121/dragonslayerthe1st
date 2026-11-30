package com.dragonslayer.config;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;

import javax.sql.DataSource;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;

@Configuration
public class DatabaseConfig {
    @Bean
    DataSource dataSource(Environment env) {
        String jdbcUrl = env.getProperty("JDBC_DATABASE_URL");
        String username = env.getProperty("DB_USERNAME");
        String password = env.getProperty("DB_PASSWORD");

        if (jdbcUrl == null || jdbcUrl.isBlank()) {
            String databaseUrl = env.getProperty("DATABASE_URL");
            if (databaseUrl == null || databaseUrl.isBlank()) {
                jdbcUrl = "jdbc:postgresql://localhost:5432/dragonslayer";
                username = env.getProperty("DB_USERNAME", "postgres");
                password = env.getProperty("DB_PASSWORD", "postgres");
            } else {
                URI uri = URI.create(databaseUrl.replaceFirst("^postgres://", "postgresql://"));
                String[] credentials = uri.getRawUserInfo() == null ? new String[]{"", ""} : uri.getRawUserInfo().split(":", 2);
                username = URLDecoder.decode(credentials[0], StandardCharsets.UTF_8);
                password = credentials.length > 1 ? URLDecoder.decode(credentials[1], StandardCharsets.UTF_8) : "";
                String query = uri.getRawQuery();
                if (query == null || !query.contains("sslmode=")) {
                    query = (query == null || query.isBlank()) ? "sslmode=require" : query + "&sslmode=require";
                }
                jdbcUrl = "jdbc:postgresql://" + uri.getHost() + ":" + (uri.getPort() < 0 ? 5432 : uri.getPort())
                        + uri.getPath() + "?" + query;
            }
        }

        HikariConfig config = new HikariConfig();
        config.setJdbcUrl(jdbcUrl);
        if (username != null && !username.isBlank()) config.setUsername(username);
        if (password != null) config.setPassword(password);
        config.setMaximumPoolSize(5);
        config.setConnectionTimeout(8000);
        config.setPoolName("DragonslayerPostgresPool");
        return new HikariDataSource(config);
    }
}
