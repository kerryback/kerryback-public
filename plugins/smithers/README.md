# smithers

A personal email and calendar desk.

Your inbox split into what actually needs a reply, a seven-day calendar, a task
list, and a Compose tab. Claude reads your Gmail and Calendar through a local
connector, writes an overview of what's ahead, and parks drafted replies in
Compose for you to review.

## Install

```
/plugin marketplace add kerryback/kerryback-public
/plugin install smithers@kerryback-public
```

Then ask what's on your plate, or invoke `/smithers`.

## Requirements

Python, and a Google account. First run walks through connecting Gmail and
Calendar; tokens are stored in `~/.smithers` on your own machine.

## What Claude can and can't do

This is the part worth reading before you use it.

| Claude can | Left to you |
| --- | --- |
| read your mail and calendar | send mail |
| draft a reply into Compose | edit or delete a calendar event |
| add an event, propose a calendar change | apply a proposal |
| add a task it finds in an email | tick, edit, or delete a task |

Sending, editing, deleting, and applying stay your actions, in the app, by your
click, because a mistaken send can't be recalled and a deleted event takes
someone else's time with it. Claude gets everything ready; you press the button.
The task list follows the same rule: Claude adds to it, and a task is done when
you say it is.

The app runs on your machine, where Claude's shell can reach it, so this rests on
three layers, and none of them is airtight:

1. The skill's instructions list the routes behind those buttons and tell Claude
   never to call them.
2. A PreToolUse hook in this plugin denies tool calls aimed at those routes. It
   matches the text of the call, so a request built to hide the path can get
   past it.
3. The app answers those routes with 403 unless the request carries a token that
   is made fresh at each launch and placed in the page your browser loads. That
   stops a stray request; it does not stop a caller that reads the page first.

The Chat tab's Send and New chat buttons are on the same list. Each message
starts a Claude Code run on your machine, so the route needs the page token (no
other web page can start one) and the hook blocks it (an agent cannot start
another agent).

If you restart the app while the page is open, reload the page before you press
Send, Apply, Edit, Delete, or a Chat button, or tick a task.

## Using it

The app runs at <http://127.0.0.1:8020>. Opening Smithers is itself the request
for a briefing: Claude reads the last few days of mail and the coming week and
publishes a fresh overview — what needs a reply, what's scheduled, what's
outstanding — without being asked. While it is writing, the Overview tab says so,
so yesterday's briefing is never mistaken for today's. Asking for a briefing at
any other time does the same thing.

The same pass looks for tasks. A task is work that an email asks you to do
beyond a reply: a referee report, a form to sign, a letter to write. Claude puts
each one on your task list with its due date, when the email states one, and the
sender's name, which opens the email. An email that only needs a reply is not a
task; it stays in the briefing's reply list.

Your open tasks are at the top of the Overview, above the briefing, with the
nearest due date first. Tick a task when it is done. It moves to "completed
today", where you can untick it. The Tasks tab holds the same list: add your own
tasks there, change a title, a due date, or a category, or delete a task. Only
you complete, edit, or delete a task. Each email is turned into tasks once, so a
task you delete does not come back.

The briefing also says what your collaborators committed to the GitHub
repositories you share, since the last briefing on an earlier day. Smithers finds
those repositories itself: any you can reach that has another collaborator and
was pushed to since then. It covers every branch, leaves out your own commits,
and condenses the commit messages; it does not read the changes. It uses your
GitHub login, from `GH_TOKEN`, `GITHUB_TOKEN`, or the `gh` command-line tool, and
only reads. Without a login, the briefing leaves this part out.

"Draft a reply to Dana" writes into Compose. You open it, change what you want,
and send it yourself. "What am I walking into with the 2pm" reads the thread
history behind a meeting and tells you.

The Chat tab lets you ask the same things from inside the app. Each message runs
Claude Code headless (`claude -p`) on your own login, resumed on one session so
the conversation carries on; the reply streams into the tab. New chat starts a
fresh session. The conversation is kept in `~/.smithers/chat.json`.

## Calendar sync (optional)

`scripts/sync_calendars.py` keeps the accounts' Google calendars in sync with
full copies both ways, for the next 60 days. Run it with the app's environment:

    ~/.smithers/venv/bin/python <skill-dir>/scripts/sync_calendars.py --dry-run

Drop `--dry-run` to write. Copies carry no attendees, so they send no
invitations, and each is tagged with the event it came from. The script only adds
copies: when an original moves, changes, or is cancelled, it posts a proposal to
the Calendar tab and you apply it. An event already on both calendars (same
invitation, same title and start, or exactly the same start and end) is not
copied, and a copy you delete is not re-created. Its state is in
`~/.smithers/calendar_sync.json`. It is meant to run on a schedule, before the
morning briefing.

## Where things live

Everything is local: `~/.smithers` holds the state and the Google tokens. Nothing
is uploaded anywhere beyond the Google APIs your own account already talks to.
The check for collaborators' commits reads from GitHub and sends nothing but your
login there.
