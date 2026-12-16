"""Tests for the collaborators' commits route and the window it covers.

Run with the app's environment, from this directory:

    ~/.smithers/venv/bin/python -m unittest test_github_commits -v

The tests use a temporary SMITHERS_HOME and a fake GitHub, so they touch no
real account.
"""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

if "SMITHERS_HOME" not in os.environ or "app" not in sys.modules:
    _TMP = tempfile.TemporaryDirectory()
    os.environ["SMITHERS_HOME"] = _TMP.name
    os.environ["ACCOUNTS"] = json.dumps({"work": "me@example.edu"})
    os.environ.pop("ANTHROPIC_API_KEY", None)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app as smithers  # noqa: E402
import github_commits as gh  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

NOW = datetime(2026, 12, 16, 13, 0, tzinfo=timezone.utc)
SINCE = NOW - timedelta(days=1)
ZERO = "0" * 40


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def repo(name, owner="me", kind="User", push=True, pushed=NOW):
    return {"full_name": f"{owner}/{name}", "owner": {"login": owner, "type": kind},
            "permissions": {"push": push}, "pushed_at": iso(pushed),
            "default_branch": "main", "html_url": f"https://github.com/{owner}/{name}"}


def commit(sha, login=None, name="Ann", email="ann@x.edu", msg="work", parents=1,
           date=NOW):
    return {"sha": sha, "html_url": f"https://github.com/c/{sha}",
            "author": {"login": login} if login else None,
            "parents": [{}] * parents,
            "commit": {"message": msg, "author": {"name": name, "email": email,
                                                  "date": iso(date)}}}


def push(before, after, ref="refs/heads/main", kind="push", at=NOW):
    return {"before": before, "after": after, "ref": ref, "activity_type": kind,
            "timestamp": iso(at)}


class FakeApi:
    """Answers from a dict of path -> list, dict, or GitHubError."""
    def __init__(self, routes):
        self.routes = {"/user": {"login": "me", "name": "My Name"}, **routes}
        self.calls = []

    def get(self, path, **params):
        self.calls.append(path)
        val = self.routes.get(path, gh.GitHubError("not found", status=404))
        if isinstance(val, Exception):
            raise val
        return val

    def pages(self, path, **params):
        yield self.get(path, **params)


def compare(*commits):
    return {"total_commits": len(commits), "commits": list(commits)}


class Collect(unittest.TestCase):
    def collect(self, routes):
        self.api = FakeApi(routes)
        return gh.collect(self.api, SINCE, my_emails=["me@example.edu"])

    def test_reports_others_and_leaves_out_mine(self):
        out = self.collect({
            "/user/repos": [repo("a")],
            "/repos/me/a/collaborators": [{"login": "me"}, {"login": "ann"}],
            "/repos/me/a/activity": [push("b", "c"), push("a", "b")],
            "/repos/me/a/compare/a...c": compare(
                commit("1", "ann", msg="Solver\n\nDetail\n\nCo-Authored-By: X <x@y.z>"),
                commit("2", "me"),
                commit("3", None, "Other Name", "ME@example.edu"),
                commit("4", None, "My Name", "laptop.local"),
                commit("5", None, "August", "a@rice.edu"))})
        self.assertFalse(out["incomplete"])
        r, = out["repos"]
        self.assertEqual(r["repo"], "me/a")
        self.assertEqual([c["author"] for c in r["commits"]], ["Ann", "August"])
        self.assertEqual(r["commits"][0]["message"], "Solver\n\nDetail")
        self.assertEqual(r["commits"][0]["branches"], ["main"])

    def test_only_shared_and_recently_pushed_repos(self):
        old = SINCE - timedelta(minutes=1)
        out = self.collect({
            "/user/repos": [repo("solo"), repo("theirs", "ann"),
                            repo("forum", "org", "Organization", push=False),
                            repo("quiet", pushed=old)],
            "/repos/me/solo/collaborators": [{"login": "me"}],
            "/repos/ann/theirs/activity": [push("a", "b")],
            "/repos/ann/theirs/compare/a...b": compare(commit("1", "ann"))})
        self.assertEqual([r["repo"] for r in out["repos"]], ["ann/theirs"])
        self.assertFalse([c for c in self.api.calls if "quiet" in c or "forum" in c])

    def test_an_old_commit_pushed_now_is_reported(self):
        out = self.collect({
            "/user/repos": [repo("t", "ann")],
            "/repos/ann/t/activity": [
                push("a", "b"), push("z", "a", at=SINCE - timedelta(hours=1))],
            "/repos/ann/t/compare/a...b": compare(
                commit("1", "ann", date=NOW - timedelta(days=9)))})
        self.assertEqual(len(out["repos"][0]["commits"]), 1)

    def test_branches_are_covered_and_a_commit_on_two_is_listed_once(self):
        out = self.collect({
            "/user/repos": [repo("t", "ann")],
            "/repos/ann/t/activity": [
                push("a", "b"),
                push(ZERO, "n", "refs/heads/new", "branch_creation"),
                push("g", ZERO, "refs/heads/gone", "branch_deletion")],
            "/repos/ann/t/compare/a...b": compare(commit("1", "ann")),
            "/repos/ann/t/compare/main...n": compare(commit("1", "ann"),
                                                     commit("2", "ann"))})
        got = {c["sha"]: c["branches"] for c in out["repos"][0]["commits"]}
        self.assertEqual(got, {"1": ["main", "new"], "2": ["new"]})

    def test_new_repo_and_lost_base_fall_back_to_the_commit_list(self):
        for before in (ZERO, "lost"):
            out = self.collect({
                "/user/repos": [repo("t", "ann")],
                "/repos/ann/t/activity": [push(before, "b")],
                "/repos/ann/t/commits": [commit("1", "ann")]})
            self.assertEqual(len(out["repos"][0]["commits"]), 1, before)

    def test_a_rewritten_history_is_not_reported_as_new(self):
        # Only the commits GitHub dates inside the window, even though ordinary
        # pushes came before and after the force push.
        out = self.collect({
            "/user/repos": [repo("t", "ann")],
            "/repos/ann/t/activity": [push("r", "s"), push("q", "r", kind="force_push"),
                                      push("p", "q")],
            "/repos/ann/t/compare/p...s": compare(commit("old", "ann"), commit("1", "ann")),
            "/repos/ann/t/compare/q...s": compare(commit("old", "ann"), commit("1", "ann")),
            "/repos/ann/t/commits": [commit("1", "ann")]})
        self.assertEqual([c["sha"] for c in out["repos"][0]["commits"]], ["1"])

    def test_one_bad_repo_does_not_hide_the_others(self):
        for status, incomplete in ((404, False), (502, True)):
            out = self.collect({
                "/user/repos": [repo("bad", "ann"), repo("ok", "ann")],
                "/repos/ann/bad/activity": gh.GitHubError("x", status=status,
                                                          transient=status > 500),
                "/repos/ann/ok/activity": [push("a", "b")],
                "/repos/ann/ok/compare/a...b": compare(commit("1", "ann"))})
            self.assertEqual([r["repo"] for r in out["repos"]], ["ann/ok"])
            self.assertEqual([e["repo"] for e in out["errors"]], ["ann/bad"])
            self.assertEqual(out["incomplete"], incomplete)


