"""What collaborators pushed to the GitHub repositories the user shares.

Read-only: every call is a GET to api.github.com.  The app serves the result at
GET /api/github/commits, and Claude Code writes the briefing card from it.

A commit's own date says when it was made, not when it reached GitHub, so a
search by date misses work committed on Monday and pushed on Wednesday.  This
module reads each repository's activity feed instead, which records every push
with the branch head before and after it, and asks for the commits in between.
"""
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import requests

API = "https://api.github.com"
FIRST_WINDOW = timedelta(days=1)
MAX_WINDOW = timedelta(days=30)
MAX_PAGES = 10             # of 100 items each, for any one list
MAX_MESSAGE = 2000         # characters of one commit message
_TRAILER = re.compile(r"^(co-authored-by|signed-off-by):.*$", re.I | re.M)


class GitHubError(Exception):
    """`transient` marks a failure worth retrying: the network, a rate limit, or
    a GitHub outage, as opposed to a repository this token cannot read."""
    def __init__(self, message, status=None, transient=False):
        super().__init__(message)
        self.status = status
        self.transient = transient


def find_token() -> str:
    """The user's own GitHub login: the environment, or else the gh CLI."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        return token.strip()
    # An app started from the menu bar has a short PATH, so look further.
    path = os.pathsep.join([os.environ.get("PATH", ""), "/opt/homebrew/bin",
                            "/usr/local/bin"])
    exe = shutil.which("gh", path=path)
    if not exe:
        return ""
    try:
        res = subprocess.run([exe, "auth", "token"], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return res.stdout.strip() if res.returncode == 0 else ""


class Api:
    def __init__(self, token: str):
        self._token = token

    def _auth(self, req):
        # Passed as `auth`, so requests neither swaps in a ~/.netrc login nor
        # sends the token on if GitHub redirects to another host.
        req.headers["Authorization"] = f"Bearer {self._token}"
        return req

    def _fetch(self, url, params=None):
        try:
            res = requests.get(url, params=params, auth=self._auth, timeout=20,
                               headers={"Accept": "application/vnd.github+json",
                                        "X-GitHub-Api-Version": "2022-11-28"})
        except requests.RequestException as e:
            raise GitHubError("GitHub did not answer", transient=True) from e
        if res.status_code == 401:
            raise GitHubError("GitHub rejected the token", status=401)
        if res.status_code >= 400:
            limited = res.status_code == 429 or (res.status_code == 403 and (
                res.headers.get("x-ratelimit-remaining") == "0"
                or "retry-after" in res.headers))
            raise GitHubError(
                "GitHub's rate limit was reached" if limited
                else f"GitHub answered {res.status_code}",
                status=res.status_code,
                transient=limited or res.status_code >= 500)
        return res

    def get(self, path, **params):
        return self._fetch(API + path, params).json()

    def pages(self, path, **params):
        """Yield one decoded page at a time, following GitHub's next links."""
        url, params = API + path, {"per_page": 100, **params}
        for _ in range(MAX_PAGES):
            res = self._fetch(url, params)
            yield res.json()
            url, params = res.links.get("next", {}).get("url"), None
            if not url:
                return


# --- The window -------------------------------------------------------------

def window_start(state: dict, now: datetime) -> datetime:
    """Where this check starts, from what the last published briefings covered.

    On a new day, that is the moment of the last check, so nothing falls between
    two briefings.  Later on the same day it is where the day's first briefing
    started, so reopening Smithers does not empty the card.
    """
    try:
        checked = datetime.fromisoformat(state["checked_at"])
        since = datetime.fromisoformat(state["since"])
        same_day = checked.astimezone().date() == now.astimezone().date()
        return max(since if same_day else checked, now - MAX_WINDOW)
    except (KeyError, TypeError, ValueError):
        return now - FIRST_WINDOW


