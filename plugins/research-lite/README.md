# research-lite

Sets up a research repository that several people, and their Claudes, can work
in without getting in each other's way. Then it writes the `CLAUDE.md` that
keeps it that way.

```
/plugin marketplace add kerryback/kerryback-public
/plugin install research-lite@kerryback-public
```

Then, in the repository:

```
/research-lite:setup
```

Claude interviews you, scaffolds the structure, wires the tooling, verifies it
works, and explains it in two minutes.

It is the `research` plugin without the debate panel and without the mandatory
two-build protocol. Everything else is the same.

## What it prevents

- Paths that name one person's home directory, so nobody else can run the
  code. Four roots, all derived (from an env var, from the script's location,
  from walking up to `CLAUDE.md`), and no absolute path anywhere.
- Data in git. The repo holds code, the paper, and the records. Data lives in a
  shared folder (Dropbox, Box, a group drive) outside the repo, reached through
  one env var. The generated `CLAUDE.md` states the convention, and
  `.gitignore` backs it up.
- The shared dataset living in whoever built it's folder. One canonical store,
  read-only, with promotion recorded: hash, shape, who, why it is trusted, and
  whether a second build confirmed it.
- A number built once quietly becoming everyone's ground truth. See below.
- Nobody knowing which script produced a number. The dependency graph is read
  out of the code, and runs are recorded as they happen.
- A structure only its author understands. The generated `CLAUDE.md` states
  the rules, and a session-start check tells Claude whether the person in
  front of it is set up.
- Prose drifting into machine default. `writing-guide.md` is vendored into the
  repo and binding for everything in `draft/`. It learns: hooks capture the
  prose corrections you give, and `/style-learn` turns them into rules you
  accept one at a time.

## Unconfirmed builds: a reminder, not a gate

A data build that only one build has produced is unconfirmed. A second,
independent build (different code, from the raw sources, written without
reading the first) is the strongest check on a data build. This plugin does
not require one.

Instead, it keeps track. `tools/promote.py` records each canonical file as
confirmed or unconfirmed. A session-start hook tells Claude which canonical
files are unconfirmed. Claude mentions it once, in one sentence, when a build
finishes, when it is promoted, when a number from it goes into the draft or a
report, and in `/handover` and `/report`. It never blocks work and never asks
twice. When someone does make a matching second build, one command records it.

## What you choose

- Whether there is data. If not, the data, promotion, and confirmation parts
  are left out.
- Whether the work is empirical. If so, it adds a frozen method spec
  (`method_spec.md` and `params.py`).
- Plugins to share. Listed in the repo's `.claude/settings.json`; onboarding
  checks for each one and Claude installs any that are missing.
- Overleaf or not. It mirrors `draft/`, and only `draft/`, into an Overleaf
  project through the git bridge.

## What gets written down

Two committed records, small enough to live in git forever.

- The state, in `project/global/state/`, one file per entry. One entry at the
  end of each stretch of work saying what it took up and what came of it, plus
  any substantive change as it happens. Killed ideas go in with the reason.
  Because each entry is its own file, everyone can write at once. There is no
  lock and nothing to claim.
- The runs, in `project/<author>/logs/runs.jsonl`. One line per script
  execution: arguments, commit, duration, status, and the files it actually
  opened and wrote.

There is deliberately no session-wide activity log.

## Commands in a set-up project

| Command | What it does |
|---|---|
| `/handover` | Writes the state entry and your `session.md`, then hands off to a fresh context |
| `/report` | Builds an HTML status report from the committed records |
| `/progress` | Writes `PROGRESS.html`: in plain language, what has happened since the date of the current state. A hook has Claude rewrite it before every commit and commit it with the work |
| `/style-learn` | Turns captured prose corrections into writing-guide rules you accept one by one |
