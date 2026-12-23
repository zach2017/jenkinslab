package dev.lab;

import hudson.AbortException;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RequireNetworkEnvTest {
    @Test void acceptsJobSpecificLists() throws Exception {
        var vars = Map.of("LAB_TEAM", "alpha", "LAB_STAGE", "dev");
        RequireNetworkEnv.check("LAB_TEAM, LAB_STAGE", vars);
        RequireNetworkEnv.check("LAB_STAGE", vars);
    }

    @Test void failsWithoutLeakingValues() {
        var vars = Map.of("LAB_TEAM", "private-value", "LAB_STAGE", " ");
        for (String key : new String[]{"LAB_STAGE", "LAB_MISSING"}) {
            var error = assertThrows(AbortException.class,
                    () -> RequireNetworkEnv.check("LAB_TEAM," + key, vars));
            assertTrue(error.getMessage().contains(key));
            assertFalse(error.getMessage().contains("private-value"));
        }
    }

    @Test void rejectsInvalidRequests() {
        for (String keys : new String[]{null, "", "PATH", "LAB_TEAM,", "LAB_X=hello", "LAB_lower"}) {
            assertThrows(AbortException.class, () -> RequireNetworkEnv.check(keys, Map.of("LAB_TEAM", "a")));
        }
    }
}
