# Build and reuse a Docker image

The Python worker runs the image Pipeline. It sends only image/context to BuildKit, which reads the Dockerfile and returns a Docker archive. The context contains a public text file and the Dockerfile. The environment file, Jenkins home, agent key and Git checkout stay out of the build context.

## Four image settings

| Key | Example | Use |
| --- | --- | --- |
| LAB_BASE_IMAGE | docker.io/library/alpine | BASE_IMAGE in FROM |
| LAB_BASE_VERSION | 3.22 | BASE_VERSION after the colon in FROM |
| LAB_IMAGE_REF | lab/hello | Repository name for the output |
| LAB_IMAGE_VERSION | 1.0.0 | Output tag and version label |

Keep LAB_TEAM, LAB_STAGE and LAB_REVISION for the existing examples. Copy chart/jobs.env as your starting point. Use public Docker Hub images with a shell and cat for this demo. Keep tags separate from repository names. The sample accepts simple Docker Hub references and tags, excludes digests and custom registries, and runs as numeric user 65532. Use a different output tag per release. The Jenkins build number identifies each archived copy even if its tag repeats.

## Pick the source

- **Global HTTPS** uses the controller JVM URL property. The endpoint must return the plain UTF-8 file directly with HTTP 200. Redirects, embedded credentials and query strings are rejected.
- **Public GitHub** uses github:OWNER/REPO/REF/path/to/jobs.env. The setup script converts this to a raw.githubusercontent.com HTTPS URL. Use a commit SHA for repeatability. The shorthand assumes a single path segment for the ref. The Java plugin caches successful remote reads for 30 seconds.
- **Global repository snapshot** uses repo:ci/jobs.env relative to the lab folder or JOB_REPO_ROOT. The script validates the checked-out file. Helm receives the snapshot through --set-file. Compose mounts a validated local copy. Spring serves it to the controller. Redeploy after changing that commit. An existing Jenkins checkout can provide this file even for a private repository.

```bash
JOB_REPO_ROOT="$WORKSPACE" ./scripts/04-deploy.sh repo:ci/jobs.env
```

Run deployment commands only in a trusted environment with access to the lab's Docker host and .local directory. The bundled job agents do not have cluster administration access.

## Read a file from the running job's repository

A checkout becomes available after the build starts. To avoid one repository changing other jobs, this mode applies validated overrides within the image-building step only.

1. Commit image/Jenkinsfile and a public-settings file such as ci/jobs.env to your job repository. Keep the controller's global source reachable.
2. Create a new Jenkins Pipeline job and select **Pipeline script from SCM**. Choose Git, set the repository and branch, and select Jenkins credentials for private Git access. Set Script Path to image/Jenkinsfile.
3. Run once to register the parameter. For a repository that should always use its own file, change the default value of REPO_ENV_FILE in the committed Jenkinsfile before the first run.
4. Select **Build with Parameters** and enter ci/jobs.env. Jenkins checks out the job repository. The loader rejects absolute paths, traversal, symlinks, duplicate keys and shell expressions. It never runs the file as a shell script. A file containing only LAB_IMAGE_VERSION=2.0.0 inherits the other three settings from the controller.
5. Leave the parameter empty to use only global values. The managed inline build-docker-image job always expects a blank parameter because it has no SCM. Use a separate SCM job for this mode.

Both modes use the fixed Dockerfile and build script installed in the worker image. To change them, update image/context or image/build.py and rebuild the worker. For an unrelated Jenkins instance, install the same network-env plugin, Git and Pipeline support and provide a Python agent with this toolkit and a BuildKit endpoint.

## Get the finished image

Run `./scripts/build-image.sh kind` or `./scripts/build-image.sh compose` to trigger just this job and verify the archive through the Jenkins API.

Open the successful Jenkins build and download image.tar, SHA256SUMS and image.json from Build Artifacts into the same directory. Inspect image.json. Run the following for the default tag.

```bash
shasum -a 256 -c SHA256SUMS
docker load --input image.tar
docker run --rm --network none lab/hello:1.0.0
```

The expected message is “Hello from the Jenkins image job!” Loading an existing tag replaces the local tag reference. The job keeps artifacts for the latest three builds and up to ten build records. There is no registry push, deployment or automatic change to running applications.

## Builder isolation and troubleshooting

Compose runs a separate builder container. Kubernetes runs the same builder beside the Python worker. Only those two containers share the builder socket. There is no host Docker socket, privileged container or public builder port. The worker can submit builds, so restrict it to trusted jobs. Rootless BuildKit in this lab uses unconfined seccomp and AppArmor profiles for the builder and disables its process sandbox. This trades isolation for nested builds. Do not run untrusted pull requests on this worker. For shared infrastructure use a dedicated, isolated builder with authenticated access.

If the builder fails, run scripts/07-status.sh or docker compose logs builder. Check user namespace support, the cluster admission policy, Docker Hub access, rate limits and storage. The native snapshotter avoids a /dev/fuse dependency. Use a compatible VM if the host blocks these features. Do not mount the host Docker socket as a shortcut.

The tests check tag syntax, Dockerfile arguments, output tag, version label, layer entries and SHA-256. scripts/05-test.sh also downloads the archived tar and compares its digest. A matching digest checks the transfer. It does not prove that the image is safe to run.
