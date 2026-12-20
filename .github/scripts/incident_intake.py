#!/usr/bin/env python3
"""Kame incident intake. Runs in a repo's own GitHub Actions on a failed run or a failed production deploy.

Push, not poll: GitHub tells this workflow when a run or a Vercel deploy fails. It files one issue per fingerprint
and updates that issue on repeats. No model, no external service, no secret beyond the repo's GITHUB_TOKEN.

Installed by kame-ops as `.github/scripts/incident_intake.py`; the workflow beside it is
`.github/workflows/incident-intake.yml`. Tests live in kame-ops/tests/test_incident_intake.py.

Safety: all error text is scrubbed and fenced. A security-class failure never becomes a public issue; the run is
marked red with no details, and a maintainer handles it privately.
"""

import calendar
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

API = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
REPO = os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EVENT_PATH = os.environ.get("GITHUB_EVENT_PATH", "")
EVENT_NAME = os.environ.get("GITHUB_EVENT_NAME", "")
BASES = {
    x.strip()
    for x in os.environ.get("INCIDENT_BASE_BRANCHES", "main,develop").split(",")
    if x.strip()
}
WORKFLOWS = {
    x.strip() for x in os.environ.get("INCIDENT_WORKFLOWS", "CI,CD").split(",") if x.strip()
}
DEPLOY_ENVS = {
    x.strip().lower()
    for x in os.environ.get("INCIDENT_DEPLOY_ENVIRONMENTS", "production").split(",")
}
LABELS = [
    (
        "incident",
        "d73a4a",
        "Auto-detected incident: agents triage, reproduce, root-cause, fix and verify it",
    ),
    ("source:ci", "1d76db", "Detected from a GitHub Actions run"),
    ("source:deploy", "1d76db", "Detected from a production deploy"),
    ("source:uptime", "1d76db", "Detected from an uptime probe"),
    ("incident:new", "fbca04", "Waiting for triage"),
    ("incident:recovered", "cfd3d7", "The source went green before triage"),
    ("agent-found", "7057ff", "Found by an agent"),
    ("priority:p0", "b60205", "Production down or a core flow broken"),
    ("priority:p1", "d93f0b", "Base branch red or a new production error"),
    ("priority:p2", "fbca04", "Scheduled check or low-volume error"),
]

# --------------------------------------------------------------------------- scrub and fingerprint
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{8,}\d(?!\w)")
JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")
KEY = re.compile(
    r"\b(?:sk|pk|rk|whsec|ghp|gho|ghu|ghs|ghr|sb_secret|sb_publishable|sbp|xox[baprs])_[A-Za-z0-9_-]{8,}\b|"
    r"\bgithub_pat_[A-Za-z0-9_]{10,}\b",
    re.I,
)
BEARER = re.compile(
    r"(?i)\b(?:authorization\s*[:=]\s*(?:(?:bearer|basic|token)\s+)?|(?:bearer|basic)\s+|"
    r"(?:token|api[_-]?key|secret|password)\s*[:=]\s*)[^\s,;\"']+"
)
HEX = re.compile(r"\b[0-9a-fA-F]{24,}\b")
B64 = re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b")
UUID = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
LONGNUM = re.compile(r"(?<![\w-])\d{7,}(?![\w-])")
QUERY = re.compile(r"(?i)(https?://[^\s?#]+)\?[^\s#]*")
PATHS = re.compile(
    r"(?:/private)?(?:/var/folders|/tmp|/home/runner/work|/Users/[^/\s]+|/opt/hostedtoolcache)[^\s:)]*"
)
TIMES = re.compile(
    r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?Z?\b|\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b"
)
DURATION = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:ms|s|sec|secs|seconds|m|min|mins|minutes|h|hr|hours)\b", re.I
)
SECURITY = [
    (
        re.compile(
            r"\b(?:sql injection|sqli|xss|csrf|ssrf|rce|remote code execution|path traversal|"
            r"authentication bypass|auth bypass|privilege escalation|idor|insecure deserialization)\b"
            r"[^\n]{0,80}\b(?:fail|error|blocked|detected|vulnerab|found|missing|exploit)",
            re.I,
        ),
        "injection or auth bypass",
    ),
    (
        re.compile(
            r"\b(?:secret|credential|api[ _-]?key|private key|token)\b[^\n]{0,40}\b(?:leak|leaked|exposed|in log|committed)\b",
            re.I,
        ),
        "a secret may be exposed",
    ),
    (
        re.compile(
            r"\b(?:data exposure|cross[- ]tenant|row[- ]level security)\b[^\n]{0,40}\b(?:fail|broken|missing|leak)\b",
            re.I,
        ),
        "a data access control may be broken",
    ),
    (
        re.compile(r"\bRLS\b[^\n]{0,40}\b(?:fail|broken|missing|leak)\b"),
        "a data access control may be broken",
    ),
]


