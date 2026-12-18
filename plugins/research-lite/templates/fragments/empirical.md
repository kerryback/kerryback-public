
---

## Spec-first empirics

When a stretch of work turns on a number, freeze the method BEFORE writing the
code that computes it. Write it to `project/global/method_spec.md` and pin every
choice that could move the headline: sample and screens; variable definitions
with timing and lags; the estimator and every baseline's exact construction;
the learner and its hyperparameters; the cross-validation scheme, named
explicitly; winsorization; the evaluation frame and metric; the inference
method.

The numeric parameters live in `workspaces/global/params.py` — import them
rather than retyping them, so a number can never differ because someone typed
the wrong year. Changing that file is a spec change: write a state entry saying
what changed and why.

If the code hits a choice the spec did not settle, do not let it stand on a
private guess: ask, update the spec, and re-run what depended on it. A spec is
also what makes a second build possible — someone building independently works
from the spec, not from the first build's code.
