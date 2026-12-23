# Jenkins environment lab

A single network file supplies job defaults to a Java 21 worker and a Python worker. Imagine a school posting the day's schedule in one place. Spring Boot serves the schedule, the Jenkins plugin reads it, and each classroom gets a copy. No job needs to download or source the file.

The main deployment runs in a single-node kind cluster inside Docker. Docker Compose can run the same four images directly. Pick one mode at a time if you want to use port 8080.

## Use the plugin in another job

Add `requireNetworkEnv 'LAB_TEAM, LAB_STAGE'` inside a stage with an agent. All builds still inherit the defaults automatically. See [Pipeline examples and upgrade steps](docs/pipeline.md).

## Start with kind

Use a trusted local workstation with Bash, Docker running Linux containers, Docker Compose v2, kind, kubectl, Helm 3, Python 3, curl and OpenSSL. On Windows use WSL2 with Docker integration. Allow roughly 6–8 GB of Docker memory and internet access for the first build. No host JDK is needed for the Docker path.

From the extracted lab folder run

```bash
chmod +x scripts/*.sh
./scripts/setup.sh
./scripts/06-open.sh
```

Setup builds and tests the images, creates the cluster, loads the images into kind, installs the chart and runs two Freestyle jobs and one Pipeline. The last command keeps a local port-forward open. Visit [Jenkins](http://127.0.0.1:8080), sign in as **admin** and read the generated password in a second terminal with `cat .local/admin`. Stop forwarding with Ctrl+C. The cluster stays up.

A successful test prints the two Freestyle job paths with their build numbers, followed by `PASS java-worker` and `PASS python-worker`. Look under each job's Console Output for a line like `ENV_OK java-worker platform development one`. The Pipeline check also prints `PASS requireNetworkEnv on both workers`. Only use public job defaults. These three values appear in build logs.

## Run individual phases

| Script in scripts/ | Purpose |
| --- | --- |
| 00-check.sh | Check tools, Docker, Compose and Helm rendering |
| unit.sh | Build just the two test stages. Pass local for Maven 3.9.9, Gradle 8.14.3 and JDK 21 on the host |
| 01-build.sh | Build all four images and run unit tests during the build |
| 02-cluster.sh | Create env-lab and its private kubeconfig or reuse this folder's cluster |
| 03-load.sh | Copy images into the kind node without a registry |
| 04-deploy.sh | Create the namespace and admin Secret, then install or upgrade the Helm release |
| 05-test.sh kind | Temporarily forward port 18080 and verify all three jobs |
| 06-open.sh | Forward Jenkins to local port 8080 |
| 07-status.sh | Inspect pods, claims, events and recent logs |
| 08-uninstall.sh --delete-data | Remove the release, controller data claims and admin Secret. Keep kind |
| 09-destroy.sh --delete-data | Delete the dedicated cluster including all its workloads and data |

The final two steps are alternatives. To remove everything in kind run `./scripts/09-destroy.sh --delete-data`. Docker images and the local password stay on disk. Keep the password while either deployment still uses it.

## Run with Docker Compose

```bash
./scripts/00-check.sh compose
./scripts/compose-up.sh
# Visit http://127.0.0.1:8080 with the same login instructions.
./scripts/05-test.sh compose
./scripts/compose-down.sh
```

Compose keeps Jenkins data in named volumes. To remove those volumes run `./scripts/compose-down.sh --delete-data`. After both environments have been destroyed, remove the saved password with `rm -f .local/admin` if you want a new one.

## Change the file

Edit `chart/jobs.env`. For example, set LAB_REVISION to two. Keep the three sample keys for the included tests. Run these commands for kind.

```bash
./scripts/04-deploy.sh
./scripts/05-test.sh kind
```

For Compose, recreate the containers to refresh bind mounts and clear the controller cache. Run `./scripts/compose-down.sh` then `./scripts/compose-up.sh`.

For a network file you already host, replace the example address with a trusted HTTPS endpoint reachable **from Jenkins**. Put a local copy of the expected three public values in a file so the verifier can compare results.

```bash
EXPECTED=./expected.env ./scripts/setup.sh https://config.example.org/ci/jobs.env
# For an existing kind deployment
./scripts/04-deploy.sh https://config.example.org/ci/jobs.env
EXPECTED=./expected.env ./scripts/05-test.sh kind
# For Compose
EXPECTED=./expected.env ./scripts/compose-up.sh https://config.example.org/ci/jobs.env
```

Pass the address again on each redeploy or export ENV_URL. Omitting both restores the bundled service. The address is the controller JVM argument `-Dlab.env.url=...`. It is never a build parameter.

## Component guides

- [Spring app and plugin](docs/environment.md) covers file rules, cache, errors and tests.
- [Controller and workers](docs/jenkins.md) covers images, plugins, credentials and example jobs.
- [Cluster and operations](docs/operations.md) covers Helm, storage, updates and troubleshooting.
- [Verification record](docs/verification.md) describes the checks performed before packaging.
