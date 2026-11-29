#!/usr/bin/env python3
"""Link-rot watchdog for the vault's link lists.

Reads 00_admin/SOURCES.md, 00_admin/GRAB-LIST.md and 00_admin/FIRST-TEN.md,
checks every http(s) URL in them, and puts the result on ONE GitHub issue:

  * dead         - 404/410, or a name that no longer resolves
  * unverifiable - 401/403/429/5xx/timeout: a bot wall or a bad day, not proof of death
  * too big      - a repo behind a "one-click" link that has grown past the HUGE mark

It never edits the lists. Exit status is 0 unless this script itself crashes;
a dead link is not a broken build, it is an issue.

  python3 .github/link_rot.py --dry-run   # check links, print the report, post nothing
"""

from __future__ import annotations

import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import urlparse

LISTS = (
    "00_admin/SOURCES.md",
    "00_admin/GRAB-LIST.md",
    "00_admin/FIRST-TEN.md",
)

# GRAB-LIST's "HUGE" starts at 1 GB, so anything at or above that giving a
# one-click ZIP is flagged. Reported in GB (1024-based) to match the list's sizes.
HUGE_KB = 1024 * 1024

TIMEOUT = 25
UA = "asset-vault-link-rot/1.0 (+https://github.com/GBS-2805/asset-ghost)"
DEFAULT_REPO = "GBS-2805/asset-ghost"
LABEL = "link-rot"

# Hosts that answer GitHub's runners with 403/429 (bot walls). Listed once in
# this file instead of every week in the issue. A dead link on one of these
# hosts is still reported: this only hides "cannot tell from here".
WALLS_FILE = ".github/link-rot-walls.txt"

URL_RE = re.compile(r"https?://[^\s<>()\[\]`\"']+")
GH_RE = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)")
TRAILING = ".,;:!?'\"*"
# github.com/<first segment>/... pages that are not repositories
NOT_REPOS = {
    "about", "apps", "collections", "contact", "customer-stories", "enterprise",
    "events", "explore", "features", "login", "marketplace", "new", "orgs",
    "organizations", "pricing", "readme", "search", "security", "settings",
    "site", "sponsors", "topics", "trending",
}
# statuses that mean "a thing is in the way", not "this page is gone"
WOBBLY_STATUS = {400, 401, 403, 405, 406, 429, 451, 500, 502, 503, 504,
                 520, 521, 522, 523, 524}


class Link:
    __slots__ = ("url", "path", "line", "oneclick")

    def __init__(self, url, path, line, oneclick):
        self.url = url
        self.path = path
        self.line = line
        self.oneclick = oneclick


def read_links():
    """Every distinct URL in the lists, in the order the lists mention them."""
    links, seen = [], set()
    for path in LISTS:
        with open(path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                for match in URL_RE.finditer(line):
                    url = match.group(0).rstrip(TRAILING)
                    if url in seen:
                        continue
                    seen.add(url)
                    # "⬇ one-click" is the list's own mark: a row marked
                    # ⚠ HUGE says "don't one-click", so the phrase alone is not enough.
                    oneclick = (
                        "⬇ one-click" in line
                        or "/archive/refs/" in url
                        or "/releases/download/" in url
                    )
                    links.append(Link(url, path, lineno, oneclick))
    return links


def fetch(url, method):
    headers = {
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "en",
    }
    if method == "GET":
        headers["Range"] = "bytes=0-0"  # headers only, never the body
    req = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT,
                                    context=ssl.create_default_context()) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except urllib.error.URLError as exc:  # DNS, TLS, timeout, reset
        return f"no answer ({exc.reason})"
    except Exception as exc:  # bad URL, socket weirdness
        return f"no answer ({type(exc).__name__})"


DNS_MISS = ("Name or service not known", "nodename nor servname",
            "getaddrinfo failed", "Errno -2", "Errno -5")


def is_dns_death(status):
    """A name that does not resolve is gone; a timeout is just a bad day."""
    return any(token in status for token in DNS_MISS)


def probe(url):
    """HEAD first (cheap); ask again with GET before believing any bad answer.

    Plenty of sites answer 404/405/403 to HEAD and 200 to a real GET, so a bad
    HEAD is a question, never a verdict.
    """
    status = fetch(url, "HEAD")
    if isinstance(status, str) or status >= 400:
        again = fetch(url, "GET")
        if not isinstance(again, str):
            status = again
    # three attempts before believing a timeout: GitHub's runners hiccup
    if isinstance(status, str) and not is_dns_death(status):
        again = fetch(url, "HEAD")
        if not isinstance(again, str):
            status = again
    return status


