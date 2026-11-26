# Later visits: changing a tutor

Start with `scripts/test.sh <tutor>`, so you know the state before you change
anything.

| The user wants | Do |
|---|---|
| To change an intro, board line or objective | Open `scripts/review.sh <tutor>` (a tutor built before the review page has no `review.json`: write one with `stop` 2 from its files first), or edit `content/module-intros.md`; rerun the tests and update the prompt hash |
| The teacher edited the teaching scripts on the review page and says "done" | Refresh the topics (below) |
| To add or reorganize modules | Build the change as in ../create/references/build.md (in the create skill), update `review.json`, and show the review page |
| To add or fix a tool | Test it against the user's code first; update `topic.md`, the scripts and `review.json`'s code blocks |
| To check behavior | Evals (cost first), ../create/references/try-and-evals.md |
| To redeploy | ../create/references/deploy.md |

## Refreshing the topics

The teacher changes explanations, worked examples and practice on the review
page (`scripts/review.sh <tutor>`). Refresh only after they say "done", so you
and the page never write one file at once. The full steps are in
../create/references/build.md, "Refreshing the topics". In short:

1. Run `scripts/topics.py stale <tutor>`. It lists each stale or new topic as
   `module N, topic K: <title>`.
2. For each one, run `scripts/topics.py show <tutor> N K` and read the
   teacher's words and the topic's other sections.
3. Write "For the tutor". Compute "Example results" and "Practice answer"
   with the tools. In all three, keep every teaching remark that is already
   there and replace only the numbers and calls. Run
   `scripts/topics.py clear <tutor> N K`.
4. Tag a new topic in `review.json`. After a reorder the tags in
   `review.json` have moved with their topics, but numbers in the text have
   not: run `scripts/topics.py refs <tutor> N` and fix each "part",
   "section", "topic" or "step" number that now points at the wrong topic.
5. For every script that changed, update `tests/test_content.py`, run
   `scripts/test.sh <tutor>`, and pin the new prompt hash.

## Converting a script from the old layout

The review page says "not in the topic layout yet. Ask Claude to convert it."
for a teaching script in the old free-form layout. The layout is in
../create/references/build.md, "The teaching script layout". Convert one
module at a time:

1. Split the script into topics: one explanation with its practice.
2. Move the tool calls and the grading rules to each topic's "For the tutor".
   Move the worked results to "Example results" and the practice answers to
   "Practice answer".
3. Keep the lesson's words. Change only the structure.
4. Give every topic a non-empty "For the tutor" ("No tools in this topic." if
   it uses none).
5. Check that `review/script_file.py` reads the file and writes it back
   unchanged.
6. Tag `review.json` with the topic numbers, run `scripts/test.sh <tutor>`, and
   pin the new prompt hash.

## Changing the shared parts

`engine/`, `instructions/` and `evals/` are shared by every tutor.

- Make the change only if it is right for every tutor. A need only one tutor
  has stays in that tutor's folder.
- Run `scripts/test.sh` (every tutor). A change to `instructions/` changes every
  tutor's prompt, so every pinned prompt test fails until updated: run each
  tutor's evals first (cost first), then update each hash.
- Tell the user which tutors the change reaches, then, with their go-ahead,
  `scripts/deploy-all.sh`. It tests every tutor and stops before deploying if
  one fails.
