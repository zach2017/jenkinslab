package dev.lab;

import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class EnvAppTest {
    @Test void readsLatestFile(@TempDir Path dir) throws Exception {
        Path file = dir.resolve("jobs.env");
        var app = new EnvApp(file.toString());
        for (String value : new String[]{"LAB_STAGE=dev", "LAB_STAGE=test"}) {
            Files.writeString(file, value);
            assertArrayEquals(Files.readAllBytes(file), app.download().getBody());
        }
        Files.writeString(file, "a".repeat(16385));
        assertEquals(503, app.download().getStatusCode().value());
    }

    @Test @EnabledIfEnvironmentVariable(named="CHECK_JOB_ENV", matches="true")
    void javaTestWorkerInheritsDefaults() {
        for (String key : new String[]{"LAB_TEAM", "LAB_STAGE", "LAB_REVISION"}) {
            assertFalse(System.getenv().getOrDefault(key, "").isBlank(), key);
        }
    }
}
