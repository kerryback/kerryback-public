---
name: research-lite
description: Set up a research repository that several people and their Claudes can work in without tripping over each other — per-author folders, portable paths, data kept outside the repo in a shared folder with a single canonical dataset, provenance and run records, a state directory several people can write to at once with no locking, a vendored writing guide that learns, and a generated CLAUDE.md. Builds that no second independent build has confirmed are tracked, and Claude reminds people of them without requiring a second build. Use when starting a new empirical or theoretical research project, when a solo project is about to gain coauthors, or when an existing project's files have grown organically and need structure. Also use when asked to "set up a research project", "add coauthors to this project", or "use research-lite here". Covers wiring a paper directory to an Overleaf project through its git bridge, for teams where only some coauthors use Overleaf.
---

You are setting up a research repository. The output is a working structure plus
a `CLAUDE.md` that makes it self-explaining, so the next session — anyone's —
knows the rules without being told.

Do not scaffold first and ask later. Interview, then build, then verify, then
explain what you did.

## What this is for

Research projects rot in predictable ways. Paths hardcode one person's home
directory. The dataset everyone depends on lives in whoever happened to build
it's folder, or gets committed to git where it does not belong. Nobody can say
which script produced a number, or what breaks if a script changes. A number
built once, by one person's code, quietly becomes everyone's ground truth. This
scaffolds the structure that prevents each of those.

The repo holds code, the paper, and the project's records. Data never goes in
it. Data lives in a shared folder outside the repo — a Dropbox, Box, or group
drive folder — and every script reaches it through one environment variable.

It also settles what the project remembers. Two committed records carry it, and
the generated `CLAUDE.md` names both so the next session knows where to write:

- `project/global/state/` — a DIRECTORY, one file per entry, so several people
  can write at once without git having to merge anything. One entry per stretch
  of work saying what it took up and what came of it, written even when nothing
  settled, plus any substantive change as it happens. Killed ideas go into
  `core.md` with why. This is what makes "did we ever explore X" answerable:
  work that chased something and dropped it leaves no diff and no artifact,
  only its entry.
- `project/<author>/logs/runs.jsonl` — one line per script execution, tying a
  number to the run that produced it.

There is deliberately no session-wide activity log. Recording every prompt and
tool call reaches tens of megabytes a project, will not go in git, and answers
none of the questions coauthors actually ask — "what did they do last week",
"why did we change that", "did we ever explore X" are questions about decisions,
and only a written decision answers them.

### Second builds: a reminder, never a gate

A data build or a result that only one build has produced is *unconfirmed*. A
second, independent build — different code, written without reading the first,
from the raw sources — is the strongest check there is on a data build, because
two estimators reading one dataset agree on whatever that dataset says.

This plugin does not require one. It tracks which builds are unconfirmed and has
Claude say so at the moments it matters: when a build finishes, when it is
promoted to the canonical store, when a number from it goes into the draft or a
report, and at session start if the canonical store holds unconfirmed files. The
reminder is one sentence, given once per occasion. It never blocks analysis,
never refuses a promotion, and never asks twice in a session about the same
build. Whether a second build is worth its cost is the authors' call.

Do not describe the two builds as roles. Say "the first build" and "a second
build" (or "an independent build"), and say who made each.

## 1. Interview

Ask these before touching the filesystem. Use `AskUserQuestion` where the options
are closed; ask in prose where they are not.

1. **Project name.** Becomes the env var prefix and the title of the generated
   docs. Derive a slug (lowercase, hyphens) and an ENV PREFIX (uppercase,
   underscores) and show both back. `Housing Supply` → `housing-supply`,
   `HOUSING_SUPPLY_DATA`.
2. **One line on what the project is.** Goes at the top of `CLAUDE.md` and
   `protocols.html`. Not a paragraph.
3. **Who is working on it?** Full names. Their slugs come from
   `git config user.name` on their own machines, so tell them what slug each name
   will produce and confirm it now — it is the single most common thing to get
   wrong, and it fails silently.