def scrub(text, limit=4000):
    text = str(text or "")
    text = QUERY.sub(r"\1?[redacted]", text)
    text = EMAIL.sub("[email]", text)
    text = JWT.sub("[token]", text)
    text = KEY.sub("[key]", text)
    text = BEARER.sub("[credential]", text)
    text = UUID.sub("[uuid]", text)
    text = HEX.sub("[hex]", text)
    text = B64.sub("[base64]", text)
    text = PHONE.sub("[phone]", text)
    text = LONGNUM.sub("[number]", text)
    text = PATHS.sub("[path]", text)
    text = TIMES.sub("[time]", text)
    text = DURATION.sub("[duration]", text)
    text = re.sub(
        r"\[(?:email|token|key|uuid|hex|base64|phone|number|path|time|duration|credential)\]"
        r"(?:\s*\[(?:email|token|key|uuid|hex|base64|phone|number|path|time|duration|credential)\])+",
        lambda m: m.group(0).split()[0],
        text,
    )
    text = re.sub(r"`{3,}", "[backticks]", text)
    return "\n".join(line.rstrip() for line in text.splitlines())[:limit].strip()


def normalise_error(text):
    line = next((line.strip() for line in (text or "").splitlines() if line.strip()), "")
    line = scrub(line, 500)
    line = re.sub(r"\b[0-9a-f]{7,40}\b", "[sha]", line, flags=re.I)
    line = re.sub(r"\b\d+(?:\.\d+)?\b", "[n]", line)
    return re.sub(r"\s+", " ", line)[:240]


def fingerprint(repo, workflow, job="", step="", error="", branch=""):
    raw = "|".join(
        str(x or "").strip().lower()
        for x in (repo, workflow, job, step, branch, normalise_error(error))
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def security_reason(text):
    for rx, why in SECURITY:
        if rx.search(text or ""):
            return why
    return None


def error_block(text, limit=20):
    """Only error and stack lines from the first error, never a whole log. Sensitive lines are redacted."""
    lines = (text or "").splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.search(
            r"(?i)\b(error|failed|failure|fatal|panic|exception|traceback|✗|✘)\b|^\s*E\s{2,}", line
        ):
            start = i
            break
    if start is None:
        return scrub("\n".join(lines[-limit:]), 4000)
    keep = re.compile(
        r"(?i)(error|exception|fatal|panic|traceback|failed|failure|assert|expected|received|"
        r"^\s*(?:at|#\d+)\s|file \"|line \d+|node_modules|(?:^|[\s(])(?:src|apps|packages|lib|tests?)/)"
    )
    sensitive = re.compile(
        r"(?i)\b(cookie|set-cookie|authorization|request body|response body|headers?|"
        r"env(?:ironment)?(?: variable)?|password|secret|token|api[_-]?key)\b"
    )
    block = []
    for line in lines[start : start + limit * 4]:
        if len(block) >= limit:
            break
        if not keep.search(line):
            continue
        block.append("[redacted line]" if sensitive.search(line) else line)
    return scrub("\n".join(block) or lines[start], 4000)


# --------------------------------------------------------------------------- GitHub API
class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Follow GitHub's log redirect but never forward the token to the blob host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if (
            new is not None
            and urllib.parse.urlparse(newurl).netloc != urllib.parse.urlparse(req.full_url).netloc
        ):
            new.remove_header("Authorization")
        return new