def repo_of(url):
    match = GH_RE.match(url)
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    if owner.lower() in NOT_REPOS:
        return None
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not repo or repo.lower() in NOT_REPOS:
        return None
    return f"{owner}/{repo}"


def api_json(url, token):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": UA}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return {"_status": exc.code}
    except Exception:
        return {"_status": None}


def repo_sizes(links, token):
    """Repo size in KB for every GitHub repo behind a one-click link."""
    sizes, wanted = {}, []
    for link in links:
        if not link.oneclick:
            continue
        repo = repo_of(link.url)
        if repo and repo not in sizes and repo not in wanted:
            wanted.append(repo)
    for repo in wanted:
        data = api_json(f"https://api.github.com/repos/{repo}", token)
        size = data.get("size")
        if isinstance(size, int):
            sizes[repo] = size
    return sizes


def gb(kb):
    return f"{kb / 1024 / 1024:.1f} GB"


def load_walls():
    """Hosts from WALLS_FILE; an entry also covers its subdomains."""
    try:
        with open(WALLS_FILE, encoding="utf-8") as fh:
            lines = fh.readlines()
    except FileNotFoundError:
        return set()
    walls = set()
    for line in lines:
        host = line.split("#", 1)[0].strip().lower()
        if host.startswith("www."):
            host = host[4:]
        if host:
            walls.add(host)
    return walls


def is_wall(url, walls):
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return any(host == wall or host.endswith("." + wall) for wall in walls)


def check():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    links = read_links()
    print(f"{len(links)} distinct links in {', '.join(LISTS)}", flush=True)

    dead, wobbly = [], []
    for n, link in enumerate(links, 1):
        status = probe(link.url)
        if isinstance(status, str):
            if is_dns_death(status):
                dead.append((link, status))
            else:
                wobbly.append((link, status))
        elif status in (404, 410):
            dead.append((link, str(status)))
        elif status >= 400 and status in WOBBLY_STATUS:
            wobbly.append((link, str(status)))
        elif status >= 400:
            dead.append((link, str(status)))
        print(f"  [{n}/{len(links)}] {status} {link.url}", flush=True)

    walls = load_walls()
    walled = [w for w in wobbly if is_wall(w[0].url, walls)]
    wobbly = [w for w in wobbly if not is_wall(w[0].url, walls)]

    sizes = repo_sizes(links, token)
    huge = []
    for repo, kb in sorted(sizes.items(), key=lambda kv: -kv[1]):
        if kb < HUGE_KB:
            continue
        where = [l for l in links if l.oneclick and repo_of(l.url) == repo]
        huge.append((repo, kb, where))

    return links, dead, wobbly, huge, len(walled)


def render(links, dead, wobbly, huge, walled):
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    marker = (f"<!-- link-rot dead={len(dead)} wobbly={len(wobbly)} "
              f"huge={len(huge)} walled={walled} checked={len(links)} -->")
    where = ", ".join(f"`{path}`" for path in LISTS)
    out = [
        marker,
        f"Checked **{len(links)} links** in {where} on **{stamp}** — "
        f"{len(dead)} dead, {len(wobbly)} unverifiable, "
        f"{len(huge)} grown past the HUGE mark.",
        "",
        "_Nothing in those lists was changed. This issue is the to-do list; the "
        "lists stay the catalogue._",
        "",
    ]

    if dead:
        out += [f"## ✖ Dead — {len(dead)}", "", "| Link | Where | Answer |", "|---|---|---|"]
        for link, answer in dead:
            out.append(f"| {link.url} | `{link.path}:{link.line}` | {answer} |")
        out += ["", "A 404 is often a rename: search the project's name on GitHub "
                "before deleting the line.", ""]

    if huge:
        out += [f"## 📦 Too big for one click — {len(huge)}", "",
                "| Repo | Size on GitHub now | One-click links here |", "|---|---|---|"]
        for repo, kb, where in huge:
            spots = ", ".join(f"`{l.path}:{l.line}`" for l in where)
            out.append(f"| [{repo}](https://github.com/{repo}) | {gb(kb)} | {spots} |")
        out += ["", "The ⚠ HUGE rule: browse the folder tree and take the "
                "files you need, never Download ZIP. Either take one folder by hand, or "
                "change that row's mark from **⬇ one-click** to **⚠ HUGE**.", ""]

    if wobbly:
        out += [f"## ⚠ Unverifiable — {len(wobbly)}", "",
                "| Link | Where | Answer |", "|---|---|---|"]
        for link, answer in wobbly:
            out.append(f"| {link.url} | `{link.path}:{link.line}` | {answer} |")
        out += ["", "Bot walls, rate limits and a bad day look like this. Open them in "
                "a browser before touching the list; these do not hold the issue open "
                "on their own.", ""]

    if walled:
        out += [f"_{walled} more answered with a bot wall (403/429). They are in "
                f"`{WALLS_FILE}`, so the watchdog does not list them again; delete a "
                f"host there if you want it back in the report._", ""]

    out += ["---",
            "Run by `.github/workflows/link-rot.yml`, Mondays. By hand: "
            "**Actions → Link-rot watchdog → Run workflow**."]
    return "\n".join(out)


