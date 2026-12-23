# syntax=docker/dockerfile:1
FROM maven:3.9.9-eclipse-temurin-21 AS plugin
WORKDIR /build
COPY plugin/ .
RUN mvn -B -ntp clean package && test -s target/network-env.hpi

FROM jenkins/jenkins:lts-jdk21 AS controller
USER root
RUN mkdir -p /pair/java /pair/python && chown -R 1000:1000 /pair
USER jenkins
RUN jenkins-plugin-cli --plugins gradle workflow-aggregator git
COPY --from=plugin --chown=1000:1000 /build/target/network-env.hpi /usr/share/jenkins/ref/plugins/network-env.jpi.override
COPY --chown=1000:1000 controller/init.groovy /usr/share/jenkins/ref/init.groovy.d/10-lab.groovy.override
COPY --chown=1000:1000 Jenkinsfile /opt/lab/Jenkinsfile
COPY --chown=1000:1000 image/Jenkinsfile /opt/lab/Image.Jenkinsfile
COPY --chown=1000:1000 controller/pipeline.groovy /usr/share/jenkins/ref/init.groovy.d/20-pipeline.groovy.override
ENV ADMIN_FILE=/run/secrets/admin PAIR_ROOT=/pair

FROM gradle:8.14.3-jdk21 AS tested
USER root
RUN mkdir -p /opt/sample /opt/cache /home/jenkins/agent /pair && chown -R 1000:1000 /opt/sample /opt/cache /home/jenkins /pair
USER gradle
ENV GRADLE_USER_HOME=/opt/cache
WORKDIR /opt/sample
COPY --chown=1000:1000 app/ .
RUN gradle --no-daemon test bootJar && gradle --offline --no-daemon test --rerun-tasks

FROM eclipse-temurin:21-jre AS app
COPY --from=tested /opt/sample/build/libs/service.jar /service.jar
USER 1000:1000
ENTRYPOINT ["java","-jar","/service.jar"]

FROM jenkins/inbound-agent:jdk21 AS inbound
FROM tested AS java
COPY --from=inbound /usr/share/jenkins/agent.jar /opt/agent.jar
COPY --chmod=755 agent/start.sh /opt/start.sh
WORKDIR /home/jenkins/agent
ENTRYPOINT ["/opt/start.sh"]

FROM moby/buildkit:v0.24.0-rootless AS builder
USER root
RUN mkdir -p /lab-socket && chown 1000:1000 /lab-socket
USER 1000:1000

FROM java AS python
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3 git python3-venv python-is-python3 && rm -rf /var/lib/apt/lists/*
USER gradle
COPY --from=builder /usr/bin/buildctl /usr/local/bin/buildctl
COPY image/ /opt/lab-image/
ENV BUILDKIT_HOST=unix:///lab-socket/buildkitd.sock