OPENER = urllib.request.build_opener(_SafeRedirect)


def api(method, path, data=None, raw=False, binary=False, timeout=30):
    url = path if path.startswith("http") else API + path
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "kame-incident-intake",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)  # noqa: S310
    try:
        with OPENER.open(req, timeout=timeout) as res:
            payload = res.read()
            if binary:
                return res.status, dict(res.headers), payload
            return (
                res.status,
                dict(res.headers),
                (
                    payload.decode(errors="replace")
                    if raw
                    else (json.loads(payload) if payload else None)
                ),
            )
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return 304, dict(exc.headers), None
        detail = ""
        try:
            detail = exc.read().decode(errors="replace")[:300]
        except Exception:  # noqa: S110
            pass
        raise RuntimeError(f"{method} {path}: {exc.code} {detail}") from exc


def write(method, path, data=None):
    time.sleep(1)  # GitHub's guidance: at least one second between writes
    return api(method, path, data)


def ensure_labels():
    rows, page = [], 1
    while page <= 3:
        _, _, batch = api("GET", f"/repos/{REPO}/labels?per_page=100&page={page}")
        rows += batch or []
        if not batch or len(batch) < 100:
            break
        page += 1
    have = {row["name"] for row in rows or []}
    for name, color, description in LABELS:
        if name not in have:
            try:
                write(
                    "POST",
                    f"/repos/{REPO}/labels",
                    {"name": name, "color": color, "description": description},
                )
            except RuntimeError:
                pass  # racing another run created it; fine


def open_incidents():
    out, page = [], 1
    while page <= 3:
        _, _, rows = api(
            "GET", f"/repos/{REPO}/issues?labels=incident&state=open&per_page=100&page={page}"
        )
        out += [row for row in rows or [] if "pull_request" not in row]
        if not rows or len(rows) < 100:
            break
        page += 1
    return out


def find_issue(fp):
    for issue in open_incidents():
        if f"<!-- incident-fp: {fp} -->" in (issue.get("body") or ""):
            return issue
    # A closed issue for the same fingerprint is reopened: one issue per problem, not one per occurrence.
    query = urllib.parse.quote(f'repo:{REPO} label:incident "incident-fp: {fp}"')
    try:
        _, _, found = api("GET", f"/search/issues?q={query}&per_page=10")
        for issue in (found or {}).get("items") or []:
            if f"<!-- incident-fp: {fp} -->" in (issue.get("body") or ""):
                return issue
    except Exception:  # noqa: S110
        pass
    return None


def labels_for(source, priority):
    return [
        "incident",
        "incident:new",
        "agent-found",
        f"source:{source}",
        f"priority:{priority.lower()}",
    ]


def safe_url(url):
    """A GitHub/Vercel link with its query removed; do not run it through the number scrubber."""
    return re.sub(r"\?.*$", "", str(url or ""))[:800]


def body_for(source, title, url, sha, branch, workflow, error, fp, priority):
    url = safe_url(url)
    return "\n".join(
        [
            f"<!-- incident-fp: {fp} -->",
            f"<!-- incident-source: {source} -->",
            "## What happened",
            title,
            "",
            "## Where",
            f"- Run or deploy: {url or '(no link)'}",
            f"- Source: {source}",
            f"- Workflow: `{workflow or 'unknown'}`",
            f"- Branch: `{branch or 'unknown'}`",
            f"- Commit: `{(sha or 'unknown')[:12]}`",
            f"- First seen: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
            "- Occurrences: 1",
            "",
            "## First error (scrubbed)",
            "```text",
            error or "(no error text was available; open the run)",
            "```",
            "",
            "## Status",
            "- [ ] Triage   - [ ] Reproduced   - [ ] Root cause   - [ ] Fix PR   - [ ] Verified",
            "Round: 0 of 3",
            "",
            f"_Opened by the Kame incident intake ({priority}). Agents update this issue; humans can comment or add "
            "`no-agent` to stop them._",
        ]
    )