def api(path, token, method="GET", payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": UA,
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(f"https://api.github.com{path}", data=body,
                                 method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            text = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(text) if text.strip() else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:400]


def marker_counts(body):
    match = re.search(r"link-rot dead=(\d+) wobbly=(\d+) huge=(\d+)", body or "")
    return tuple(int(x) for x in match.groups()) if match else None


def publish(body, dead, wobbly, huge, token):
    repo = os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPO)
    status, found = api(f"/repos/{repo}/issues?state=open&per_page=100", token)
    open_issue = None
    if status == 200 and isinstance(found, list):
        open_issue = next(
            (i for i in found if str(i.get("title", "")).startswith("Link-rot:")), None
        )

    needs_issue = bool(dead or huge)
    counts = (len(dead), len(wobbly), len(huge))

    if not needs_issue:
        if not open_issue:
            print("nothing dead, nothing grown — no issue to open", flush=True)
            return 0
        number = open_issue["number"]
        note = (f"Rechecked on {datetime.now(timezone.utc).strftime('%Y-%m-%d')}: "
                f"nothing dead, nothing past the HUGE mark")
        if wobbly:
            note += f" ({len(wobbly)} still unverifiable — see the body)"
        api(f"/repos/{repo}/issues/{number}/comments", token, "POST", {"body": note + "."})
        # leave the closed issue reading all-clear, not last week's findings
        api(f"/repos/{repo}/issues/{number}", token, "PATCH",
            {"state": "closed", "title": "Link-rot: all clear", "body": body})
        print(f"closed #{number}: all clear", flush=True)
        return 0

    title = f"Link-rot: {len(dead)} dead, {len(huge)} past HUGE"
    if open_issue:
        number = open_issue["number"]
        before = marker_counts(open_issue.get("body", ""))
        api(f"/repos/{repo}/issues/{number}", token, "PATCH", {"title": title, "body": body})
        if before != counts:
            before = before or (0, 0, 0)
            api(f"/repos/{repo}/issues/{number}/comments", token, "POST",
                {"body": f"Changed since last week: dead {before[0]} → {counts[0]}, "
                         f"unverifiable {before[1]} → {counts[1]}, "
                         f"past HUGE {before[2]} → {counts[2]}."})
        print(f"updated #{number}: {title}", flush=True)
        return 0

    status, made = api(f"/repos/{repo}/issues", token, "POST",
                       {"title": title, "body": body, "labels": [LABEL]})
    if status not in (200, 201):
        status, made = api(f"/repos/{repo}/issues", token, "POST",
                           {"title": title, "body": body})
    if status in (200, 201) and isinstance(made, dict):
        print(f"opened #{made.get('number')}: {title}", flush=True)
        return 0
    print(f"could not open the issue ({status}): {made}", flush=True)
    return 1


def main():
    dry = "--dry-run" in sys.argv[1:]
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    links, dead, wobbly, huge, walled = check()
    body = render(links, dead, wobbly, huge, walled)
    print("\n" + body, flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(body + "\n")
    if dry or not token:
        print("dry run / no token: nothing posted", flush=True)
        return 0
    return publish(body, dead, wobbly, huge, token)


if __name__ == "__main__":
    sys.exit(main())
