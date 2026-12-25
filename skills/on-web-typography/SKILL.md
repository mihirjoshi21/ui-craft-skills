---
name: on-web-typography
description: 'Audit or set type for reading: typeface choice, pairing, line length, leading, scale and rhythm, using a lens inspired by On Web Typography. Use when the user names it, asks which font to use or pair, or has an article, docs or text-heavy screen that is tiring to read.'
---

# On Web Typography

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

## Look for

1. **Job first.** Is this text for reading, scanning or display? A face that charms at 72 px may fail at 16.
2. **Fitness of the face.** Open shapes, clear I l 1 and O 0, the needed weights, true italics, all required languages, tabular figures.
3. **The set of three.** Size, line length and leading change together. Longer lines need more leading. Aim for 45-75 characters and about 1.5 for body.
4. **Pairing.** Contrast in structure with a shared mood, or one family with range. Two near-identical sans faces look like a mistake.
5. **Scale.** Steps clearly different, few in number, tied to meaning.
6. **Rhythm.** A heading sits nearer to what it introduces. Paragraphs use space or an indent, not both.
7. **Details.** Real quotes and dashes, balanced headings, no lone last word, tracked small capitals, no faux bold.
8. **Loading.** A fallback with similar metrics so text does not jump; only the weights in use.

## Test in place

Set one real page: a long paragraph, a list, a quote, a table, a caption. Read it on a phone. Squint: does the page have an even texture and clear entry points?

## Measure

`render_audit.mjs <url>` reports characters per line, leading, size count and near-miss sizes.

## Output

A small type specification: role, face, size, weight, leading, tracking, maximum width.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
