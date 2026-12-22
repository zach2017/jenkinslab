# Verification record

## Passed before packaging

- Maven 3.9.9 and JDK 21 built the plugin from a clean target. Three network file tests and four Jenkins-generated checks passed. The copy in dist is the tested artifact. From dist, run `shasum -a 256 -c SHA256SUMS` to verify it.
- Gradle 8.14.3 built the Spring Boot executable JAR and ran the file test. The job environment test activates only inside the Java verification job. Both application tests then passed with zero skips.
- A local Jenkins 2.504.3 WAR loaded the Maven HPI, initialized the admin account and registered two Remoting workers. Spring Boot served chart/jobs.env. Both agents connected over WebSocket. The supplied Python verifier authenticated, obtained a CSRF crumb, followed both queue entries and checked the exact output of both jobs.
- Docker Compose 2.39.4 accepted compose.yaml. Helm 3.18.6 linted and rendered the chart. Kubeconform checked all ten rendered resources against strict Kubernetes 1.32.0 schemas. Shell scripts passed syntax checks.

Observed results from the packaged plugin run

```text
/job/verify-java/1 PASS java-worker
/job/verify-python/1 PASS python-worker
ENV_OK java-worker platform development one
ENV_OK python-worker platform development one
```

## Scope

The process-level test used loopback addresses and temporary worker and project paths. It used Jenkins core Freestyle jobs with the custom plugin, the local JDK, Gradle and Python. The Docker daemon was unavailable. Image builds, installation of the extra Gradle and Pipeline plugins, the optional Jenkinsfile, volume ownership, actual Compose startup, kind deployment, Helmfile sync and teardown remain unverified. The controller image resolves Jenkins LTS at build time, so its core can differ from the test WAR.

On a Docker workstation, run scripts/setup.sh for the full kind test or scripts/compose-up.sh for the Compose test. Both invoke the same queue and output verifier. Keep job files free of secrets.
