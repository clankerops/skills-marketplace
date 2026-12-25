---
name: yagni
description: Pressure-tests a plan, design, or built artifact against acceptance criteria the caller supplies, returning a keep/cut/defer verdict per element plus criteria that nothing implements; asks for criteria rather than inventing them when none are testable. Use when asked to apply YAGNI, yagni something, cut scope, check for over-engineering or speculative generality; when deciding whether a plan is scoped before work starts; and when a reviewer or review panel is checking work against acceptance criteria.
---

# YAGNI

Every element of a design earns its place by tracing to an acceptance criterion
that can be checked. Elements that trace to nothing are **orphans**. Criteria that
nothing implements are **uncovered**. This skill finds both, names a verdict for
each element, and hands the verdicts to whoever asked. It advises; the human or
calling agent decides and edits.

Taste arguments are out of scope. "Cleaner", "more flexible", "consistent with the
other one" are not evidence, and neither is a reviewer's dislike of an element
that traces to a criterion.

## Step 1 — Collect the criteria; do not author them

Criteria come from the caller: the request, the issue, the plan, the spec, or a
section of the artifact that states its own acceptance criteria. Quote each one and
name where it came from.

A criterion is **testable** when the caller's own words name the observable check
that decides pass from fail — a command to run, a state to inspect, an output to
compare. "Fast enough", "robust", "well designed", "handles errors" name no check.

Two further things count as criteria, because each already carries its check:

- **A live consumer.** Something outside the artifact reads this field, calls this
  function, or depends on this name today. The check is that removing it breaks a
  named consumer. A consumer counts when you can name it; "callers might" is not a
  consumer.
- **An observed failure.** A bug that actually happened. The check is the case that
  reproduced it.

Where criteria are missing, thin, or untestable, the pass stops here. Report what
was supplied, quote the untestable ones, name the decisions you cannot make without
a check, and ask the caller for them. A criterion you wrote yourself will be
satisfied by the artifact you read it from, and every verdict downstream inherits
that circularity.

Done when every criterion is quoted in the caller's words, carries an observable
check, and names its source — or the pass has stopped and asked.

## Step 2 — Enumerate every element

List the elements of the thing under review, one line each. Elements are the parts
that could individually have been left out:

- abstractions, interfaces, base classes, indirection layers
- config keys, options, flags, environment variables, parameters with defaults
- branches for cases not present here — other harnesses, other providers, other
  file layouts, other project types
- dependencies, and files created solely to hold one of the above
- error handling, retries, fallbacks, caches, timeouts
- in a document: each section, each named rule, each row of a table, each list
  item that states a rule of its own

Split to the level at which a part could be removed on its own without touching
its neighbours — the row rather than the table, the option rather than the parser.
Where a coarse and a fine reading are both available, take the fine one and state
the level you chose; the level decides the verdicts.

Done when the count is stated, the split level is named, and no part of the
artifact sits outside the list.

## Step 3 — Verdict each element

Judge each element on two axes. **Justified**: it traces to a criterion from
Step 1 — name which one, and name the element that already serves that criterion
if one does. A criterion needs satisfying once; a second element serving an
already-satisfied criterion is redundant, and redundant elements are orphans.
**One-way door**: leaving it out now forecloses adding it later, because someone
outside cannot be made to move — data already written in the old shape, a contract
a party you do not control already consumes, a permission already granted, a
published name already depended on. Resembling a schema, a protocol, or an API is
not the test; the test is whether a party you cannot migrate is already committed.
A shape nobody has adopted yet is reversible, however formal it looks.

| | reversible later | one-way door |
|---|---|---|
| traces to a criterion | **keep** | **keep** |
| orphan | **cut** | **shape only** |

- **keep** — state the criterion it serves.
- **cut** — an orphan whose absence costs one local edit if the need ever arrives.
  The default verdict for orphans. Deleting is itself reversible: version control
  holds the removed code.
- **shape only** — an orphan behind a one-way door. Do not build it; choose the
  data shape, name, or contract that leaves it addable, and build nothing further.
- **defer** — an orphan a named person or a known future scope will want. Record
  it as a note or issue and write zero code: no hook, no unused parameter, no
  interface with one implementation, no config key nothing reads. Defer is where
  "maybe" goes, so that cut costs nothing to accept.

Done when every element from Step 2 carries exactly one verdict, and every keep
names its criterion.

## Step 4 — Look for uncovered criteria

Walk the criteria, not the elements. For each, name the element that satisfies it
and the check that proves it. Criteria with no element are **uncovered** and are
reported alongside the cuts — YAGNI matches a build to its criteria in both
directions rather than shrinking it.

An element sometimes cuts by the letter of Step 3 while its absence leaves an
unbounded failure — no timeout on a call that can hang, no limit on a loop that can
run away. Report the cut as the rules give it, and raise the hazard as a **question
for the caller**: name what is unbounded and ask whether a criterion covers it. The
caller answers with a criterion or accepts the cut; either way the criteria stay
theirs.

Done when every criterion is paired with an element or listed as uncovered, and
every hazard is either covered by a criterion or raised as a question.

## Step 5 — Report

Hand back, in this order: criteria that were missing or untestable, uncovered
criteria, questions for the caller, then the element verdicts grouped keep / cut /
shape only / defer, each with its criterion or its reason. State the counts.
Recommend; leave the edit and the decision to the caller.

Done when every element and every criterion from the earlier steps appears exactly
once in the report.

---

*Provenance: written while over-designing agent skills — abstractions and options
added for a second caller that never arrived. Each rule here comes from a blind run
that got it wrong first: an element list whose split level silently decided the
verdicts, duplicate elements passing because they did trace to a criterion, a whole
evidence schema mislabelled irreversible, and a pass that invented its own criteria
from the artifact it was judging and then found it fully justified.*
