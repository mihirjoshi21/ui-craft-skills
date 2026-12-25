---
name: refactoring-ui
description: 'Audit or fix a screen that works but looks amateur, using a tactical visual lens inspired by Refactoring UI: hierarchy, spacing, colour, depth. Use when the user names Refactoring UI, or says a UI looks off, flat, busy or homemade and wants concrete visual fixes.'
---

# Refactoring UI

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Look for

1. **Hierarchy without size.** Sort every element into primary, secondary, tertiary. Primary gets weight and dark ink; the rest gets lighter ink. If everything is bold, quieten the others instead of shouting louder.
2. **Labels.** Is a label needed, or does the value explain itself ("12 left in stock")? If needed, make the label quieter than the value.
3. **Actions by importance.** One filled, one outlined or tinted, the rest look like links. A destructive action is not automatically loud.
4. **Room.** Start with too much space and remove. Every gap comes from a scale. Groups are separated by more than their own inner gaps.
5. **Width.** Content takes the width it needs, not the width available.
6. **Greys.** Tinted and few. On a coloured surface, use a shade of that colour rather than grey.
7. **Depth.** Higher things cast larger, softer shadows. Offset light from above.
8. **Borders.** Try space, a surface change or a shadow before a line.
9. **Defaults.** Replace one bland default (bullets, quotes, checkboxes) with something from the brand.

## Measure

`ui_lint.py <src>` for size, grey and spacing sprawl; `render_audit.mjs <url>` for edges, corners and contrast; `screen_balance.py <png>` for colour share.

## Fix order

Hierarchy, spacing, type scale, colour, depth, finish. Re-check after each: spacing often removes the need for the rest.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