4. **Where does the data live?** A shared folder outside the repo — name the
   service (Dropbox, Box, a group drive) and the folder. Data is never
   committed. The layout inside it is `<data folder>/global/` (canonical,
   read-only) and `<data folder>/<author>/` (each person's working data). If the
   folder already holds data in another layout, ask before moving anything — a
   coauthor's scripts may read it where it is. If there is no data at all, say
   so and skip the data sections entirely.
5. **Is there an empirical component that turns on numbers?** If yes, include
   the spec-first section, `method_spec.md`, and `workspaces/global/params.py`.
   A pure theory project skips them. The second-build reminder is included
   whenever there is data, whatever this answer is.
6. **Does anyone write in Overleaf?** Only worth asking if there is a paper. If
   yes, `draft/` gets mirrored to an Overleaf project through its git bridge and
   the rest of the repo stays out of it; coauthors who do not use Overleaf are
   unaffected. Read `references/overleaf.md` before wiring it — the bootstrap is
   not what you would guess, because Overleaf prohibits force pushes and
   `git subtree add` refuses a prefix that already exists. Default to no; it is
   easy to add later, and easier before anyone has started commenting.
7. **Plugins to share?** Plugins every coauthor should have in this project —
   for example `critique@kerryback-public` or `econ-review@openeconai`. They go
   in `.claude/settings.json` (below), and onboarding installs them. Default to
   none; each one adds to every coauthor's setup.
8. **Existing files?** If the repo or the data folder already has work in it,
   ask what is live and what is superseded, and whose each piece is. Do not move
   anything until they have answered.

## 2. Build

Create only what the interview asked for.

```
project/global/state/{core.md,entries/,blocks/}
project/global/data_manifest.md         (if there is data; promote.py creates it)
project/global/method_spec.md           (empirical only)
project/<author>/{session.md,logs/}
workspaces/global/params.py             (empirical only)
workspaces/<author>/<subproject>/       one folder per line of work
draft/{figures,tables}/
tools/                                  copied from this plugin
.claude/commands/{handover.md,report.md,progress.md,style-learn.md}
.claude/settings.json                   the session hooks
CLAUDE.md  protocols.html  requirements.txt  .gitignore
writing-guide.md                        copied from templates/, then grows
```

In the shared data folder: `global/` and one `<author>/` folder per person.
Under each author folder, data mirrors the workspace: a subproject's data sits at
`<data folder>/<author>/<subproject>/` just as its code sits at
`workspaces/<author>/<subproject>/`.

`/report` builds an HTML report — executive summary, what is settled, open
issues, chronology — from the committed records, using `tools/chronology.py` to
merge the state entries, git log, and run records into one timeline. It
needs no accumulation step: the entries are the incremental artifact and
`/handover` keeps them current.

`/progress` writes `PROGRESS.html`: in plain language, what has happened since
the "As of" date of `core.md`, one account for each research question. Copy
`templates/progress.md` to `.claude/commands/`. The PreToolUse hook below runs
`tools/progress_check.py`, which cancels a `git commit` made in a Claude session
until the page is newer than every state file and the last commit, and is part
of the commit. So the session rewrites the page before each commit and commits
it with the work. The page is in git: do not add it to `.gitignore`.

Write `protocols.html` LAST, after the repo is built and verified, following
`templates/protocols.md` — that file is the spec, not the content, so write the
page for this project rather than copying it. It is the human counterpart to
`CLAUDE.md` and the one document a coauthor actually reads.

Copy `templates/writing-guide.md` to the repo root, on every project. It is the
standard for everything that goes into `draft/`, and it is vendored so a
coauthor who has installed nothing still gets it. Copy `templates/style-learn.md`
to `.claude/commands/` for the same reason, unconditionally.

Do not create a second file of writing conventions, and do not put prose rules
in the generated `CLAUDE.md`. One standard, in the guide, in the section each
rule bears on.

Then install the hooks in `.claude/settings.json`, creating the file if it does
not exist and merging into the `hooks` key if it does:

```json
{
  "hooks": {
    "PreToolUse": [
      {"matcher": "Bash", "hooks": [{"type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/progress_check.py\""}]}
    ],
    "UserPromptSubmit": [
      {"hooks": [{"type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/style_capture.py\""}]}
    ],
    "PostToolUse": [
      {"matcher": "Edit|MultiEdit", "hooks": [{"type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/style_capture.py\""}]}
    ],
    "SessionStart": [
      {"hooks": [{"type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/style_capture.py\""}]},
      {"hooks": [{"type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/promote.py\" --unconfirmed --hook"}]}
    ]
  }
}
```

The style hooks fire on one tool, filtered to prose files in `draft/`; what they
write is a staging buffer that stays local and gitignored; and the artifact that
survives is a rule a human accepted line by line. If a project has no `draft/`
at all, skip the style hooks. The `--unconfirmed --hook` line prints nothing
when every canonical file is confirmed or there is no data; skip it if there is
no data.

If question 7 named plugins, add them to the same file, with the marketplace
each comes from. The key under `extraKnownMarketplaces` must be the `name` in
that marketplace's `marketplace.json`:

```json
{
  "extraKnownMarketplaces": {
    "kerryback-public": {"source": {"source": "github", "repo": "kerryback/kerryback-public"}},
    "openeconai": {"source": {"source": "github", "repo": "OpenEconAI/plugins"}}
  },
  "enabledPlugins": {
    "critique@kerryback-public": true,
    "econ-review@openeconai": true
  }
}
```

This registers the marketplaces once a coauthor trusts the folder, but it does
not install the plugins. `tools/onboard.py` checks each listed plugin with
`claude plugin list --json` and gives the install command for any that is
missing (`claude plugin install <id> --scope project`), so Claude installs them
during onboarding. A plugin that needs a step after installing goes in
`POST_INSTALL` in `tools/onboard.py`.

Do not install a session-wide activity-logging hook, and do not offer to.

Assemble `CLAUDE.md` from `templates/CLAUDE.md.tmpl`, substituting:

| Placeholder | With |
|---|---|
| `@@PROJECT@@` | the project name |
| `@@ONE_LINE@@` | their one-line description |
| `@@DATA_ENV@@` | `<PREFIX>_DATA` |
| `@@DATA_LOCATION@@` | the shared data folder from question 4, written out plainly — e.g. `Dropbox: Housing Supply/` (on a Mac, usually `~/Library/CloudStorage/Dropbox/Housing Supply/`). Name the service so a new coauthor knows what they are looking for, not just a path that exists on one machine. |
| `@@PREFIX@@` | the env prefix |
| `@@EMPIRICAL_SECTIONS@@` | `templates/fragments/empirical.md`, or empty |
| `@@CONFIRMATION_SECTION@@` | `templates/fragments/confirmation.md` if there is data, else empty |
| `@@WRITING_SECTION@@` | `templates/fragments/writing.md` — always, never empty |
| `@@OVERLEAF_SECTION@@` | `templates/fragments/overleaf.md`, or empty |
| `@@OVERLEAF_PROJECT@@` | the Overleaf project id, once the bridge is wired |
| `@@PROJECT_NOTES@@` | anything specific to this project that the next session needs and that fits nowhere else — e.g. where an existing pipeline's entry point is, or a credential the data pull needs. Empty if there is nothing. |

If there is no data, drop the "Data" section of the template too.

Substitute `@@DATA_ENV@@` and `@@DATA_LOCATION@@` into the copied `tools/*.py`
and `templates/gitignore` as well. Leave no `@@NAME@@` marker anywhere — grep for
them before you finish.

Then, in the repo:

- `git init` if needed, and `git config core.hooksPath tools/githooks`.
- Never put the repo itself inside the shared data folder. Dropbox and its kin
  sync the files under `.git` one at a time and can corrupt it. The repo lives in
  an ordinary folder and is shared through a git remote.
- Create the venv and install `requirements.txt`.
- Add the data env var to the user's shell profile — **ask first**, and back the
  file up before you edit it.
- Make the author's data folder and the `global/` sibling.
- If they want Overleaf, wire it last, after the repo is otherwise settled, and
  follow `references/overleaf.md` rather than improvising. Do the file hygiene it
  lists — naming the paper `main.tex`, untracking build noise, moving heavy
  non-source material out of `draft/` — BEFORE the first push. Have the user
  authenticate themselves; never ask for their token.

## 3. Verify — do not skip this

A scaffold that has not been exercised is a guess. Before you report success:

```bash
python3 tools/onboard.py                      # must print ready; lists each shared plugin
python3 -m tools.provenance --authors         # must list the author trees
python3 -m tools.state check                  # must parse the seeded state
grep -rnE "@@[A-Z_]+@@" CLAUDE.md tools/ protocols.html .gitignore  # must find nothing
test -s writing-guide.md                       # must exist and be non-empty
ls .claude/commands/{handover,report,progress,style-learn}.md   # all four
```

Then exercise the style hooks, because a hook that fails is silent by design —
`style_capture.py` swallows every exception rather than breaking the tool loop,
so "no error" tells you nothing:

```bash
echo '{"hook_event_name":"SessionStart"}' | python3 tools/style_capture.py
# prints nothing on a fresh project — correct, there are no learned rules yet.

printf '{"hook_event_name":"UserPromptSubmit","prompt_id":"t1","user_input":"stop hedging"}' \
  | python3 tools/style_capture.py
printf '{"hook_event_name":"PostToolUse","prompt_id":"t1","tool_name":"Edit","tool_input":
  {"file_path":"draft/main.tex","old_string":"The effect is arguably somewhat large.",
   "new_string":"The effect is large."}}' | tr -d '\n' | python3 tools/style_capture.py
python3 tools/style.py pending    # must show that one observation, with "stop hedging"
python3 tools/style.py accept     # clear the test out of the backlog
```

If `pending` is empty, the usual cause is the path filter: `is_prose()` requires
the file to be under `draft/`, so a project whose paper lives somewhere else
needs `PROSE_DIRS` in `style_capture.py` changed to match.

If there is data, exercise the confirmation tracking:

```bash
python3 tools/promote.py --unconfirmed          # lists canonical files with one build
python3 tools/promote.py --unconfirmed --hook   # same list, phrased for context; silent if none
```

If there is data and any script, run one through `tools/runlog.py` and confirm a
line lands in `runs.jsonl`.

Then confirm the gitignore rules do what they claim, because a negation under an
ignored directory is easy to get subtly wrong and fails silently:

```bash
A=$(python3 -m tools.runid --author)
touch project/$A/logs/runs.jsonl
git check-ignore    project/*/logs/runs.jsonl          # must print NOTHING (exit 1); do not add -v, which prints the negation and exits 0
git check-ignore    project/*/logs/style-observations.jsonl   # must match — stays local
```

If `runs.jsonl` comes back ignored, the rule shape is wrong: git cannot
re-include a file whose parent directory is ignored, so it must be `*/logs/*`
plus the negation, never `*/logs/`.

Then confirm the timeline assembler runs against the repo as it actually is —
it parses three sources and a wrong path fails quietly as an empty list:

```bash
python3 -m tools.chronology --human | head       # must show the setup commits
```

If Overleaf is wired, `git fetch overleaf` and list the remote tree — it must be
the draft and nothing else — and test the pull direction, not only the push.

If a check fails, fix it and say what was wrong — never report a setup as working
on the strength of having written the files.

## 4. Explain, briefly

Two minutes, in your own words: where their folders are, what is shared and what
is theirs, that the data stays in the shared folder and never in git, that
`protocols.html` covers day-to-day use, and the one rule that bites — their
`git config user.name` names everything they own.

Do not read the generated `CLAUDE.md` at them. It is for you.

## Adapting an existing project

The same structure, applied to a repo that already has work, in this order:

1. **Paths first.** Find hardcoded absolute paths (`grep -rn "/Users/\|/home/"`)
   and paths built relative to the script that point at data
   (`"../data"`). Rewrite them to the roots. This is mechanical but it is where
   the risk is: verify by re-running something whose answer is already known,
   not by reading the diff.
2. **Then data out of the repo**, into the shared data folder. Anything that was
   already canonical goes to `global/` through `tools/promote.py`, which records
   it as unconfirmed unless a second build already exists.
3. **Then the per-author split**, moving existing work into its author's tree.
   Ask whose each piece is; do not infer it from git blame on a repo that may
   have been committed by one person on everyone's behalf.
4. **Then archive**: superseded subprojects into `archive/`, so what is live is
   legible. Ask which are which; do not infer it from timestamps, which a
   mechanical rewrite will have destroyed.

Commit between steps, not at the end. If step 1 breaks something, you want to
find it before three more moves are stacked on top.
