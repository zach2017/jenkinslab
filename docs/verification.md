# Verification record

## Image job update

- Four Python tests checked source selection, repository file restrictions, build arguments and archive metadata rejection. Compose validation, Helm rendering and strict schema validation of all ten Kubernetes resources passed.
- Local Jenkins loaded the image job and ran it on a real Python agent against the Spring endpoint. A second run used Pipeline from SCM and a local Git server. The checkout changed only LAB_IMAGE_VERSION from 1.0.0 to 2.0.0. Jenkins archived artifacts and the verifier checked the downloaded SHA-256.
- Both runs used a buildctl test double that checked the arguments and supplied a synthetic archive. The environment denied Unix socket creation and had no Docker daemon. A real image build, container startup and execution, and a live external GitHub source were not verified. No test archive is shipped.

## Previous plugin verification

- Maven 3.9.9 and JDK 21 built the plugin from a clean target. Three network file tests, three required-variable tests and five Jenkins-generated checks passed. The copy in dist is the tested artifact. From dist, run `shasum -a 256 -c SHA256SUMS` to verify it.
- Gradle 8.14.3 built the Spring Boot executable JAR and ran the file test. The job environment test activates inside the Java verification job and Pipeline. Both application tests then passed with zero skips.
- A local Jenkins 2.504.3 WAR loaded the Maven HPI, initialized the admin account and registered two Remoting workers. Spring Boot served chart/jobs.env. Both agents connected over WebSocket. The supplied Python verifier authenticated, obtained a CSRF crumb, followed three queue entries, checked both Freestyle jobs and verified the plugin step in each stage of the sandboxed Declarative Pipeline. A separate scripted Pipeline requested LAB_ABSENT and failed before its next command.
- In the initial release, Docker Compose 2.39.4 accepted compose.yaml. Helm 3.18.6 linted and rendered the chart. Kubeconform checked all ten rendered resources against strict Kubernetes 1.32.0 schemas. Shell scripts passed syntax checks.

Observed results from the packaged plugin run

```text
/job/verify-java/1 PASS java-worker
/job/verify-python/1 PASS python-worker
/job/verify-network-pipeline/1 PASS requireNetworkEnv on both workers
PASS missing variable stopped job
ENV_OK java-worker platform development one
ENV_OK python-worker platform development one
```

## Scope

The process-level test used loopback addresses and temporary worker and project paths. It used network-env 1.1.0 with Freestyle and Pipeline jobs, the local JDK, Gradle and Python. The Docker daemon was unavailable. Image builds, container plugin resolution, volume ownership, actual Compose startup, kind deployment, Helmfile sync and teardown remain unverified. The controller image resolves Jenkins LTS at build time, so its core can differ from the test WAR.

On a Docker workstation, run scripts/setup.sh for the full kind test or scripts/compose-up.sh for the Compose test. Both invoke the same queue and output verifier. Keep job files free of secrets.
