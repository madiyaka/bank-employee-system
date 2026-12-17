package kz.nku.bank.config;

import java.io.IOException;
import java.io.InputStream;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

/**
 * Reads settings from (lowest to highest priority):
 * <ol>
 *   <li>{@code app.properties} on the classpath (defaults, no secrets),</li>
 *   <li>{@code config.properties} in the working directory (your local settings, git-ignored),</li>
 *   <li>environment variables, e.g. {@code PG_PASSWORD} for key {@code pg.password}.</li>
 * </ol>
 */
public final class AppConfig {

    private final Properties props = new Properties();

    private AppConfig() {
    }

    public static AppConfig load() {
        AppConfig config = new AppConfig();
        try (InputStream in = AppConfig.class.getResourceAsStream("/app.properties")) {
            if (in != null) {
                config.props.load(in);
            }
            // Works when started from java-app/ (Maven) and from the project root (IntelliJ)
            for (Path local : new Path[]{Path.of("config.properties"), Path.of("java-app", "config.properties")}) {
                if (Files.exists(local)) {
                    try (Reader reader = Files.newBufferedReader(local)) {
                        config.props.load(reader);
                    }
                    break;
                }
            }
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read configuration", e);
        }
        return config;
    }

    /** Value of a key; an environment variable (pg.password -> PG_PASSWORD) wins over the files. */
    public String get(String key) {
        String env = System.getenv(key.toUpperCase().replace('.', '_'));
        if (env != null && !env.isBlank()) {
            return env;
        }
        return props.getProperty(key, "");
    }
}
