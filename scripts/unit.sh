#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
python3 -m unittest discover -s image
if [[ ${1:-docker} == local ]]; then
  mvn -B -ntp -f plugin/pom.xml clean package
  gradle --no-daemon -p app clean test bootJar
else
  docker build --target plugin .
  docker build --target tested .
fi
