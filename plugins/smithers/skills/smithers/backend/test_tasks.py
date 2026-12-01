"""Tests for the task routes, and for how the page handles text from email.

Run with the app's environment, from this directory:

    ~/.smithers/venv/bin/python -m unittest test_tasks -v

The tests use a temporary SMITHERS_HOME and a fake connector, so they touch no
real mailbox and no real task list.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

_TMP = tempfile.TemporaryDirectory()
os.environ["SMITHERS_HOME"] = _TMP.name
os.environ["ACCOUNTS"] = json.dumps({"work": "me@example.edu"})
os.environ.pop("ANTHROPIC_API_KEY", None)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app as smithers  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

TOKEN = {smithers.ACTION_HEADER: smithers.ACTION_TOKEN}

# What the fake connector knows. The payload a caller sends never decides the
# sender or the subject of a task; these records do.
MESSAGES = {
    "m1": {"account": "work", "message_id": "m1",
           "from": "Ada Editor <ada@journal.org>",
           "subject": "Referee request", "thread_id": "t1", "body": "..."},
    "m2": {"account": "work", "message_id": "m2",
           "from": "<img src=x onerror=alert(1)> <x@evil.example>",
           "subject": "Form", "thread_id": "t2", "body": "..."},
}


async def fake_connector(tool_name, args):
    assert tool_name == "get_message", tool_name
    msg = MESSAGES.get(args.get("message_id"))
    if not msg:
        return json.dumps({"error": "Message not found"})
    return json.dumps(msg)


class TaskRoutes(unittest.TestCase):
    def setUp(self):
        smithers._call_connector = fake_connector
        smithers.TASKS_FILE.write_text(json.dumps([
            {"id": "1780327468956", "title": "get back to Andy",
             "category": "research", "completed": False}]), encoding="utf-8")
        if smithers.TASK_SOURCES_FILE.exists():
            smithers.TASK_SOURCES_FILE.unlink()
        self.c = TestClient(smithers.app)

    def tasks(self):
        return self.c.get("/api/tasks").json()

    # --- reading and adding --------------------------------------------------

    def test_get_returns_the_list(self):
        self.assertEqual([t["title"] for t in self.tasks()], ["get back to Andy"])

    def test_add_appends_one_task_and_keeps_the_rest(self):
        r = self.c.post("/api/tasks/add",
                        json={"title": "  Call the dean ", "category": "admin",
                              "due": "2026-12-05"})
        self.assertEqual(r.status_code, 200)
        task = r.json()["task"]
        self.assertEqual(task["title"], "Call the dean")
        self.assertEqual(task["category"], "admin")
        self.assertEqual(task["due"], "2026-12-05")
        self.assertFalse(task["completed"])
        self.assertEqual(task["added"], smithers.date_cls.today().isoformat())
        self.assertTrue(task["id"])
        self.assertNotIn("source", task)
        self.assertEqual([t["title"] for t in self.tasks()],
                         ["get back to Andy", "Call the dean"])

    def test_add_rejects_an_empty_title(self):
        r = self.c.post("/api/tasks/add", json={"title": "   "})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(len(self.tasks()), 1)

    def test_add_falls_back_on_unknown_category_and_bad_due(self):
        task = self.c.post("/api/tasks/add", json={
            "title": "x", "category": "urgent", "due": "next Friday"}).json()["task"]
        self.assertEqual(task["category"], "admin")
        self.assertEqual(task["due"], "")

    def test_add_trims_a_very_long_title(self):
        task = self.c.post("/api/tasks/add", json={"title": "x" * 1000}).json()["task"]
        self.assertEqual(len(task["title"]), smithers.MAX_TASK_TITLE)

    def test_whole_list_replace_is_gone(self):
        r = self.c.post("/api/tasks", json=[])
        self.assertEqual(r.status_code, 405)
        self.assertEqual(len(self.tasks()), 1)

    # --- tasks from email ------------------------------------------------------

    def test_from_email_adds_tasks_with_the_real_sender(self):
        r = self.c.post("/api/tasks/from-email", json={
            "account": "work", "message_id": "m1",
            # A caller cannot set the label: these two fields are ignored.
            "from": "Someone Else <else@example.com>", "subject": "Spoofed",
            "tasks": [{"title": "Referee report for JF", "category": "research",
                       "due": "2026-12-05"},
                      {"title": "Declare conflicts of interest",
                       "category": "research"}]})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["status"], "added")
        self.assertEqual(len(body["tasks"]), 2)
        added = self.tasks()[1:]
        self.assertEqual([t["title"] for t in added],
                         ["Referee report for JF", "Declare conflicts of interest"])
        for t in added:
            self.assertEqual(t["source"], {
                "account": "work", "message_id": "m1",
                "from": "Ada Editor <ada@journal.org>",
                "subject": "Referee request"})
            self.assertFalse(t["completed"])
        self.assertEqual(added[0]["due"], "2026-12-05")
        self.assertEqual(added[1]["due"], "")

    def test_from_email_runs_once_per_message(self):
        payload = {"account": "work", "message_id": "m1",
                   "tasks": [{"title": "Referee report for JF"}]}
        self.c.post("/api/tasks/from-email", json=payload)
        payload["tasks"] = [{"title": "Write the JF referee report"}]
        r = self.c.post("/api/tasks/from-email", json=payload)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "already-processed")
        self.assertEqual(r.json()["tasks"], [])
        self.assertEqual(len(self.tasks()), 2)

    def test_a_deleted_email_task_does_not_come_back(self):
        payload = {"account": "work", "message_id": "m1",
                   "tasks": [{"title": "Referee report for JF"}]}
        task = self.c.post("/api/tasks/from-email", json=payload).json()["tasks"][0]
        self.assertEqual(
            self.c.delete(f"/api/tasks/item/{task['id']}", headers=TOKEN).status_code, 200)
        r = self.c.post("/api/tasks/from-email", json=payload)
        self.assertEqual(r.json()["status"], "already-processed")
        self.assertEqual(len(self.tasks()), 1)

    def test_from_email_refuses_a_message_that_does_not_exist(self):
        payload = {"account": "work", "message_id": "nope",
                   "tasks": [{"title": "Invented"}]}
        r = self.c.post("/api/tasks/from-email", json=payload)
        self.assertEqual(r.status_code, 404)
        self.assertEqual(len(self.tasks()), 1)
        # Not recorded as processed: nothing was added from it.
        self.assertNotIn("nope", self.c.get("/api/tasks/sources").json())

    def test_from_email_needs_at_least_one_usable_task(self):
        for tasks in ([], [{"title": "  "}]):
            r = self.c.post("/api/tasks/from-email", json={
                "account": "work", "message_id": "m1", "tasks": tasks})
            self.assertEqual(r.status_code, 400)
        self.assertEqual(len(self.tasks()), 1)
        self.assertEqual(self.c.get("/api/tasks/sources").json(), [])

    def test_sources_lists_processed_messages(self):
        self.c.post("/api/tasks/from-email", json={
            "account": "work", "message_id": "m1", "tasks": [{"title": "a"}]})
        self.assertEqual(self.c.get("/api/tasks/sources").json(), ["m1"])

    def test_hostile_text_is_stored_as_text(self):
        """The app stores what it is given; the page escapes on display. This
        pins that the sender comes back unchanged for the page to escape."""
        self.c.post("/api/tasks/from-email", json={
            "account": "work", "message_id": "m2",
            "tasks": [{"title": '"><script>alert(1)</script>'}]})
        t = self.tasks()[-1]
        self.assertEqual(t["title"], '"><script>alert(1)</script>')
        self.assertEqual(t["source"]["from"], MESSAGES["m2"]["from"])

    # --- the user's own actions --------------------------------------------------

    def test_complete_needs_the_page_token(self):
        r = self.c.patch("/api/tasks/item/1780327468956", json={"completed": True})
        self.assertEqual(r.status_code, 403)
        self.assertFalse(self.tasks()[0]["completed"])

    def test_complete_and_restore(self):
        r = self.c.patch("/api/tasks/item/1780327468956",
                         json={"completed": True}, headers=TOKEN)
        self.assertEqual(r.status_code, 200)
        t = self.tasks()[0]
        self.assertTrue(t["completed"])
        self.assertTrue(t["completed_at"].startswith(
            smithers.date_cls.today().isoformat()))
        self.c.patch("/api/tasks/item/1780327468956",
                     json={"completed": False}, headers=TOKEN)
        t = self.tasks()[0]
        self.assertFalse(t["completed"])
        self.assertNotIn("completed_at", t)

    def test_edit_changes_only_the_fields_sent(self):
        self.c.patch("/api/tasks/item/1780327468956",
                     json={"due": "2026-12-09"}, headers=TOKEN)
        self.c.patch("/api/tasks/item/1780327468956",
                     json={"title": "write to Andy", "category": "personal"},
                     headers=TOKEN)
        t = self.tasks()[0]
        self.assertEqual((t["title"], t["category"], t["due"], t["completed"]),
                         ("write to Andy", "personal", "2026-12-09", False))
        self.c.patch("/api/tasks/item/1780327468956", json={"due": ""}, headers=TOKEN)
        self.assertEqual(self.tasks()[0]["due"], "")

    def test_edit_rejects_an_empty_title(self):
        r = self.c.patch("/api/tasks/item/1780327468956",
                         json={"title": " "}, headers=TOKEN)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.tasks()[0]["title"], "get back to Andy")

    def test_edit_of_a_missing_task_is_404(self):
        r = self.c.patch("/api/tasks/item/zzz", json={"completed": True}, headers=TOKEN)
        self.assertEqual(r.status_code, 404)

    def test_delete_needs_the_page_token(self):
        r = self.c.delete("/api/tasks/item/1780327468956")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(len(self.tasks()), 1)

    def test_delete_removes_one_task(self):
        added = self.c.post("/api/tasks/add", json={"title": "second"}).json()["task"]
        r = self.c.delete("/api/tasks/item/1780327468956", headers=TOKEN)
        self.assertEqual(r.status_code, 200)
        self.assertEqual([t["id"] for t in self.tasks()], [added["id"]])
        self.assertEqual(
            self.c.delete("/api/tasks/item/1780327468956", headers=TOKEN).status_code, 404)

    def test_a_tick_does_not_erase_tasks_added_meanwhile(self):
        """The page once saved its own copy of the whole list. A tick must
        change one task and leave tasks added since the page loaded."""
        self.c.post("/api/tasks/from-email", json={
            "account": "work", "message_id": "m1", "tasks": [{"title": "new one"}]})
        self.c.patch("/api/tasks/item/1780327468956",
                     json={"completed": True}, headers=TOKEN)
        self.assertEqual([t["title"] for t in self.tasks()],
                         ["get back to Andy", "new one"])

    def test_a_damaged_task_file_reads_as_empty(self):
        smithers.TASKS_FILE.write_text("{not json", encoding="utf-8")
        self.assertEqual(self.tasks(), [])
        smithers.TASKS_FILE.write_text(json.dumps({"a": 1}), encoding="utf-8")
        self.assertEqual(self.tasks(), [])


class PageSafety(unittest.TestCase):
    """The page shows text that strangers wrote. These pin the two rules that
    keep that text from running as script in the page."""

    def setUp(self):
        self.page = TestClient(smithers.app).get("/").text

    def test_email_html_goes_into_a_sandboxed_frame(self):
        self.assertNotIn("el.innerHTML = data.html", self.page)
        self.assertIn("el.appendChild(emailFrame(data.html))", self.page)
        self.assertIn(
            "f.setAttribute('sandbox', 'allow-popups allow-popups-to-escape-sandbox')",
            self.page)
        # Either of these would let an email's script reach the page.
        self.assertNotIn("allow-scripts", self.page)
        self.assertNotIn("allow-same-origin", self.page)

    def test_task_rows_escape_their_text(self):
        for piece in ("${tmEsc(t.title)}", 'value="${tmEsc(t.title)}"',
                      'data-id="${tmEsc(t.id)}"',
                      "${tmEsc(tmSender(t.source.from))}"):
            self.assertIn(piece, self.page)
        self.assertNotIn("${t.title", self.page)
        self.assertNotIn("('${t.id}')", self.page)


if __name__ == "__main__":
    unittest.main()