def title_for(source, workflow, branch, name=""):
    if source == "deploy":
        return f"Incident: production deploy failed ({name or workflow})"
    return f"Incident: {workflow or 'workflow'} failed on {branch or 'a base branch'}"


def update_occurrence(issue, url, sha, source, priority):
    body = issue.get("body") or ""
    count = 1
    m = re.search(r"(?m)^- Occurrences: (\d+)", body)
    if m:
        count = int(m.group(1)) + 1
    comments = []
    page = 1
    while page <= 3:
        _, _, rows = api(
            "GET", f"/repos/{REPO}/issues/{issue['number']}/comments?per_page=100&page={page}"
        )
        comments += rows or []
        if not rows or len(rows) < 100:
            break
        page += 1
    existing = next(
        (c for c in reversed(comments) if "<!-- incident-occurrence -->" in (c.get("body") or "")),
        None,
    )
    text = "\n".join(
        [
            "<!-- incident-occurrence -->",
            f"Occurrence {count}: the same failure happened again",
            "",
            f"- Run: {url or '(no link)'}",
            f"- Commit: `{(sha or 'unknown')[:12]}`",
            f"- At: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
        ]
    )
    # Editing in place does not notify watchers; a new comment at most every six hours.
    recent = False
    if existing:
        try:
            updated = calendar.timegm(
                time.strptime(existing["updated_at"][:19], "%Y-%m-%dT%H:%M:%S")
            )
            recent = time.time() - updated < 6 * 3600
        except Exception:
            recent = False
    if existing and recent:
        write("PATCH", f"/repos/{REPO}/issues/comments/{existing['id']}", {"body": text})
    else:
        write("POST", f"/repos/{REPO}/issues/{issue['number']}/comments", {"body": text})
    # A repeat clears "recovered" and keeps the highest priority seen (a repeat cannot lower a P0 to a P2).
    current = {label["name"] for label in issue.get("labels") or []}
    ranks = {"p0": 0, "p1": 1, "p2": 2}
    seen = [x.split(":", 1)[1].lower() for x in current if x.startswith("priority:")]
    best = min([*seen, priority.lower()], key=lambda x: ranks.get(x, 9))
    if "incident:recovered" in current:
        try:
            api("DELETE", f"/repos/{REPO}/issues/{issue['number']}/labels/incident:recovered")
        except RuntimeError:
            pass
    for old in [x for x in current if x.startswith("priority:") and x != f"priority:{best}"]:
        try:
            api(
                "DELETE", f"/repos/{REPO}/issues/{issue['number']}/labels/{urllib.parse.quote(old)}"
            )
        except RuntimeError:
            pass
    if f"priority:{best}" not in current:
        write(
            "POST",
            f"/repos/{REPO}/issues/{issue['number']}/labels",
            {"labels": [f"priority:{best}"]},
        )
    # Keep the body's count in step with the occurrence comment.
    new_body = re.sub(r"(?m)^- Occurrences: \d+", f"- Occurrences: {count}", body)
    if new_body != body:
        write("PATCH", f"/repos/{REPO}/issues/{issue['number']}", {"body": new_body})


def file_issue(source, title, body, priority):
    fp_match = re.search(r"<!--\s*incident-fp:\s*([0-9a-f]+)\s*-->", body)
    fp = fp_match.group(1) if fp_match else ""
    security = security_reason(body)
    if security:
        return create_advisory(security)
    ensure_labels()
    issue = find_issue(fp)
    if issue:
        state = (issue.get("state") or "").lower()
        if state == "closed":
            write("PATCH", f"/repos/{REPO}/issues/{issue['number']}", {"state": "open"})
            # A reopened issue is a new problem again: clear the old stage and put it back in triage.
            keep = []
            for label in issue.get("labels") or []:
                if label["name"].startswith("incident:"):
                    if label["name"] != "incident:new":
                        try:
                            api(
                                "DELETE",
                                f"/repos/{REPO}/issues/{issue['number']}/labels/{urllib.parse.quote(label['name'])}",
                            )
                        except RuntimeError:
                            pass  # already gone: not a reason to fail the intake
                else:
                    keep.append(label)
            issue["labels"] = keep
            write(
                "POST",
                f"/repos/{REPO}/issues/{issue['number']}/labels",
                {"labels": ["incident:new"]},
            )
        update_occurrence(
            issue, extract(body, "Run or deploy"), extract(body, "Commit"), source, priority
        )
        return {"updated": issue["number"]}
    row = write(
        "POST",
        f"/repos/{REPO}/issues",
        {"title": title[:240], "body": body, "labels": labels_for(source, priority)},
    )[2]
    kept = dedupe(fp, row["number"])
    if kept != row["number"]:
        return {"duplicate": kept}
    print(f"filed {REPO}#{row['number']} for {fp}")
    return {"created": row["number"]}


