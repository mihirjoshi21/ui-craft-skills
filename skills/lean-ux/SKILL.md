---
name: lean-ux
description: 'Turn a feature idea into a testable hypothesis, find the riskiest assumption and choose the smallest experiment, using a lens inspired by Lean UX. Use when the user names it, is unsure whether something is worth building, wants an MVP or experiment plan, or is measuring output instead of outcomes.'
---

# Lean UX

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Steps

1. **Problem.** Who has it, how do we know, what happens if we do nothing? Mark each point as evidence or assumption.
2. **Outcome.** The change in behaviour we want, with today's value and a target. "Ship onboarding" is output; "more new users send a first invoice in day one" is an outcome.
3. **Hypothesis.** We believe *[outcome]* will happen if *[these people]* get *[this benefit]* through *[this change]*. We will know when *[signal]*.
4. **Assumptions.** List value, usability, feasibility and business risks. Rank by how wrong we might be and how much it would hurt.
5. **Smallest test** of the top one:

| Question | Test |
|---|---|
| Does anyone want it? | Interviews about past behaviour, landing page, honest "coming soon" entry |
| Will it help? | Do it by hand for a few people |
| Can they use it? | Clickable prototype, 3-5 people |
| Does it move the number? | Staged release or A/B test, if traffic allows |

6. **Decide in advance** what result means continue, change or stop, and by when.
7. **Record** what was learned, even when the answer is no.

## Watch for

- Tests that cannot fail, or a target set after seeing results.
- Small samples reported as percentages.
- A fake door that takes money or data, or does not say the feature is not ready.
- Never invent user quotes, personas or numbers. Leave gaps marked.

## Output

One page: problem, outcome, hypothesis, ranked assumptions, test, decision rule, owner and date.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