class Window(unittest.TestCase):
    def at(self, day, hour):
        return datetime(2026, 12, day, hour).astimezone()   # local time

    def test_first_run_is_one_day(self):
        now = self.at(16, 7)
        self.assertEqual(gh.window_start({}, now), now - timedelta(days=1))

    def test_next_day_starts_at_the_last_check(self):
        state = {"since": self.at(14, 7).isoformat(),
                 "checked_at": self.at(15, 15).isoformat()}
        self.assertEqual(gh.window_start(state, self.at(16, 7)), self.at(15, 15))

    def test_same_day_keeps_the_mornings_start(self):
        state = {"since": self.at(15, 7).isoformat(),
                 "checked_at": self.at(16, 7).isoformat()}
        self.assertEqual(gh.window_start(state, self.at(16, 18)), self.at(15, 7))

    def test_long_gap_is_capped_and_bad_state_is_ignored(self):
        now = self.at(16, 7)
        state = {"since": "2026-01-01T00:00:00+00:00",
                 "checked_at": "2026-01-02T00:00:00+00:00"}
        self.assertEqual(gh.window_start(state, now), now - timedelta(days=30))
        self.assertEqual(gh.window_start({"checked_at": "junk"}, now),
                         now - timedelta(days=1))


class Route(unittest.TestCase):
    def setUp(self):
        smithers.GITHUB_STATE_FILE.unlink(missing_ok=True)
        smithers._github_pending = None
        self.c = TestClient(smithers.app)

    def fetch(self, routes=None, token="t"):
        api = FakeApi(routes if routes is not None else {"/user/repos": []})
        with mock.patch.object(gh, "find_token", return_value=token), \
                mock.patch.object(gh, "Api", return_value=api):
            return self.c.get("/api/github/commits")

    def publish(self):
        self.c.post("/api/briefing", json={"html": "<div>x</div>"})

    def test_no_token_means_not_configured(self):
        self.assertEqual(self.fetch(token="").json(), {"configured": False})

    def test_window_moves_only_when_a_briefing_is_published(self):
        out = self.fetch().json()
        self.assertTrue(out["configured"])
        self.assertEqual(out["repos"], [])
        self.assertFalse(smithers.GITHUB_STATE_FILE.exists())
        self.publish()
        state = json.loads(smithers.GITHUB_STATE_FILE.read_text())
        self.assertEqual(state["since"], out["since"])

    def test_a_failed_check_does_not_move_the_window(self):
        down = gh.GitHubError("GitHub did not answer", transient=True)
        out = self.fetch({"/user/repos": down})
        self.assertEqual(out.status_code, 200)
        self.assertIn("did not answer", out.json()["error"])
        self.publish()
        self.assertFalse(smithers.GITHUB_STATE_FILE.exists())


if __name__ == "__main__":
    unittest.main()