def dedupe(fp, mine):
    """Two events can race past the find check. Keep the oldest open issue for the fingerprint and close the rest."""
    same = [
        issue
        for issue in open_incidents()
        if f"<!-- incident-fp: {fp} -->" in (issue.get("body") or "")
    ]
    if len(same) < 2:
        return mine
    keep = min(issue["number"] for issue in same)
    for issue in same:
        if issue["number"] == keep:
            continue
        write(
            "POST",
            f"/repos/{REPO}/issues/{issue['number']}/comments",
            {"body": f"Duplicate of #{keep}: same fingerprint. Closed by the incident intake."},
        )
        write("PATCH", f"/repos/{REPO}/issues/{issue['number']}", {"state": "closed"})
    return keep


def extract(body, field):
    m = re.search(rf"(?m)^- {re.escape(field)}: (.*)$", body or "")
    if not m:
        return ""
    value = m.group(1).strip()
    if value.startswith("`") and value.endswith("`"):
        value = value[1:-1]
    return value if value not in ("(no link)", "unknown") else ""


def create_advisory(reason):
    """Security-class failures stay private. The Actions token cannot open a repository advisory, so no public
    issue is created; the run is marked red with no details so a maintainer opens it and handles it privately."""
    print(
        f"::error::Security-class failure detected ({reason}); no public issue was created. "
        "Open this run and handle it privately."
    )
    raise SystemExit(3)


def recover(source, workflow, branch):
    """A later success of the same workflow/branch marks still-new incidents as recovered. Nothing is closed by code."""
    for issue in open_incidents():
        labels = {label["name"] for label in issue.get("labels") or []}
        if "incident:new" not in labels or "incident:recovered" in labels:
            continue
        body = issue.get("body") or ""
        if f"<!-- incident-source: {source} -->" not in body:
            continue
        if workflow and f"- Workflow: `{workflow}`" not in body:
            continue
        if branch and f"- Branch: `{branch}`" not in body:
            continue
        write(
            "POST",
            f"/repos/{REPO}/issues/{issue['number']}/labels",
            {"labels": ["incident:recovered"]},
        )
        print(f"marked {issue['number']} recovered")


# --------------------------------------------------------------------------- failures
def find_failure(run_id):
    jobs, page = [], 1
    while page <= 3:
        _, _, data = api(
            "GET", f"/repos/{REPO}/actions/runs/{run_id}/jobs?per_page=100&page={page}"
        )
        page_jobs = (data or {}).get("jobs") or []
        jobs += page_jobs
        if len(page_jobs) < 100:
            break
        page += 1
    bad = [j for j in jobs if (j.get("conclusion") or "") in ("failure", "timed_out")]
    if not bad:
        return "", "", "", ""
    job = bad[0]
    step = next(
        (
            s
            for s in job.get("steps") or []
            if (s.get("conclusion") or "") in ("failure", "timed_out")
        ),
        {},
    )
    logs = ""
    try:
        _, _, logs = api("GET", f"/repos/{REPO}/actions/jobs/{job['id']}/logs", raw=True)
    except Exception:
        try:
            _, _, blob = api("GET", f"/repos/{REPO}/actions/runs/{run_id}/logs", binary=True)
            zf = zipfile.ZipFile(io.BytesIO(blob))
            name = next(
                (n for n in zf.namelist() if job.get("name", "")[:30] in n), zf.namelist()[0]
            )
            logs = zf.read(name).decode(errors="replace")
        except Exception:
            logs = ""
    return job.get("name") or "", step.get("name") or "", error_block(logs), logs


