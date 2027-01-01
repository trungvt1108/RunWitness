"""No workflow files. All step content is inert, timestamped text."""
from http.server import BaseHTTPRequestHandler
from io import BytesIO
import json
from socketserver import TCPServer
from urllib.parse import parse_qs, urlencode, urlsplit
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

REPO = "fixture/demo"
RUNS = f"/repos/{REPO}/actions/runs"
WORKFLOW = f"/repos/{REPO}/actions/workflows/7"
START = "2026-03-19T17:00:00Z"
END = "2026-03-20T06:00:00Z"
STAMP = "2026-03-19T19:00:00Z"
TOKEN = "dummy-loopback-only"
ACTION = "aquasecurity/trivy-action"
SHA = "ddb9da4475c1cef7d5389062bdfdfbdbd1394648"
SETUP = "aquasecurity/setup-trivy"
SECOND = "8afa9b9f9183b4e00c46e2b82d34047e3c177bd0"
LAB = "fixture/sample"
OTHER = "1" * 40
FILTER = {ACTION: [SHA], SETUP: [SECOND], LAB: [OTHER]}


def download(name, sha):
    return f"Download action repository '{name}' (SHA:{sha})"


def lines(*messages):
    return "".join(f"2026-03-19T19:00:{i:02d}.0000000Z {s}\n" for i, s in enumerate(messages))


def archive(actions, step=None, *, top_only=False, extra=()):
    setup = ["Current runner version: '2.332.0'", "Prepare all required actions",
             "Getting action download info", *actions, "Complete job initialization"]
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        def add(path, content):
            z.writestr(ZipInfo(path), lines(*content), compress_type=ZIP_DEFLATED)

        add("0_build.txt", setup + (step or []) + ["Cleaning up orphan processes"])
        if not top_only:
            add("build/1_Set up job.txt", setup)
            if step:
                add("build/2_Check.txt", step)
        for path, content in extra:
            add(path, content)
    return buf.getvalue()


target = download(ACTION + "@0.34.2", SHA)
clean = download(ACTION + "@0.34.2", OTHER)
run = ["##[group]Run " + ACTION + "@0.34.2", "##[endgroup]"]
cases = {
    1: ("download + run marker", archive([target], run)),
    2: ("download only", archive([target], ["##[error]Job cancelled"])),
    3: ("review text only", archive([], ["Review " + ACTION + "@" + SHA])),
    4: ("different SHA", archive([clean], run)),
    5: ("immutable metadata", archive([
        "##[group]Download immutable action package '" + ACTION + "@0.34.2'",
        "Version: 0.34.2", "Digest: sha256:" + "1" * 64,
        "Source commit SHA: " + SHA, "##[endgroup]"], run)),
    6: ("top-level only", archive([target], run, top_only=True)),
    7: ("two targets", archive([download(SETUP + "@v1", SECOND), target], run)),
    8: ("attempt 2 clean", archive([clean])),
    9: ("missing", None),
    10: ("custom filter", archive([download(LAB + "@v1", OTHER)])),
    11: ("literal download in step", archive([], ["Example follows", target])),
    12: ("pinned download", archive([download(ACTION + "@" + SHA, SHA)])),
}
paged = {i: ("control", archive([clean])) for i in range(101, 201)}
paged[201] = ("second page", archive([target], run))


class Mock(TCPServer):
    def __init__(self, fixtures):
        super().__init__(("127.0.0.1", 0), Handler)
        self.origin = f"http://127.0.0.1:{self.server_address[1]}"
        self.fixtures = fixtures
        self.trace = []

    def metadata(self, key):
        return dict(id=key, name="build", created_at=STAMP, run_attempt=2 if key == 8 else 1,
                    logs_url=f"{self.origin}{RUNS}/{key}/logs",
                    html_url=f"{self.origin}/{REPO}/actions/runs/{key}",
                    workflow_url=self.origin + WORKFLOW, workflow_id=7, status="completed",
                    conclusion="cancelled" if key == 2 else "success")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        api = self.server
        url = urlsplit(self.path)
        path = url.path
        auth = self.headers.get("Authorization", "").split()
        if self.headers["Host"] != api.origin[7:] or (
            auth and auth not in (["token", TOKEN], ["Bearer", TOKEN])
        ) or (not auth and not path.startswith("/zip/")):
            return self.reply(403, {"message": "unexpected request"})
        if path == "/user":
            return self.reply(200, {"login": "fixture"}, {"X-OAuth-Scopes": "repo"})
        if path == "/rate_limit":
            return self.reply(200, {"resources": {"core": {"limit": 5000, "remaining": 4999,
                                                           "reset": 1800000000}}})
        if path == RUNS:
            query = parse_qs(url.query)
            page = int(query.get("page", ["1"])[0])
            expected = {"per_page": ["100"], "created": [START + ".." + END]}
            if page == 2:
                expected["page"] = ["2"]
            if query != expected or page not in (1, 2):
                return self.reply(400, {"message": "unexpected query"})
            keys = list(api.fixtures)
            headers = {"X-RateLimit-Remaining": "4998", "X-RateLimit-Limit": "5000"}
            if page == 1 and len(keys) > 100:
                next_url = api.origin + RUNS + "?" + urlencode(dict(expected, page=["2"]), doseq=True)
                headers["Link"] = f'<{next_url}>; rel="next"'
            rows = [api.metadata(i) for i in keys[(page - 1) * 100:page * 100]]
            return self.reply(200, dict(total_count=len(keys), workflow_runs=rows), headers)
        if path == WORKFLOW:
            return self.reply(200, dict(id=7, path=".github/workflows/build.yml"))
        for key, (_, data) in api.fixtures.items():
            if path == f"{RUNS}/{key}/logs":
                if data is None:
                    return self.reply(404, {"message": "Not Found"})
                return self.reply(302, b"", {"Location": f"{api.origin}/zip/{key}"})
            if path == f"/zip/{key}" and data:
                return self.reply(200, data)
        self.reply(400, {"message": "unexpected route"})

    def reply(self, status, body, headers=None):
        self.server.trace.append([self.path, status])
        binary = isinstance(body, bytes)
        payload = body if binary else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/zip" if binary else "application/json")
        self.send_header("Content-Length", str(len(payload)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(payload)
