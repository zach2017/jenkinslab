package dev.lab;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class NetworkFileTest {
    @Test void parsesLiteralValues() throws Exception {
        assertEquals("x=y", NetworkFile.parse("# example\r\nLAB_TEST=x=y\r\n").get("LAB_TEST"));
    }

    @Test void rejectsUnsafeEntries() {
        for (String bad : new String[]{"", "PATH=/bin", "LAB_X=$(id)", "LAB_X=a\nLAB_X=b", "LAB_X", "LAB_X="}) {
            assertThrows(IOException.class, () -> NetworkFile.parse(bad));
        }
        for (String bad : new String[]{"file:///etc/passwd", "http://other/a", "https://u:p@host/a", ""}) {
            assertThrows(IOException.class, () -> new NetworkFile().read(bad));
        }
    }

    @Test void checksResponseAndCachesOnlySuccess() throws Exception {
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", exchange -> {
            String path = exchange.getRequestURI().getPath();
            byte[] data = (path.equals("/big") ? "x".repeat(17000) : "LAB_STAGE=test")
                    .getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Location", "/ok");
            exchange.sendResponseHeaders(path.equals("/redirect") ? 302 : 200, data.length);
            try (var stream = exchange.getResponseBody()) { stream.write(data); }
        });
        server.start();
        String base = "http://127.0.0.1:" + server.getAddress().getPort();
        var source = new NetworkFile();
        try {
            assertThrows(IOException.class, () -> source.read(base + "/redirect"));
            assertThrows(IOException.class, () -> source.read(base + "/big"));
            assertEquals("test", source.read(base + "/ok").get("LAB_STAGE"));
        } finally {
            server.stop(0);
        }
        assertEquals("test", source.read(base + "/ok").get("LAB_STAGE"));
    }
}
