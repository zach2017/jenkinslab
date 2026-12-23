package dev.lab;

import hudson.AbortException;
import hudson.EnvVars;
import hudson.Extension;
import hudson.FilePath;
import hudson.Launcher;
import hudson.model.AbstractProject;
import hudson.model.Run;
import hudson.model.TaskListener;
import hudson.tasks.BuildStepDescriptor;
import hudson.tasks.Builder;
import java.util.Map;
import jenkins.tasks.SimpleBuildStep;
import org.jenkinsci.Symbol;
import org.kohsuke.stapler.DataBoundConstructor;

/** Check the effective job environment without printing its contents. */
public final class RequireNetworkEnv extends Builder implements SimpleBuildStep {
    private final String keys;

    @DataBoundConstructor
    public RequireNetworkEnv(String keys) {
        this.keys = keys;
    }

    public String getKeys() {
        return keys;
    }

    static void check(String keys, Map<String, String> environment) throws AbortException {
        if (keys == null || keys.isBlank() || keys.length() > 8192) {
            throw new AbortException("Specify a comma-separated list of LAB_ variable names");
        }
        for (String token : keys.split(",", -1)) {
            String name = token.strip();
            if (!name.matches("LAB_[A-Z][A-Z0-9_]{0,59}")) {
                throw new AbortException("Expected LAB_ variable names separated by commas");
            }
            String value = environment.get(name);
            if (value == null || value.isBlank()) {
                throw new AbortException("Missing or blank network environment variable: " + name);
            }
        }
    }

    @Override
    public void perform(Run<?, ?> run, FilePath workspace, EnvVars env, Launcher launcher,
                        TaskListener listener) throws AbortException {
        check(keys, env);
        listener.getLogger().println("Required network environment variables are present.");
    }

    @Extension
    @Symbol("requireNetworkEnv")
    public static final class DescriptorImpl extends BuildStepDescriptor<Builder> {
        @Override
        @SuppressWarnings("rawtypes")
        public boolean isApplicable(Class<? extends AbstractProject> type) {
            return true;
        }

        @Override
        public String getDisplayName() {
            return "Require network environment variables";
        }
    }
}
