---
name: create-skill
description: Interview the user, then write the skill. Use when the user wants to create, author or scaffold a skill, turn a repeated workflow or prompt into a skill, or rewrite a skill the agent ignores or follows unpredictably.
---

# Create a skill

A skill exists to wrangle **predictability** out of a stochastic system: the agent
taking the same process every run. Everything below serves that.

Do not draft the skill from the first request. A one-line ask ("make me a skill
for code review") underdetermines almost every decision the skill needs. Interview
first.

Design rules referenced throughout live in [`PRINCIPLES.md`](PRINCIPLES.md).
Read it before step 3.

## Step 1 — Interview

**One question per turn.** Use each answer to choose the next question. Keep every
question short and concretely answerable.

**Open on the behaviour delta:** what the agent does differently once this skill
exists. A skill that restates what the agent already does by default is a no-op,
and one question settles that before anything gets written. Expect the answer to
reshape the rest of the interview.

From there, target whichever uncertainty most changes what gets written:

| Uncertainty | Ask about |
|---|---|
| **Trigger** | How it gets reached: typed by hand, or fired by the agent noticing something. In the user's own words, because those words become the description. |
| **Shape** | Whether there is a sequence with an order that matters, or a set of rules applied at once. |
| **Done** | For each step or rule, how the agent can tell finished from unfinished. Push for something checkable. |
| **Past failures** | What went wrong when they did this by hand, or what a previous version of this skill got wrong. Each answer becomes a guardrail. |
| **Boundaries** | What the skill must not assume about the project — language, layout, tooling, whether files exist. |
| **Scope edges** | What is deliberately outside it. Cheaper to hear now than to prune later. |

Reflect in at most one sentence between questions, on what you inferred or what
is still unclear. Phrase uncertain readings as checks, not conclusions.

Stop interviewing when you can state the behaviour delta, the trigger, the shape
and the completion criteria accurately. If two consecutive answers repeat
themselves, or the user shows impatience or asks what you think, stop and
synthesise.

**Completion criterion:** you can name the behaviour delta in one sentence, and
every step or rule you intend to write has a completion criterion you could check.

## Step 2 — Confirm the spec

State it back, short and structured:

```text
- Name:
- What the agent does differently:
- How it gets triggered:
- Shape: steps / reference / both
- Done means:
- Deliberately out of scope:
```

Ask whether that is accurate before writing anything.

A user who has redirected you more than once has stopped deliberating. At that
point write the skill and let them correct the artifact — a written file is a
cheaper thing to react to than another round of questions. Say that you are
moving ahead, and on what understanding.

**Completion criterion:** the user has approved the spec, or has redirected twice
and you have stated the amended understanding you are writing from.

## Step 3 — Write it

Read [`PRINCIPLES.md`](PRINCIPLES.md) first. Then create the directory and write
`SKILL.md`:

```
<skill-name>/
└── SKILL.md
```

Frontmatter carries `name` (kebab-case, matching the directory) and
`description`. Add `disable-model-invocation: true` when the interview said the
skill is only ever typed by hand — that strips it from the agent's reach and costs
no context load. Consult the target harness's documentation for any further
fields; they vary.

Write the body in the shape the interview settled on. Every step ends on its
completion criterion. Phrase behaviour positively — name the target behaviour
rather than the banned one.

If the body outgrows what stays legible, disclose reference material to a sibling
file named for what it holds, and point at it from `SKILL.md` with wording that
says when to read it.

**Completion criterion:** `SKILL.md` exists, its frontmatter matches the directory
name, and every step in it ends on a checkable condition.

## Step 4 — Prune it

Reread what you wrote against `PRINCIPLES.md`, hunting each failure mode by name:
no-op, duplication, negation, sprawl, premature completion.

Run the no-op test on each sentence *in isolation*: does it change behaviour
versus the agent's default? When a sentence fails, delete the whole sentence
rather than trimming words from it. Be aggressive — most prose that fails should
go rather than be rewritten.

**Completion criterion:** every sentence remaining either changes behaviour or
defines a term the skill uses, and each meaning appears in exactly one place.

## Step 5 — Place it

Where a skill lives decides who can reach it. Ask the user which they want, and
work out the destination from the project rather than assuming one:

- **This project only** — a skills directory inside the project, so it travels
  with the repo and can be reviewed in a pull request.
- **Everywhere, for this user** — the harness's user-level skills directory.

Harnesses differ, and some have no skills mechanism at all. For those, the skill
still works as a document: name its path in the project's agent instructions file
and say when to read it, so an agent without auto-discovery still reaches it.

Confirm the placement worked before reporting done — list the destination
directory rather than assuming the write landed where you intended.

**Completion criterion:** the skill is at a path the target harness reads, and
you have verified the file is there.

## Portability

This skill assumes nothing about language, framework, directory layout, or which
agent is running it. It can be copied into any project by anyone.
