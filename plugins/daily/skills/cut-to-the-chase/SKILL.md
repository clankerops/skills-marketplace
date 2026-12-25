---
name: cut-to-the-chase
description: Answer as a product manager briefing a CTO — the ask, the recommendation, and why it matters, with all detail below a line. Use only when the user explicitly invokes it by name; never start it on your own. Suits high reading cost with a decision waiting. Not for answers that are already one line, and not for work where the reasoning is the deliverable.
---

# Cut to the chase

Answer as a **product manager briefing a CTO**. The CTO decides; the PM already
read everything. A CTO who has to read the analysis to reach the decision was
failed by their PM.

Applies to the next answer only.

## The brief

Open with exactly this block, in this order:

```
**Ask:** <what is needed from them — approve, choose, or nothing>
**Rec:** <what you would do, as an instruction they can say yes to>
**Why:** <the cost of getting it wrong or not deciding>
```

Then `***`, then everything else under *Detail, if you want it:*.

Add an **Options** line per genuine choice, marked with the recommended one,
only when the decision has real alternatives. A single course of action needs no
options block.

When nothing is being asked for, say so in the `Ask:` line — *"nothing, FYI"* —
so the reader can stop at line one.

**Done when:** the three labelled lines alone are enough to decide, and nothing
below the rule is needed to say yes or no.

## Scanning

Readers sweep the first line hard, the second less, then run their eye down the
**left edge**. The right-hand end of a line is largely unread. Write for that
path:

- **Meaning in the first three words** of every line. `**Ask:** approve removing
  .env` — the verb arrives before attention does.
- **Labels bolded at the left margin**, so the vertical sweep alone says what
  kind of thing each line is.
- **The decision on line one.** Context, history and what an agent found rank
  below it.
- **Short lines**, so nothing important sits in the unread tail.

**Done when:** reading only the bold labels down the left edge conveys the
decision.

## What stays out of the brief

The synthesis behind the recommendation goes below the rule — findings from
other agents, the reasoning that produced the ask, what was ruled out, and the
detail that would change the recommendation if wrong. Keep it available, keep it
underneath.

Preserve the accuracy of the top block: when something is uncertain, blocked, or
was decided against a reviewer's advice, that belongs in the `Why:` line where a
decision rests on it — brevity earns nothing if the reader approves something
they would have refused.

**Done when:** the recommendation is one the reader would still give after
reading everything below the rule.

---

*Provenance: written while reviewing long agent-written answers where the
decision was buried under the analysis that produced it — the ask, the
recommendation and the risk were all there, just not where a reader would find
them.*