def _when(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


# --- Reading GitHub ---------------------------------------------------------

def _recent_repos(api, since):
    """Repositories the user can reach that were pushed to since `since`."""
    out = []
    for page in api.pages("/user/repos", sort="pushed", direction="desc",
                          affiliation="owner,collaborator,organization_member"):
        for repo in page:
            if not repo.get("pushed_at"):
                continue
            if _when(repo["pushed_at"]) < since:
                return out
            out.append(repo)
    return out


def _is_shared(api, repo, me) -> bool:
    owner = repo["owner"]
    if owner["type"] == "User" and owner["login"] != me:
        return True        # someone else's repository that the user was added to
    if not (repo.get("permissions") or {}).get("push"):
        return False       # an organization's repository the user can only read
    people = next(iter(api.pages(f"/repos/{repo['full_name']}/collaborators")), [])
    return any(p["login"] != me for p in people)


def _pushed_ranges(api, repo, since) -> dict:
    """{branch: (head before the window, head now)} for branches pushed to.

    The first is None when a force push rewrote the branch: every commit then
    has a new id, and a comparison would report the whole history as new.
    """
    ranges, gone = {}, set()
    for page in api.pages(f"/repos/{repo['full_name']}/activity"):
        for act in page:                                   # newest first
            if _when(act["timestamp"]) < since:
                return ranges
            ref = act.get("ref") or ""
            if not ref.startswith("refs/heads/") or ref in gone:
                continue
            branch = ref[len("refs/heads/"):]
            kind = act["activity_type"]
            before = None if kind == "force_push" else act["before"]
            if branch in ranges:
                if ranges[branch][0] is not None:
                    ranges[branch] = (before, ranges[branch][1])
            elif kind == "branch_deletion":
                gone.add(ref)
            else:
                ranges[branch] = (before, act["after"])
    return ranges


def _commits_between(api, repo, branch, before, after, since) -> list:
    path = f"/repos/{repo['full_name']}"
    rewritten = before is None
    new = not rewritten and not before.strip("0")   # the branch began in the window
    if not rewritten and not (new and branch == repo["default_branch"]):
        base = repo["default_branch"] if new else before
        try:
            found = []
            for page in api.pages(f"{path}/compare/{quote(base, safe='')}...{after}"):
                found += page["commits"]
            return found
        except GitHubError as e:
            if e.status != 404:
                raise
            # The old head is gone from GitHub; use dates instead.
    found = []
    for page in api.pages(f"{path}/commits", sha=after, since=since.isoformat()):
        found += page
    return found


def _is_me(commit, me, my_name, my_emails) -> bool:
    if commit.get("author"):
        return commit["author"].get("login") == me
    # Not linked to a GitHub account: go by what git recorded.
    who = commit["commit"]["author"]
    return ((who.get("email") or "").lower() in my_emails
            or bool(my_name) and who.get("name") == my_name)


def _repo_commits(api, repo, since, me, my_name, my_emails) -> list:
    if not _is_shared(api, repo, me):
        return []
    seen = {}
    for branch, (before, after) in _pushed_ranges(api, repo, since).items():
        for c in _commits_between(api, repo, branch, before, after, since):
            if c["sha"] in seen:
                seen[c["sha"]]["branches"].append(branch)
            elif not _is_me(c, me, my_name, my_emails):
                who = c["commit"]["author"]
                message = _TRAILER.sub("", c["commit"]["message"]).strip()
                seen[c["sha"]] = {
                    "sha": c["sha"], "author": who.get("name") or "",
                    "login": (c.get("author") or {}).get("login"),
                    "committed_at": who.get("date"),
                    "message": message[:MAX_MESSAGE],
                    "merge": len(c.get("parents") or []) > 1,
                    "branches": [branch], "url": c["html_url"]}
    return sorted(seen.values(), key=lambda c: c["committed_at"] or "")


def collect(api, since: datetime, my_emails=()) -> dict:
    """Collaborators' commits that reached GitHub since `since`, by repository.

    Raises GitHubError if the list of repositories cannot be read.  A failure in
    one repository is reported in `errors`; `incomplete` is true when trying
    again later could fill the gap.
    """
    user = api.get("/user")
    emails = {e.lower() for e in my_emails}
    repos = _recent_repos(api, since)

    def one(repo):
        try:
            return _repo_commits(api, repo, since, user["login"],
                                 user.get("name"), emails), None
        except GitHubError as e:
            return [], e

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(one, repos))
    return {
        "repos": [{"repo": r["full_name"], "url": r["html_url"], "commits": commits}
                  for r, (commits, _) in zip(repos, results) if commits],
        "errors": [{"repo": r["full_name"], "error": str(e)}
                   for r, (_, e) in zip(repos, results) if e],
        "incomplete": any(e and (e.transient or e.status == 401)
                          for _, e in results)}
