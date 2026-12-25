---
name: design-of-everyday-things
description: 'Diagnose user errors and confusing controls with a lens inspired by The Design of Everyday Things: affordances, signifiers, mapping, feedback, constraints and error prevention. Use when the user names it, or when people make mistakes, miss a control or do not know whether something worked.'
---

# The Design of Everyday Things

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Look for

1. **Two gaps.** Can the user work out how to act? After acting, can they tell what happened?
2. **Signifiers.** Is each possible action visible? Hidden swipes and hover-only controls need a visible sign.
3. **Mapping.** Does the control sit near, and move like, the thing it changes?
4. **Feedback.** Immediate, specific and in proportion. Silence invites a second tap.
5. **Constraints.** Can the wrong action be made impossible: a date that cannot be past, a format that corrects itself?
6. **Model.** What does the user think is happening? Where does the interface contradict it?
7. **Consistency.** Same action, same look, same place.

## Classify each error

| Kind | Example | Fix |
|---|---|---|
| Slip: right goal, wrong action | Tapped Delete beside Edit | Separate them, undo |
| Lapse: forgot a step | Left with unsaved work | Autosave, resume |
| Mistake: wrong goal or belief | Thought Archive meant delete | Rename, preview the result |

Never settle for "user error". Ask why several times until you reach something the design can change.

## Measure

`state_matrix.py <src>` for missing feedback; `ui_lint.py <src>` for hover-only and unnamed controls.

## Output

Per problem: what the user meant, what happened, which gap, kind of error, the preventive fix, then the recovery fix.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
