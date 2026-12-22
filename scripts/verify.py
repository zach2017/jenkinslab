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
for label in os.getenv("TEST_LABELS", "java python").split():
    node = label + "-worker"
    wait_for(lambda: not api("/computer/" + node)["offline"], node)
    job = "/job/verify-" + label
    with request(job + "/build?delay=0sec", b"", headers) as result:
        assert result.status == 201, result.status
        queue = urllib.parse.urlparse(result.headers["Location"]).path.rstrip("/")
    number = wait_for(lambda: api(queue).get("executable", {}).get("number"), "queue")
    build = f"{job}/{number}"
    status = wait_for(lambda: api(build).get("result"), build)
    with request(build + "/consoleText") as reply:
        log = reply.read().decode()
    marker = "ENV_OK " + node + " " + " ".join(values["LAB_" + k] for k in ("TEAM", "STAGE", "REVISION"))
    if status != "SUCCESS" or marker not in log.splitlines():
        raise SystemExit(f"Check {base}{build}/console for build or environment mismatch ({status})")
    print(build, "PASS", node, flush=True)
