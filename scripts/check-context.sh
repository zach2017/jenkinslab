#!/usr/bin/env bash
# Run from anywhere, even before installing Docker.
set -euo pipefail
cd "$(dirname "$0")/.."
missing=0
for path in Dockerfile Dockerfile.dockerignore compose.yaml Jenkinsfile \
    image/Jenkinsfile image/build.py image/source.py image/context/Dockerfile \
    image/context/hello.txt controller/init.groovy controller/pipeline.groovy \
    agent/start.sh chart/jobs.env app/build.gradle app/settings.gradle \
    app/src/main/java/dev/lab/EnvApp.java plugin/pom.xml \
    plugin/src/main/resources/index.jelly \
    plugin/src/main/java/dev/lab/{NetworkEnvironment,NetworkFile,RequireNetworkEnv}.java
do
    if [[ ! -f "$path" || ! -s "$path" || ! -r "$path" ]]; then
        printf 'Missing, empty or unreadable build input: %s\n' "$path" >&2
        missing=1
    fi
done
if (( missing )); then
    printf 'Build directory: %s\n' "$PWD" >&2
    if [[ ! -s image/Jenkinsfile && -s Image.Jenkinsfile ]]; then
        echo 'Found the standalone Pipeline. Restore it with mkdir -p image && cp -n Image.Jenkinsfile image/Jenkinsfile' >&2
    fi
    echo 'Restore missing files from the lab folder of the complete ZIP. Keep the root Jenkinsfile separate.' >&2
    exit 1
fi
if ! grep -Fxq '!image/Jenkinsfile' Dockerfile.dockerignore; then
    echo 'Review Dockerfile.dockerignore. The packaged !image/Jenkinsfile rule is missing.' >&2
    exit 1
fi
printf 'Build inputs present in %s\n' "$PWD"
