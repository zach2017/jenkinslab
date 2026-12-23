# Cluster and operations

The [kind](https://kind.sigs.k8s.io/) control-plane container is the single Kubernetes node. The script saves its Docker ID and uses a separate .local/kubeconfig. The ownership check refuses an unrelated cluster with the same name. Keep this directory while the lab exists. To use kubectl directly from the project folder run

```bash
export KUBECONFIG="$PWD/.local/kubeconfig"
kubectl --context kind-env-lab -n env-lab get pods,svc,pvc
helm -n env-lab status lab
```

## What Helm creates

The [Helm](https://helm.sh/docs/) chart creates four Deployments, two internal Services, a ConfigMap and three persistent volume claims. The script creates the namespace and admin Secret separately so the password stays out of Helm values. Both Services listen on 8080 using different DNS names. Local port forwarding reaches only Jenkins.

Jenkins home holds jobs, accounts and settings. Two small claims hold one connection key each. Each claim is shared between the controller and one worker on the same node. This ReadWriteOnce layout assumes single-node kind and its default storage class. Recreate updates avoid duplicate workers with the same name. Upgrades interrupt work. Wait for important jobs to finish.

The application containers run as UID 1000 with Linux capabilities dropped and service account tokens disabled. The rootless BuildKit sidecar uses separate security settings described in the image job guide. The chart uses imagePullPolicy Never because the local images must be loaded into kind first. After changing code run phases 01, 03, 04 and 05. Phase 04 changes a pod annotation to restart the deployments even if tags are unchanged.

The optional helmfile.yaml describes the same release. After the standard setup has created the Secret and loaded the images, you can run the following with Helmfile installed. This uses chart defaults, including the internal file address.

```bash
KUBECONFIG="$PWD/.local/kubeconfig" helmfile --kube-context kind-env-lab sync
```

## Common problems

| Symptom | What to check |
| --- | --- |
| ErrImageNeverPull | Compare docker image ls with chart/values.yaml and rerun phase 03. |
| Pending claim | Check kubectl get storageclass and the local-path provisioner. Do not switch this layout to a multi-node cluster without redesigning key distribution. |
| Login fails | Existing Jenkins home retains its original password. Keep .local/admin in sync with any manual password change. |
| Agent offline | Run phase 07. Look for the bootstrap hook, plugin errors, key volume permissions, WebSocket errors or memory pressure. |
| Environment error | Check the URL as seen from the controller and validate the file rules. Check DNS, the server certificate and the controller trust store. |
| Old values | Wait for the 30-second cache and volume refresh. Redeploy or recreate Compose if the host editor replaced a mounted file. |
| Build waits for dependencies | Verify Docker can reach Maven Central, the Jenkins repository, plugin update sites and image registries. Use approved CA certificates or mirrors. |
| Port busy | Stop an earlier port-forward or the other deployment. The tests need 18080 for kind and 8080 for Compose. |

The lab tracks Jenkins LTS on Java 21 and resolves Gradle and Pipeline plugins at image build time. For reproducible team use, record tested image digests and a compatible full plugin list, scan versions, back up home, restrict network access and use role-based authorization. Never publish this single-user lab directly to the internet.
