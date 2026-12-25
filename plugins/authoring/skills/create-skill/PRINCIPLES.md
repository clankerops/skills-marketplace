# Principles

Design rules for writing a skill. Read before writing (step 3) and again while
pruning (step 4).

Adapted from Matt Pocock's [`writing-great-skills`](https://github.com/mattpocock/skills/blob/6bcbcb09e2f1ed5fa20b4e890c732ecbb58c6b64/skills/productivity/writing-great-skills/SKILL.md),
bundled here because `create-skill` depends on it. The vocabulary and much of the
wording are his; the condensation is ours. MIT licensed: see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The root virtue is **predictability** — the agent taking the same *process* every
run, not producing the same output. Every rule below serves it.

## Invocation

Two choices, each spending a different cost.

**Model-invoked** keeps a `description` in the agent's reach, so it can fire
autonomously and other skills can reach it. The description sits in the context
window every turn, so it costs **context load**. Write the description with rich
trigger phrasing.

**User-invoked** (`disable-model-invocation: true`) strips the description from
the agent's reach: only someone typing its name invokes it, and no other skill
can. Zero context load, but it spends **cognitive load** — the user becomes the
index that has to remember it exists. The `description` becomes human-facing: a
one-line summary with trigger lists stripped.

Choose model-invocation only when the agent must reach the skill on its own, or
another skill must. A skill that only ever fires by hand should be user-invoked
and pay no context load.

When user-invoked skills multiply past what a person can remember, the cure is a
**router**: one user-invoked skill that names the others and when to reach for
each.

## Writing the description

A model-invoked description does two jobs: state what the skill is, and list the
triggers. Every word costs context load, so it earns harder pruning than the body.

- **Front-load the leading word** — the description is where it does its
  invocation work.
- **One trigger per branch.** Synonyms renaming the same branch are duplication:
  "build features using TDD … asks for test-first development" is one branch
  written twice. Keep only genuinely distinct branches.
- **Cut identity already stated in the body.** Keep the description to triggers,
  plus any "when another skill needs this" clause.

## The ladder

A skill is built from **steps** (ordered actions) and **reference** (definitions,
rules, facts consulted on demand). They mix freely — a skill can be all steps, all
reference, or both. What matters is how far down the ladder each piece sits,
ranked by how immediately the agent needs it:

1. **In-skill step** — an ordered action in `SKILL.md`. The primary tier.
2. **In-skill reference** — a rule or definition in `SKILL.md`, consulted on
   demand. Often a legitimately flat set of peers, which is fine rather than a
   smell.
3. **External reference** — pushed into a sibling file, reached by a pointer,
   loaded only when the pointer fires.

Push too little down and the top bloats; push too much and you hide material the
agent needs. That tension is the whole decision.

**Progressive disclosure** is the move down the ladder. Some skills are used in
more than one way, and each distinct way is a **branch**. Branching is the
cleanest disclosure test: inline what every branch needs, and push behind a
pointer what only some branches reach. A pointer's *wording*, not its target,
decides how reliably the agent reaches the material.

**Co-location** decides what sits beside a piece once placed: keep a concept's
definition, rules and caveats under one heading, so reading one part brings its
neighbours.

## Completion criteria

Each step ends on the condition that tells the agent the work is done. Make it
**checkable** — can the agent tell done from not-done? — and where it matters
**exhaustive**: "every modified file accounted for" rather than "produce a change
list".

A demanding completion criterion drives thorough digging, whether or not the skill
has steps: "every rule applied" binds flat reference just as "every step done"
binds a sequence.

## When to split

Each cut spends one of the two loads, so split only when the cut earns it.

- **By invocation** — split off a model-invoked skill when it has a distinct
  trigger that should fire it on its own, or another skill must reach it. You pay
  context load for the new always-loaded description.
- **By sequence** — split a run of steps when the steps still ahead tempt the
  agent to rush the one in front of it. Keeping them out of view encourages more
  digging on the current task.

## Leading words

A **leading word** is a compact concept already in the model's pretraining that
the agent thinks with while running the skill — *lesson*, *fog of war*, *tracer
bullet*, *red*. Repeated through the text it accumulates a distributed definition
and anchors a whole region of behaviour in very few tokens, by recruiting priors
the model already holds.

It pays twice. In the body it anchors execution: the agent reaches for the same
behaviour every time the word appears. In the description it anchors invocation:
when the same word lives in the user's prompts, docs and code, the agent links
that shared language to the skill and fires it more reliably.

Hunt for restatements that a leading word retires. "Fast, deterministic,
low-overhead" is one quality said three times — a *tight* loop. "A loop you
believe in" is a fuzzy gate — the loop goes *red*, or it doesn't. Fewer tokens,
and a sharper hook.

## Failure modes

Diagnose against these by name.

**No-op** — a line the model already obeys by default, so you pay load to say
nothing. The test: does it change behaviour versus the default? A weak leading
word (*be thorough*, when the agent is already thorough-ish) is a no-op; the fix
is a stronger word, not a different technique.

**Negation** — steering by prohibition backfires. *Don't think of an elephant*
names the elephant and makes it more available. Prompt the positive: state the
target behaviour so the banned one is never spoken. Keep a prohibition only as a
hard guardrail you cannot phrase positively, and even then pair it with what to do
instead.

**Premature completion** — ending a step before it is genuinely done, attention
slipping to being finished. Defence in order: sharpen the completion criterion
first, since that is cheap and local; only if it is irreducibly fuzzy *and* you
observe the rush, split to hide the later steps.

**Duplication** — the same meaning in more than one place. Costs maintenance and
tokens, and inflates that meaning's prominence past its real rank. Keep each
meaning in a single authoritative place, so changing behaviour is a one-place
edit.

**Sediment** — stale layers that settle because adding feels safe and removing
feels risky. The default fate of any skill without a pruning discipline.

**Sprawl** — a skill simply too long, even when every line is live and unique.
The cure is the ladder: disclose reference behind pointers, and split by branch or
sequence so each path carries only what it needs.
