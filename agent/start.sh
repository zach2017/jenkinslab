#!/bin/sh
set -eu
until test -s /pair/secret; do sleep 2; done
exec java -jar /opt/agent.jar -url http://jenkins:8080/ -webSocket \
  -name "$WORKER" -secret @/pair/secret -workDir /home/jenkins/agent
