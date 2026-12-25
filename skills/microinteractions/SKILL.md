---
name: microinteractions
description: 'Design or fix one small interaction, such as a toggle, like, copy, refresh, upload or send, with a lens inspired by Microinteractions: trigger, rules, feedback, loops and modes. Use when the user names it, or wants a single control to feel better rather than a whole screen redesigned.'
---

# Microinteractions

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Specify it

| Part | Decide |
|---|---|
| **Trigger** | What starts it: a tap, a gesture, or the system? Is it visible, and does it show its current value? |
| **Rules** | What happens, in order? What is not allowed? What if it is tapped twice, offline, or interrupted? |
| **Feedback** | The least that explains the rule: visual first, then haptic, then sound. What shows while waiting and on failure? |
| **Loops** | Does it repeat, expire or get quieter on the hundredth use? |
| **Modes** | Can it be avoided? If not, is the mode obvious and easy to leave? |

## Principles

- Use what you already know (last choice, time, place) to save a step.
- Prevent the error in the rules before explaining it in feedback.
- Put feedback on the thing touched.
- Small and frequent means fast and quiet. Save a flourish for something rare.

## Build

Timings and behaviours: `../ui-ux-craft/references/motion.md`. Ready code for press, refresh, rolling number, reorder, expand and success: `../ui-ux-craft/assets/`.

Write the states as a small state machine first: idle, pressed, pending, success, failure, disabled.

## Check

Double tap, tap during animation, slow network, failure, keyboard, screen reader, reduced motion, tenth use in a row. Then `ui_lint.py <file> --only motion,a11y,state`.

## Output

The filled table, the state machine, the code, and what was tested.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
