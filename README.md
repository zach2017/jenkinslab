# Jenkins environment lab


A single network file supplies job defaults to a Java 21 worker and a Python worker. Imagine a school posting the day's schedule in one place. Spring Boot serves the schedule, the Jenkins plugin reads it, and each classroom gets a copy. No job needs to download or source the file.

The main deployment runs in a single-node kind cluster inside Docker. Docker Compose can run the same five images directly. Pick one mode at a time if you want to use port 8080.

## Build a Docker image in Jenkins

Open **build-docker-image** and run the job with the default blank parameter. It uses the shared settings in chart/jobs.env and the Dockerfile in image/context. The default output is **lab/hello:1.0.0**, based on **docker.io/library/alpine:3.22**. The job archives image.tar, SHA256SUMS and image.json. It does not publish an image.

For an existing kind installation, merge the updated files into the original lab folder, preserve .local and run scripts/setup.sh again with your chosen source. For Compose run scripts/compose-up.sh. Rebuilding is required to install the new worker tools and job definition. The builder needs unprivileged user namespaces and access to Docker Hub. See the [image job guide](docs/image-job.md) for the security settings, repository options and download instructions.

## Use the plugin in another job

Add `requireNetworkEnv 'LAB_TEAM, LAB_STAGE'` inside a stage with an agent. All builds still inherit the defaults automatically. See [Pipeline examples and upgrade steps](docs/pipeline.md).

## Fix a missing image/Jenkinsfile on macOS

Run `bash scripts/check-context.sh` from the extracted lab folder. Keep the root Jenkinsfile and image/Jenkinsfile separate. The first verifies the workers. The second builds an image. The standalone Image.Jenkinsfile download belongs at image/Jenkinsfile in this project.

If upgrading an old folder, copy the full image directory and Dockerfile.dockerignore from this release beside Dockerfile. Preserve your existing .local folder. The visible Dockerfile.dockerignore defines the inputs for this Dockerfile even when an older hidden .dockerignore remains. Review any custom exclusions before building. Then run `chmod +x scripts/*.sh` and `./scripts/compose-up.sh`. Clearing the Docker cache will not restore missing source files.

## Start with kind

Use a trusted local workstation with Bash, Docker running Linux containers, Docker Compose v2, kind, kubectl, Helm 3, Kubernetes 1.30 or newer, Python 3.9+, curl and OpenSSL. On Windows use WSL2 with Docker integration. Allow roughly 6–8 GB of Docker memory and internet access for the first build. No host JDK is needed for the Docker path.

From the extracted lab folder run

```bash
chmod +x scripts/*.sh
./scripts/setup.sh
./scripts/06-open.sh
```

Setup builds and tests the images, creates the cluster, loads the images into kind, installs the chart and runs two Freestyle jobs and two Pipelines. The last command keeps a local port-forward open. Visit [Jenkins](http://127.0.0.1:8080), sign in as **admin** and read the generated password in a second terminal with `cat .local/admin`. Stop forwarding with Ctrl+C. The cluster stays up.

A successful test prints the two Freestyle job paths with their build numbers, followed by `PASS java-worker` and `PASS python-worker`. Look under each job's Console Output for a line like `ENV_OK java-worker platform development one`. The Pipeline check also prints `PASS requireNetworkEnv on both workers`. Only use public job defaults. These three values appear in build logs.

## Run individual phases

| Script in scripts/ | Purpose |
| --- | --- |
| 00-check.sh | Check tools, Docker, Compose and Helm rendering |
| unit.sh | Build just the two test stages. Pass local for Maven 3.9.9, Gradle 8.14.3 and JDK 21 on the host |
| 01-build.sh | Build all five images and run unit tests during the build |
| 02-cluster.sh | Create env-lab and its private kubeconfig or reuse this folder's cluster |
| 03-load.sh | Copy images into the kind node without a registry |
| 04-deploy.sh | Create the namespace and admin Secret, then install or upgrade the Helm release |
| 05-test.sh kind | Temporarily forward port 18080 and verify all four jobs |
| build-image.sh kind | Trigger only the Dockerfile job and verify the archive. Use compose for Compose |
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

Edit `chart/jobs.env`. For example, set LAB_REVISION to two. Keep all seven sample keys for the included tests. Run these commands for kind.

```bash
./scripts/04-deploy.sh
./scripts/05-test.sh kind
```

For Compose, recreate the containers to refresh bind mounts and clear the controller cache. Run `./scripts/compose-down.sh` then `./scripts/compose-up.sh`.

Choose one source when deploying. Replace the example addresses with your own. The same argument works with scripts/setup.sh, scripts/04-deploy.sh and scripts/compose-up.sh.

```bash
# HTTPS endpoint serving the raw file
./scripts/04-deploy.sh https://config.example.org/ci/jobs.env

# Public GitHub repository, branch or commit, then path
./scripts/04-deploy.sh github:OWNER/REPO/main/ci/jobs.env

# Snapshot of a file in this checkout
./scripts/04-deploy.sh repo:chart/jobs.env
```

Pass the source again on redeploy or export ENV_URL. Omitting both restores the bundled service. For another checkout, set JOB_REPO_ROOT to its root before using repo:. To read directly from an individual job's current commit, use [Pipeline from SCM](docs/image-job.md). The global source remains shared by other jobs.

Run scripts/05-test.sh kind after redeploying. The verifier compares a local file or snapshot directly. For a remote file it checks that the workers agree and that the image archive checksum matches. Supply EXPECTED=./expected.env to compare all seven remote settings against a known local copy.

## Component guides

- [Spring app and plugin](docs/environment.md) covers file rules, cache, errors and tests.
- [Controller and workers](docs/jenkins.md) covers images, plugins, credentials and example jobs.
- [Cluster and operations](docs/operations.md) covers Helm, storage, updates and troubleshooting.
- [Verification record](docs/verification.md) describes the checks performed before packaging.
