# tutor

Builds voice whiteboard tutors for a topic you teach.

```
/plugin marketplace add kerryback/kerryback-public
/plugin install tutor@kerryback-public
```

Start a new session, and run `/tutor:create` (or say "make a tutor for <topic>"),
pointing at your slides, notebooks, or code. The skill clones [tutor-starter](https://github.com/kerryback/tutor-starter)
to `~/repos/tutors`, builds the tutor, and stops for your approval at a review page,
a local try, evals, and the deploy. If you already have an older clone there, it
asks to update it first.

The review page shows each module's teaching script by topic: what the tutor
explains, the worked example, and the practice. Edit a topic, add one, or move
topics, and say "done"; Claude then refreshes the tutor's own notes for each
topic you changed and recomputes the worked results with the tutor's tools.

Students can interrupt the tutor at any point: while it thinks or speaks, the
Pause button becomes Interrupt, which stops the voice and opens the microphone.

On the whiteboard, a small hand with a marker writes each board item in step
with the voice: the tutor says a sentence, the hand writes what the sentence
introduced, and the voice goes on when the hand has finished. A drawn face
mouths the tutor's words, using the time of each sound from the Kokoro voice.
An older clone gets both when it is updated; `/tutor:create` and `/tutor:edit`
offer the update.

From version 5.2.0 the board has a plainer look. The lettering is Patrick
Hand, the title is navy with a thin rule, the hand is smaller and holds a
marker, and the board's frame is thin.

From version 5.3.0 the face is a portrait in color: a woman, to match the
voice, with glasses, on a shaded tile. The hand has her skin tone. The colors
are CSS variables (`--face-skin`, `--face-hair`, `--face-bg1` and the rest,
listed at the top of `engine/static/face.js`), so you can change them in
`engine/static/index.html`; `--face-glasses: none` takes the glasses off.
This version also makes an intro speak while the hand writes (the voice could
stop after its first sentence), and the home app shows the sign-in page to a
cookie whose account is disabled or removed.

An older clone gets all of this when it is updated, and a live tutor gets it
when it is deployed again.

The module menu on the board starts with the Introduction, so a student can
hear it again. The board's spreadsheet takes Excel formulas, and a student can
build one by pointing: type `=`, then click a cell or drag across a block, and
its name goes into the formula.

To change a tutor, run `/tutor:edit <tutor>`. It opens a preview of the tutor
with a Note button. Play the tutor as a student; when something should change
(an analogy to add, an example, how explanations are given), press Note, type
or say it, and save. Claude applies each note to the tutor's files, and the
tutor uses the change from its next reply. General rules go in
`<tutor>/content/teacher.md`; notes about one step go into that module's script.

Run `/tutor:help` for a short guide to the plugin: what each skill does, what
you need, and where to start.

Running a tutor needs `ANTHROPIC_API_KEY`. Deploying needs a Railway account (Hobby plan), a domain,
and a mail service. See the tutor-starter README.

## How the tutors work

[Building a voice tutor](https://tutors.kerryback.com/static/how-tutors-work.html) explains the
structure of a tutor (the engine, the agent loop, the prompt, the whiteboard and the spreadsheet)
and the policies behind it, especially which tools to give a tutor.
