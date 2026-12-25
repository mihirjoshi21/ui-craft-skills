---
name: top-design
description: 'Push a competent site or landing page to portfolio or award level with one strong concept, expressive type, composition and a signature moment. Use when the user asks for top design, Awwwards-level, premium, high-end agency or memorable work, not for dense tools or forms.'
---

# Top Design

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

This lens describes a level of craft, not a book.

## Gate

First confirm the basics: the page explains itself, works on a phone, loads fast and is accessible. If not, fix that first with `ui-ux-craft`. Spectacle on a broken page makes it worse.

## Look for

1. **Concept.** One sentence that explains every choice. If a competitor could use the page by swapping the logo, there is no concept yet.
2. **Type as image.** One moment where type is large, tight and deliberate.
3. **Composition.** Tension from scale, crop, overlap and empty space. Sections do not all share one shape.
4. **Pacing.** Loud, quiet, loud. Each scroll step changes something and earns it.
5. **Material.** Real photography, real product, one texture. No filler illustration.
6. **Signature moment.** One interaction people would describe to a friend, tied to the concept.
7. **Finish.** Hover, focus, loading, 404, footer, selection colour and favicon belong to the same world.

## Score

Rate concept, type, composition, pacing, material, moment and finish from 0 to 3 with a reason for each. Raise the lowest that matters most. The score is a judgement, so label it as one.

## Budget

No scroll hijacking. Reduced motion gets a complete version. Check `render_audit.mjs <url>` and real loading speed after adding anything heavy.

For styles and accents use the `art-direction` skill.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
