
---

## Unconfirmed builds — remind, do not insist

A data build, or a result computed from one, is *unconfirmed* until a second,
independent build reproduces it: different code, written without reading the
first build's code, from the raw sources, compared on observation counts,
summary statistics of every variable, and the headline numbers. Two estimators
reading one dataset agree on whatever that dataset says, so only a second build
of the data itself checks the data.

A second build is not required here. Whether one is worth its cost is the
authors' decision, not yours. Your job is to make sure nobody forgets that a
build is unconfirmed. Say so, in one sentence, at each of these moments:

- a build finishes and its output will be used downstream;
- a file is promoted to `global/` without `--confirmed-by`;
- a number from an unconfirmed build is reported to the human, put in a table
  or figure, or written into `draft/`;
- `/report` or `/handover` runs while unconfirmed files remain;
- at session start, if the hook lists unconfirmed canonical files and the work
  at hand uses them.

The sentence is a reminder, not a request. For example: "This rests on one
build of the panel; no independent build has confirmed it yet." Then carry on
with what you were asked to do. Do not block analysis, do not refuse to
promote, do not repeat the reminder about the same build twice in one session,
and do not argue for a second build unless someone asks your view.

```bash
python3 tools/promote.py --unconfirmed     # canonical files no second build has confirmed
```

When someone does make a second build and it matches, record it:

```bash
python3 tools/promote.py --confirm <file in global/> --by "who built it, with what code, what matched"
```

That appends a row to `data_manifest.md`; the file is confirmed from then on.
If the second build does not match, that is a finding, not noise: say so,
write a state entry, and never average or quietly reconcile the two.

When a second build lives in this repo, keep it independent: its code goes in
its own subproject folder, and it reads only raw inputs and `global/`, never
the first build's outputs. Check that with

```bash
python3 -m tools.provenance --independence <subproject-a> <subproject-b>
```

which lists every edge where one folder's script reads a file the other folder
wrote. A second build can also come from a coauthor in their own tree, or from
a fresh session or subagent told only the spec, not shown the first build's
code.
