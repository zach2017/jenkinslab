package dev.lab;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.http.CacheControl;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
@RestController
public class EnvApp {
    private final Path file;

    public EnvApp(@Value("${jobs.file:/config/jobs.env}") String filename) {
        this.file = Path.of(filename);
    }

    public static void main(String[] args) {
        SpringApplication.run(EnvApp.class, args);
    }

    @GetMapping(value = "/jobs.env", produces = "text/plain")
    public ResponseEntity<byte[]> download() throws IOException {
        try (var stream = Files.newInputStream(file)) {
            byte[] data = stream.readNBytes(16385);
            if (data.length == 0 || data.length > 16384) return ResponseEntity.status(503).build();
            return ResponseEntity.ok().cacheControl(CacheControl.noStore()).body(data);
        }
    }
}
