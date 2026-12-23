# Controller and workers

The Dockerfile has separate build targets. Maven packages network-env.hpi and runs the plugin tests. The controller copies that file into the reference plugins directory as a JPI and installs the Jenkins Gradle, Git and Pipeline plugins. The application stage uses Gradle to build the Spring Boot JAR, then copies just the JAR into a Java runtime.

| Image | Role | Where to look |
| --- | --- | --- |
| env-jenkins:lab | Controller with zero executors | controller/init.groovy |
| env-app:lab | Spring file server | app/src/main/java/dev/lab/EnvApp.java |
| env-java:lab | Java 21, Gradle, sample source and cached dependencies | Dockerfile tested and java stages |
| env-builder:lab | Rootless Dockerfile builder accessed through a shared Unix socket | Dockerfile builder stage |
| python:lab | Same Java worker plus Python 3, python and venv | Dockerfile python stage |

The local python:lab tag is built from this project. It includes Java because [Jenkins Remoting](https://www.jenkins.io/doc/book/using/using-agents/) uses Java even for a Python job. The Gradle plugin integrates Gradle with Jenkins. The agent image provides the Gradle executable. The example calls it directly and runs offline against dependencies cached when building the image.

## First start and reconnect

The startup hook reads the password file, creates admin if missing, disables signup and anonymous read access, sets the controller executor count to zero and disables the inbound TCP port. All authenticated users have full control in this one-user lab. Do not add untrusted accounts. Restarting reasserts this configuration. A new password file does not change an existing Jenkins account.

The hook registers java-worker and python-worker with one executor each. Each agent reads its own connection secret from a separate read-only mount and connects over WebSocket on the internal HTTP port. The controller writes each key atomically. The agents never mount Jenkins home, the Docker socket or the admin file. Jobs running under the worker account can read that worker's key and cached files. Use trusted jobs only. Move to ephemeral isolated workers, scoped permissions and TLS before sharing.

## Try your own build

Create a Freestyle project. Choose Restrict where this project can be run and enter java, gradle or python. Add an Execute shell step.

```sh
set -eu
printf 'Team %s is building for %s\n' "$LAB_TEAM" "$LAB_STAGE"
```

Unlabelled jobs can run on either worker. Use the python label for Python-specific jobs. For a Pipeline, create a Pipeline job and paste the supplied Jenkinsfile as a Pipeline script. It selects a different worker for each stage. The two original verification jobs use Freestyle so they test core environment injection independently of Pipeline syntax.

The startup hook only creates missing Freestyle jobs. The managed verify-network-pipeline job refreshes its Jenkinsfile at restart. See [reusing the plugin](pipeline.md) for details. If you edit the hook's job definitions later, remove just the old sample jobs in Jenkins and restart to recreate them. The included prebuilt HPI is for inspection or a separate lab controller. Set the JVM property before installing it. With no URL the plugin will fail environment lookups.
