"""Trigger each job and follow its own queue item to the resulting build."""
import base64, http.cookiejar, json, os, pathlib, time, urllib.request as web, urllib.parse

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
    for _ in range(150):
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


for label in os.getenv("TEST_LABELS", "java python").split():
    node = label + "-worker"
    wait_for(lambda: not api("/computer/" + node)["offline"], node)
    job = "/job/verify-" + label
    build, log = run_job(job)
    marker = "ENV_OK " + node + " " + " ".join(values["LAB_" + k] for k in ("TEAM", "STAGE", "REVISION"))
    if marker not in log.splitlines():
        raise SystemExit(f"Check {base}{build}/console for environment mismatch")
    print(build, "PASS", node, flush=True)

if "TEST_LABELS" not in os.environ:
    build, log = run_job("/job/verify-network-pipeline")
    if log.count("Required network environment variables are present.") < 2:
        raise SystemExit(f"Expected the network-env check on both agents in {base}{build}/console")
    print(build, "PASS requireNetworkEnv on both workers", flush=True)
