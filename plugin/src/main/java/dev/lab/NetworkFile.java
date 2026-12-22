package dev.lab;

import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URI;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.TimeUnit;

final class NetworkFile {
    private static final int LIMIT = 16384;
    private String previous;
    private Map<String, String> snapshot;
    private long loaded;

    synchronized Map<String, String> read(String address) throws IOException {
        if (address.equals(previous) && System.nanoTime() - loaded < TimeUnit.SECONDS.toNanos(30)) {
            return snapshot;
        }
        URI uri;
        try {
            uri = URI.create(address);
        } catch (IllegalArgumentException error) {
            throw new IOException("Malformed lab.env.url");
        }
        boolean local = "http".equals(uri.getScheme()) && ("env-app".equals(uri.getHost())
                || "127.0.0.1".equals(uri.getHost()));
        if ((!local && !"https".equals(uri.getScheme())) || uri.getHost() == null
                || uri.getUserInfo() != null || uri.getFragment() != null || uri.getQuery() != null) {
            throw new IOException("Expected an HTTPS file URL or the internal lab service");
        }
        HttpURLConnection connection = (HttpURLConnection) uri.toURL().openConnection();
        connection.setConnectTimeout(2500);
        connection.setReadTimeout(3000);
        connection.setInstanceFollowRedirects(false);
        connection.setUseCaches(false);
        try {
            if (connection.getResponseCode() != 200) {
                throw new IOException("Environment service returned HTTP " + connection.getResponseCode());
            }
            try (var input = connection.getInputStream()) {
                byte[] bytes = input.readNBytes(LIMIT + 1);
                if (bytes.length > LIMIT) throw new IOException("Environment file exceeds 16 KiB");
                snapshot = parse(StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString());
                previous = address;
                loaded = System.nanoTime();
                return snapshot;
            }
        } finally {
            connection.disconnect();
        }
    }

    static Map<String, String> parse(String content) throws IOException {
        var result = new HashMap<String, String>();
        int number = 0;
        for (String line : content.split("\\r?\\n")) {
            number++;
            if (line.isBlank() || line.stripLeading().startsWith("#")) continue;
            String[] pair = line.split("=", 2);
            if (pair.length != 2 || !pair[0].matches("LAB_[A-Z][A-Z0-9_]{0,59}")
                    || !pair[1].matches("[a-zA-Z0-9_./:@,= +%-]{1,512}")
                    || result.putIfAbsent(pair[0], pair[1]) != null || result.size() > 64) {
                throw new IOException("Invalid or duplicate environment entry at line " + number);
            }
        }
        if (result.isEmpty()) throw new IOException("Empty environment file");
        return Map.copyOf(result);
    }
}
