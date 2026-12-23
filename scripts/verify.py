"""Trigger each job and follow its own queue item to the resulting build."""
import hashlib, base64, http.cookiejar, json, os, pathlib, time, urllib.request as web, urllib.parse

base = os.getenv("URL", "http://127.0.0.1:8080").rstrip("/")
if urllib.parse.urlparse(base).hostname not in ("localhost", "127.0.0.1"):
    raise SystemExit("Use a local port-forward")
password = pathlib.Path(".local/admin").read_text().strip()
auth = "Basic " + base64.b64encode(("admin:" + password).encode()).decode()
client = web.build_opener(web.ProxyHandler({}), web.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def request(path, data=None, headers=None):
    req = web.Request(base + path, data=data, headers={"Authorization": auth, **(headers or {})})
    return client.open(req, timeout=12)

def api(path):
    with request(path + "/api/json") as reply:
        return json.load(reply)

def wait_for(fn, description):
    for _ in range(380):
        value = fn()
        if value:
            return value
        time.sleep(2)
    raise SystemExit("Timed out waiting for " + description)

values = dict(line.split("=", 1) for line in pathlib.Path(os.getenv("EXPECTED", "chart/jobs.env")).read_text().splitlines()
              if line.startswith("LAB_"))
crumb = api("/crumbIssuer")
headers = {crumb["crumbRequestField"]: crumb["crumb"]}


def run_job(job):
    with request(job + "/build?delay=0sec", b"", headers) as result:
        assert result.status == 201, result.status
        queue = urllib.parse.urlparse(result.headers["Location"]).path.rstrip("/")
    number = wait_for(lambda: api(queue).get("executable", {}).get("number"), "queue")
    build = f"{job}/{number}"
    status = wait_for(lambda: api(build).get("result"), build)
    with request(build + "/consoleText") as reply:
        log = reply.read().decode()
    if status != "SUCCESS":
        raise SystemExit(f"Check {base}{build}/console for job failure ({status})")
    return build, log


remote = os.getenv("REMOTE_DEFAULTS") == "1"
observed = set()
image_only = os.getenv("IMAGE_ONLY") == "1"
if image_only:
    wait_for(lambda: not api("/computer/python-worker")["offline"], "python-worker")
for label in ([] if image_only else os.getenv("TEST_LABELS", "java python").split()):
    node = label + "-worker"
    wait_for(lambda: not api("/computer/" + node)["offline"], node)
    job = "/job/verify-" + label
    build, log = run_job(job)
    marker = "ENV_OK " + node + " " + " ".join(values["LAB_" + k] for k in ("TEAM", "STAGE", "REVISION"))
    if remote:
        prefix = "ENV_OK " + node + " "
        observed.update(line[len(prefix):] for line in log.splitlines() if line.startswith(prefix))
        if len(observed) != 1 or not any(line.startswith(prefix) for line in log.splitlines()):
            raise SystemExit("Remote defaults missing or inconsistent between workers")
    elif marker not in log.splitlines():
        raise SystemExit(f"Check {base}{build}/console for environment mismatch")
    print(build, "PASS", node, flush=True)

if not image_only and "TEST_LABELS" not in os.environ:
    build, log = run_job("/job/verify-network-pipeline")
    if log.count("Required network environment variables are present.") < 2:
        raise SystemExit(f"Expected the network-env check on both agents in {base}{build}/console")
    print(build, "PASS requireNetworkEnv on both workers", flush=True)

if image_only or "TEST_LABELS" not in os.environ:
    build, log = run_job("/job/build-docker-image")
    with request(build + "/artifact/image.json") as reply:
        result = json.load(reply)
    if not remote:
        for prefix, key in [("BASE", "base"), ("IMAGE", "image")]:
            ref = values["LAB_BASE_IMAGE" if key == "base" else "LAB_IMAGE_REF"]
            if result[key] != ref + ":" + values["LAB_" + prefix + "_VERSION"]:
                raise SystemExit("Unexpected " + key + " reference")
    digest = hashlib.sha256()
    with request(build + "/artifact/image.tar") as reply:
        for block in iter(lambda: reply.read(1048576), b""):
            digest.update(block)
    if digest.hexdigest() != result["sha256"] or "IMAGE_OK " not in log:
        raise SystemExit("Image verification failed")
    print(build, "PASS", result["image"], "from", result["base"], flush=True)
