package dev.lab;

import hudson.EnvVars;
import hudson.Extension;
import hudson.model.EnvironmentContributor;
import hudson.model.Run;
import hudson.model.TaskListener;
import java.io.IOException;

@Extension
public final class NetworkEnvironment extends EnvironmentContributor {
    private final NetworkFile source = new NetworkFile();

    @Override
    @SuppressWarnings("rawtypes")
    public void buildEnvironmentFor(Run run, EnvVars env, TaskListener listener) throws IOException {
        env.putAll(source.read(System.getProperty("lab.env.url", "")));
    }
}
