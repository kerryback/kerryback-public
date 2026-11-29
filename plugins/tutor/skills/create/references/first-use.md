# First use: check the setup

Run each check, tell the user in one line what it is for, and fix what you
can. Ask the user only for what you cannot do (installing a program needs
their go-ahead; keys are theirs).

The tutors run on macOS, Linux, and Windows. On Windows, Claude Code's shell
is Git Bash, and the scripts run there. Find the system first: `uname -s`
gives `Darwin` (macOS), `Linux`, or `MINGW...`/`MSYS...` (Windows).

| Check | Command | What it means | Fix |
|---|---|---|---|
| The repository | `test -d ~/repos/tutors` | Where every tutor lives | `git clone https://github.com/kerryback/tutor-starter ~/repos/tutors` (ask first) |
| Python 3.11 or later | `scripts/setup.sh` finds it, or says it is missing | Runs the tutors | The user installs it from python.org (on Windows, with "Add python.exe to PATH" ticked) |
| The Python environment | `test -x ~/repos/tutors/.venv/bin/python -o -x ~/repos/tutors/.venv/Scripts/python.exe` | The programs the tutors run on | `scripts/setup.sh` (also installs each tutor's own packages) |
| The page tests | `command -v node` | Needed to test the web pages | Install Node (table below) |
| The API key | `[ -n "${ANTHROPIC_API_KEY:-}${ANTHROPIC_KEY:-}" ]` | The tutor's model, for local runs and evals | The user sets it in their shell |
| Deploying (only before a deploy) | `railway whoami` | Railway runs the tutors; this says who is signed in | Install the CLI (table below) if `command -v railway` finds nothing, or if `railway --version` is below 5. Then the user runs `railway login` (it opens their browser) |

The voice needs no install: espeak-ng comes with the Python packages.

## An older clone

When `~/repos/tutors` exists, check that it is up to date. If
`scripts/topics.py` is missing, the folder is an older tutor-starter clone,
without the review page by topic. This skill's steps need that page.

1. Tell the user that their copy is older than this plugin, and ask to
   update it.
2. With their go-ahead, run `git -C ~/repos/tutors pull --ff-only`. This
   adds the new files and changes nothing they wrote.
3. Teachers who built tutors with the old plugin have their own commits in
   the folder, so the pull will often stop. Then explain that their tutors
   are their own commits and that the update must merge with them. With the
   user's yes, run `git -C ~/repos/tutors pull --no-rebase`.
4. If the merge reports a conflict, stop. Run `git -C ~/repos/tutors merge
   --abort`, which puts the folder back as it was, and ask the user how to
   proceed. Never stash, reset or rebase: those can change or lose their
   work.
5. After the update, run `scripts/setup.sh` again (it installs any new
   packages), then the tests below.
6. Tell the user what to expect. The shared instructions changed, so each of
   their own tutors fails its pinned prompt test. This is not a fault. The
   fix is in the edit skill's references/later-visits.md, "Changing the
   shared parts": run the evals (say the cost first), then pin the new hash.
   Tutors that are already live keep the old instructions until they are
   deployed again. With the user's go-ahead, `scripts/deploy-all.sh` does it.

## A clone without the hand and the face

If `scripts/topics.py` is there but `engine/static/hand.js` is missing, the
clone is older than the hand and the face: a hand with a marker that writes
each board item in step with the voice, and a face that mouths the tutor's
words. This skill's steps work without them, so the update is the user's
choice.

1. Tell the user what the update adds, and ask whether to update now.
2. With their yes, update as in "An older clone" above, steps 2 to 5.
3. Tell the user what to expect. The shared instructions did not change, so
   no pinned prompt test fails. The first local run downloads a new voice
   model (325 MB) and deletes the old one. Tutors that are already live get
   the hand and the face when they are deployed again. At its first start
   after that deploy, a tutor downloads the model, and its voice shows
   "loading" for some minutes, so deploy when no class is using the tutor.
   With the user's go-ahead, `scripts/deploy-all.sh` does it.
4. Before a deploy, the user should try a tutor in the browsers their
   students use, a phone included (`scripts/run.sh <tutor>`).

## A clone with an older look of the board

If `engine/static/hand.js` is there but `engine/static/face.js` does not
contain `fc-tile`, the clone has an older look of the board. There were two:

- The first look: Kalam lettering, a red title, a cartoon face, a hand with a
  pencil, and a wide gray frame. (`engine/static/voice.js` does not contain
  `Patrick Hand`.)
- The plainer look of plugin version 5.2.0: Patrick Hand lettering, a navy
  title, and a face and a hand as navy line drawings.

The update gives the plainer board with a face in color (a woman, to match
the voice, with glasses, on a shaded tile) and a hand in her skin tone. It
also has two fixes: an intro speaks while the hand writes, and the home app
shows the sign-in page to a cookie whose account is disabled or removed. This
skill's steps work with every look, so the update is the user's choice.

1. Tell the user what the update changes, and ask whether to update now.
2. With their yes, update as in "An older clone" above, steps 2 to 5.
3. Tell the user what to expect. The shared instructions did not change, so
   no pinned prompt test fails. No model is downloaded. Tutors that are
   already live keep the older look until they are deployed again. With the
   user's go-ahead, `scripts/deploy-all.sh` does it for the tutors, and
   `scripts/deploy-home.sh` for the home app.
4. The face's colors are CSS variables, listed at the top of
   `engine/static/face.js`. If the user wants another skin tone, hair color,
   tile or no glasses, set the variables on `:root` in
   `engine/static/index.html`.

Install Node with the system's package manager:

| macOS | Windows | Linux (Debian, Ubuntu) |
|---|---|---|
| `brew install node` | `winget install -e --id OpenJS.NodeJS.LTS` | `sudo apt install nodejs npm` |

On another Linux, use its package manager (`dnf`, `pacman`). `sudo` asks for
the user's password, so the user runs that command. If the package manager is
missing (a Mac without Homebrew, a Windows without winget), say so and give
nodejs.org instead of installing a package manager. After a Windows install,
the user opens a new terminal so that `command -v node` finds it.

Install the Railway CLI the same way, with the user's go-ahead:

| macOS | Linux | Windows |
|---|---|---|
| `brew install railway` (`brew upgrade railway` for an old one) | `bash <(curl -fsSL railway.com/install.sh)` | `npm i -g @railway/cli` (needs Node 16 or later), or `scoop install railway` |

`npm i -g @railway/cli` also works on macOS and Linux, and is the way on a Mac
without Homebrew. A new Railway account starts on a 30-day trial with 1 GB of
RAM and a 0.5 GB volume. That is too small for a tutor, which needs about 0.9
GB of RAM and 0.5 GB for its speech models. Deploying needs the Hobby plan ($5
a month, with $5 of usage included), which the user chooses at railway.com.

## The voice

`voice` in `~/repos/tutors/site.toml` chooses who speaks: `"kokoro"` (the
default: free, runs with the tutor) or `"elevenlabs"` (paid; needs
`ELEVENLABS_API_KEY`). An ElevenLabs key in the shell is not used unless the
file says `"elevenlabs"`. Tell the user which voice is set, and change it only
when they ask.

Then run `scripts/test.sh` and report the result in one line ("All tests pass:
the setup works."). If a test fails, find out why before building anything.