def workflow_failure(run):
    if (run.get("conclusion") or "") not in ("failure", "timed_out"):
        return
    if run.get("event") == "pull_request" or run.get("head_branch") not in BASES:
        # PR branches belong to the PR watch. A scheduled or manual run must still be on a base branch.
        if run.get("event") not in ("schedule", "workflow_dispatch"):
            return
        if run.get("head_branch") not in BASES:
            return
    if WORKFLOWS and run.get("name") not in WORKFLOWS:
        return
    job, step, error, logs = find_failure(run["id"])
    # A security marker can sit outside the 20-line excerpt: classify the full log before any public write.
    reason = security_reason(logs or error)
    if reason:
        create_advisory(reason)
        return
    fp = fingerprint(
        REPO,
        run.get("name") or run.get("path") or "",
        job,
        step,
        error,
        run.get("head_branch") or "",
    )
    name = (run.get("name") or "").lower()
    if run.get("event") == "schedule":
        priority = "P0" if name == "uptime" else "P2"
    else:
        priority = "P1"
    body = body_for(
        "ci",
        f'{run.get("name")} > {job} > "{step}" failed on `{run.get("head_branch")}`.',
        run.get("html_url"),
        run.get("head_sha"),
        run.get("head_branch"),
        run.get("name"),
        error,
        fp,
        priority,
    )
    file_issue("ci", title_for("ci", run.get("name"), run.get("head_branch")), body, priority)


def production_env(environment):
    env = (environment or "").lower()
    return any(env == x or env.startswith(x + " ") or env.startswith(x + " -") for x in DEPLOY_ENVS)


def deployment_failure(status, deployment=None):
    state = (status.get("state") or "").lower()
    deployment = deployment or status.get("deployment") or {}
    environment = (deployment.get("environment") or status.get("environment") or "").lower()
    if state not in ("failure", "error"):
        return
    if DEPLOY_ENVS and not production_env(environment):
        return
    text = scrub(
        "\n".join(filter(None, [status.get("description") or "", status.get("target_url") or ""])),
        2000,
    )
    # The URL changes every deploy; it must not split the fingerprint.
    fp = fingerprint(
        REPO,
        "deploy",
        environment,
        state,
        status.get("description") or state,
    )
    body = body_for(
        "deploy",
        f"Production deploy failed in {environment or 'production'} on `{deployment.get('ref') or ''}`.",
        status.get("target_url") or status.get("log_url"),
        deployment.get("sha"),
        deployment.get("ref"),
        environment or "production",
        text,
        fp,
        "P0",
    )
    file_issue(
        "deploy",
        title_for("deploy", "production deploy", deployment.get("ref"), deployment.get("ref")),
        body,
        "P0",
    )


def main():
    if not REPO or not TOKEN:
        print("::error::incident intake needs GITHUB_REPOSITORY and GITHUB_TOKEN")
        return 2
    if not EVENT_PATH or not os.path.exists(EVENT_PATH):
        print("::error::incident intake has no event payload")
        return 2
    with open(EVENT_PATH) as handle:
        event = json.load(handle)
    if EVENT_NAME == "workflow_run":
        run = event.get("workflow_run") or {}
        if (run.get("conclusion") or "") == "success":
            # Only this repo's own base-branch push/schedule/manual run can mark an incident recovered.
            same_repo = (run.get("head_repository") or {}).get("full_name") in (None, REPO)
            if same_repo and run.get("event") in ("push", "schedule", "workflow_dispatch"):
                recover("ci", run.get("name"), run.get("head_branch"))
        else:
            workflow_failure(run)
    elif EVENT_NAME == "deployment_status":
        status = event.get("deployment_status") or {}
        deployment = event.get("deployment") or {}
        environment = (deployment.get("environment") or status.get("environment") or "").lower()
        if (status.get("state") or "").lower() == "success":
            if environment:
                recover("deploy", environment, "")
        else:
            deployment_failure(status, deployment)
    else:
        print(f"ignored event {EVENT_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
