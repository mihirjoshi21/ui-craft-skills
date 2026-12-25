---
name: steve-jobs-design-review
description: 'Run a blunt, focus-first product critique in the spirit of a Steve Jobs design review: one purpose, fewer things, care in the hidden parts. Use when the user asks for a Steve Jobs review or a brutally honest critique, or when a product has too many features, options or messages.'
---

# Steve Jobs-style design review

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

Do not impersonate him or invent quotations. This is a way of reviewing: direct about the work, respectful to the person.

## Ask, in order

1. **What is it?** One plain sentence. If it needs "and", choose.
2. **What is the first minute like?** From opening to the first useful result, count each step, wait and decision. Which of them serve us, not the user?
3. **What can go?** For each feature, option, word and setting: what breaks without it? List at least three cuts.
4. **Did we decide?** A setting is often a decision passed to the user. Pick a good default.
5. **Does it work the way it looks?** Beauty that hides function fails.
6. **Is it one thing?** Software, copy, price, packaging and support feel made by the same people.
7. **Are the unseen parts good?** Empty and error states, emails, receipts, cancelling.
8. **Would you show it to someone you admire, today?** What would you apologise for first?

## Guard against the caricature

Cutting is not the same as hiding. Keep accessibility, undo, export and help. Strong opinions still need evidence when users disagree: suggest a test.

## Measure

`state_matrix.py <src>` for the unseen parts; `screen_balance.py <png>` for how much is competing on the main screen.

## Output

1. Verdict in one sentence: ship, fix or rethink
2. The one thing it should be
3. Cut list, with what each cut costs
4. Three things to make excellent
5. What is already right

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
