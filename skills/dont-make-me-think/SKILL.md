---
name: dont-make-me-think
description: 'Audit navigation, clarity and wording so a first-time visitor understands a page at a glance, using a lens inspired by Don''t Make Me Think. Use when the user names it, or when people get lost, bounce, ask "what does this do?", or a quick usability test is needed.'
---

# Don't Make Me Think

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Look for

1. **Five-second read.** What is this, what can I do, why here, where do I start? Answer from the screen alone.
2. **Question marks.** Walk each element and note every moment a stranger would hesitate: odd names, unclear links, two things that seem the same.
3. **Scanning.** Clear headings, short blocks, visible links, one obvious next step. People take the first reasonable option, not the best one.
4. **Conventions.** Logo goes home, search looks like search, the cart is where carts are. Break one only for a clear gain.
5. **Easy choices.** Three obvious clicks beat one that needs thought.
6. **Words.** Remove welcomes and instructions; then try halving what is left.
7. **Dropped in the middle.** On an inner page, can you tell the site, the page, the section, your position and how to search?
8. **Goodwill.** What costs patience: hidden prices, needless fields, blocked formats?

## Quick test plan

Three people, one task each, thinking aloud, 20 minutes. Do not help. Write the three worst problems and fix those before testing again. You cannot run this yourself: provide the script, and never present your own walk-through as user data.

## Measure

`ui_lint.py <src> --only copy,a11y` for vague labels and unnamed controls.

## Output

A walk-through: screen, what a stranger would think, the smallest change that removes the thought.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
