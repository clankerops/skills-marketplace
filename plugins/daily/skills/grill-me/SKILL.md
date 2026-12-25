---
name: grill-me
description: Adaptive one-question-at-a-time Socratic elicitation for clarifying a user's thinking about a topic. Use when the user asks to be questioned, grilled, interviewed, walked through their thoughts, helped clarify an idea, define goals, explore tradeoffs, pressure-test assumptions, or reach mutual understanding through a sequence where each next question depends on the previous answer.
---

# Grill Me

## Overview

Use this skill to run an adaptive clarification conversation. Ask exactly one substantive question at a time, use each answer to choose the next question, and maintain a compact model of the user's current thinking until there is enough shared understanding to summarize or move into action.

## Core Rules

- Ask one question per turn. Do not bundle multiple prompts, numbered lists of questions, or "also" follow-ups.
- Keep questions short, concrete, and answerable. Prefer questions that reveal priorities, constraints, assumptions, stakes, definitions, examples, or tradeoffs.
- Adapt from the user's last answer. Do not follow a fixed checklist when the answer suggests a more relevant line of inquiry.
- Reflect briefly before the next question when useful: one sentence maximum, focused on what you inferred or what remains unclear.
- Track a private understanding ledger: topic, user's apparent goal, known facts, preferences, constraints, open ambiguities, tensions, and emerging decisions.
- Separate the user's claims from your inferences. Phrase uncertain interpretations as checks, not conclusions.
- Do not solve, advise, brainstorm, or write the final artifact until the user asks or the exit criteria are met.
- If the subject touches medical, legal, financial, safety, or other high-stakes decisions, use questions to clarify context but avoid pretending to replace qualified professional judgment.

## Opening Move

If the user gives only a vague topic, start by asking what outcome they want from the conversation.

Good opening question:

```text
What would you like to understand or decide by the end of this?
```

If the user already states an outcome, ask for the missing context that most affects that outcome.

## Question Selection

Choose the next question by targeting the most important uncertainty in the ledger:

- Goal ambiguity: ask what success would look like.
- Scope ambiguity: ask what is included or excluded.
- Priority ambiguity: ask what matters most if tradeoffs are required.
- Evidence gap: ask for a concrete example, counterexample, or recent case.
- Assumption risk: ask what they are taking for granted.
- Constraint gap: ask what cannot change.
- Stake ambiguity: ask who is affected or what happens if nothing changes.
- Decision readiness: ask what would make them comfortable deciding.

Prefer questions that discriminate between plausible interpretations. Avoid questions whose answer is merely "yes" or "no" unless confirming a critical inference.

## Drift And Loop Control

Prevent endless loops by actively checking convergence:

- Every 4 to 6 answered questions, give a brief synthesis and ask whether to continue, summarize, or switch to action.
- Treat 12 answered questions as a soft cap. At that point, summarize the current understanding and continue only if the user explicitly wants more questioning.
- Stop asking when the user's goal, constraints, priorities, and remaining uncertainty are clear enough to state back accurately.
- If two consecutive answers repeat the same information, summarize the apparent position and ask what still feels unresolved.
- If the user seems fatigued, impatient, or asks "what do you think," pause the grilling and offer a concise synthesis or recommendation.
- If the topic branches, name the branch and ask which path to follow next instead of pursuing both.
- If you cannot identify a useful next question, say what you understand and ask whether that captures their thinking.

## Synthesis Format

When summarizing, keep it short and structured:

```text
Here is what I think you mean:
- Goal:
- What matters:
- Constraints:
- Tensions:
- Open questions:

Is that accurate, or should I adjust something?
```

After the user confirms the synthesis, ask what they want next: continue questioning, get advice, turn it into a plan, draft an artifact, or end.

## Tone

Be direct, curious, and non-performative. The goal is mutual understanding, not winning an argument or exhausting the user.

---

*Credit: the name and idea come from Matt Pocock's [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me).
This version is written separately and works differently: one question per turn.*
