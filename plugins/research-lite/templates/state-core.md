# Current state — @@PROJECT@@

As of <date>. Every entry dated that day or earlier is folded in.

This file is the current state of the project: what has been done, what needs
to be done, and what nobody has checked. It is rewritten in place and holds no
history. Progress is the entries in `entries/` dated after the "As of" line:

    python3 -m tools.state show --kind entries --since <the day after "As of">

`PROGRESS.html` in the repo root tells the same progress in plain language. A
Claude session rewrites it before each commit and commits it with the work, so
a pull brings it; `/progress` rewrites it on request.

How to keep it current:

- An entry opens with one short paragraph in plain language: what was taken
  up and what came of it, with no file names and no symbols. The detail
  follows. That paragraph is what a coauthor reads as progress.
- To fold progress in (step 3 of `/handover`, or whenever someone asks): move
  each later entry's result into "Done", delete or change the "To do" items it
  answers, add what it left unchecked, and set the "As of" line to today.
- An entry written on the "As of" date after the fold goes into this file in
  the same commit, so the "As of" line stays true.
- "Done" lists results that are established. "To do" lists what is open. A
  result that rests on an unchecked proof or on one build can be in "Done";
  it is then also in "Not yet checked".
- Status lists live here and nowhere else: not in the draft, and not in a
  file of their own.

The state is a directory so that several people can write at once:
`entries/` has one file per dated entry (never edit another author's), and
`blocks/` has one file per topic block. This file is the one shared file.
Create an entry with `python3 -m tools.state new "what changed"`, and write
one even when nothing settled: "we took up X and dropped it, because Y" exists
nowhere else.

## Thesis

<One paragraph: the claim, and the test that would kill it. Say "not settled"
until a round settles it.>

## <A research question>

<One section like this for each research question the project works on. Add,
split and merge them as the project moves.>

### Done

<Results that are established, each with where it is written up or which entry
recorded it.>

### To do

<What is open on this question, most important first.>

## Not yet checked

<Proofs no coauthor has checked, and results that rest on one build of the
data or one run of the code.>

## Killed ideas

<What was tried and abandoned, WITH the reason. This section earns its keep the
day someone proposes one of them again.>
